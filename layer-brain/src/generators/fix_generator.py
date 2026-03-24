"""Fix Generator for Brain Layer.

Generates concrete fixes for test failures using LLM analysis
and knowledge base suggestions.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Protocol, Optional, List
from enum import Enum
import structlog

from ..prompts.templates import format_fix_generation_prompt


logger = structlog.get_logger(__name__)


class FixType(str, Enum):
    """Types of fixes."""
    SELECTOR_UPDATE = "selector_update"
    ADD_WAIT = "add_wait"
    RETRY_LOGIC = "retry_logic"
    ASSERTION_CHANGE = "assertion_change"
    REFACTOR = "refactor"
    OTHER = "other"


@dataclass
class CodeChange:
    """A single code change in a fix."""
    file: str
    original: str
    replacement: str
    line_hint: str = ""
    
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CodeChange":
        """Create CodeChange from dictionary.
        
        Args:
            data: Dictionary with code change data
            
        Returns:
            CodeChange instance
        """
        return cls(
            file=data.get("file", "inline"),
            original=data.get("original", ""),
            replacement=data.get("replacement", ""),
            line_hint=str(data.get("line_hint", "")),
        )


@dataclass
class FixResult:
    """Result of fix generation."""
    fix_type: FixType
    description: str
    code_changes: List[CodeChange] = field(default_factory=list)
    confidence: float = 0.5
    side_effects: List[str] = field(default_factory=list)
    verification_steps: List[str] = field(default_factory=list)
    raw_response: Optional[str] = None
    
    @property
    def has_changes(self) -> bool:
        """Check if fix has any code changes.
        
        Returns:
            True if there are code changes
        """
        return len(self.code_changes) > 0
    
    @classmethod
    def from_llm_response(cls, response: str) -> "FixResult":
        """Parse FixResult from LLM JSON response.
        
        Args:
            response: JSON string from LLM
            
        Returns:
            FixResult instance
        """
        try:
            data = _extract_json(response)
            
            # Parse fix type
            fix_type_str = data.get("fix_type", "other")
            try:
                fix_type = FixType(fix_type_str)
            except ValueError:
                fix_type = FixType.OTHER
            
            # Parse code changes
            changes_data = data.get("code_changes", [])
            code_changes = [CodeChange.from_dict(c) for c in changes_data]
            
            return cls(
                fix_type=fix_type,
                description=data.get("description", ""),
                code_changes=code_changes,
                confidence=float(data.get("confidence", 0.5)),
                side_effects=data.get("side_effects", []),
                verification_steps=data.get("verification_steps", []),
                raw_response=response,
            )
        except Exception as e:
            logger.warning("Failed to parse fix generation response", error=str(e))
            return cls(
                fix_type=FixType.OTHER,
                description=f"Parse error: {str(e)}",
                code_changes=[],
                confidence=0.0,
                raw_response=response,
            )
    
    @classmethod
    def from_knowledge_base(cls, kb_fix: dict[str, Any]) -> "FixResult":
        """Create FixResult from knowledge base suggestion.
        
        Args:
            kb_fix: Knowledge base fix data
            
        Returns:
            FixResult instance
        """
        fix_type_str = kb_fix.get("fix_type", "other")
        try:
            fix_type = FixType(fix_type_str)
        except ValueError:
            fix_type = FixType.OTHER
        
        # Parse code changes
        changes_data = kb_fix.get("code_changes", [])
        if isinstance(changes_data, list):
            code_changes = [CodeChange.from_dict(c) for c in changes_data]
        else:
            code_changes = []
        
        return cls(
            fix_type=fix_type,
            description=kb_fix.get("description", "Fix from knowledge base"),
            code_changes=code_changes,
            confidence=float(kb_fix.get("confidence", 0.8)),
            side_effects=kb_fix.get("side_effects", []),
            verification_steps=kb_fix.get("verification_steps", []),
        )


class LLMClient(Protocol):
    """Protocol for LLM client interface."""
    
    async def generate(self, prompt: str, **kwargs: Any) -> str:
        """Generate a response from the LLM."""
        ...


class KnowledgeClient(Protocol):
    """Protocol for knowledge base client interface."""
    
    async def suggest_fix(
        self,
        error_type: str,
        error_pattern: str,
        context: dict[str, Any],
    ) -> Optional[dict[str, Any]]:
        """Get a fix suggestion from knowledge base.
        
        Args:
            error_type: Type of error
            error_pattern: Error pattern to match
            context: Additional context
            
        Returns:
            Fix suggestion or None
        """
        ...


class FixGenerator:
    """Generates fixes for test failures.
    
    Uses LLM and knowledge base to generate concrete fixes
    for test failures identified by error analysis.
    """
    
    def __init__(
        self,
        llm_client: LLMClient,
        knowledge_client: Optional[KnowledgeClient] = None,
        prefer_kb: bool = True,
        min_kb_confidence: float = 0.7,
    ) -> None:
        """Initialize FixGenerator.
        
        Args:
            llm_client: Client for LLM interactions
            knowledge_client: Client for knowledge base (optional)
            prefer_kb: Whether to prefer knowledge base fixes
            min_kb_confidence: Minimum confidence for KB fixes
        """
        self._llm_client = llm_client
        self._knowledge_client = knowledge_client
        self._prefer_kb = prefer_kb
        self._min_kb_confidence = min_kb_confidence
        self._logger = structlog.get_logger(__name__)
    
    async def generate(
        self,
        test_name: str,
        step_description: str,
        error_type: str,
        error_message: str,
        root_cause_analysis: str,
        current_code: str = "",
        code_language: str = "python",
        available_strategies: Optional[List[str]] = None,
    ) -> FixResult:
        """Generate a fix for a test failure.
        
        Args:
            test_name: Name of the failing test
            step_description: Description of the failed step
            error_type: Type of error
            error_message: The error message
            root_cause_analysis: Analysis of the root cause
            current_code: Current test code
            code_language: Programming language
            available_strategies: Available fix strategies
            
        Returns:
            FixResult with generated fix
        """
        self._logger.info(
            "Generating fix",
            test_name=test_name,
            error_type=error_type,
        )
        
        # Try knowledge base first if available and preferred
        kb_fix = None
        kb_suggestions_str = "No suggestions from knowledge base"
        
        if self._knowledge_client and self._prefer_kb:
            kb_fix = await self._try_knowledge_base(
                error_type=error_type,
                error_message=error_message,
                context={
                    "test_name": test_name,
                    "step_description": step_description,
                },
            )
            
            if kb_fix and kb_fix.confidence >= self._min_kb_confidence:
                self._logger.info(
                    "Using knowledge base fix",
                    confidence=kb_fix.confidence,
                )
                return kb_fix
            
            if kb_fix:
                # Include as suggestion for LLM
                kb_suggestions_str = f"KB suggested: {kb_fix.description} (confidence: {kb_fix.confidence})"
        
        # Generate with LLM
        strategies_str = self._format_strategies(available_strategies)
        
        prompt = format_fix_generation_prompt(
            test_name=test_name,
            step_description=step_description,
            error_type=error_type,
            error_message=error_message,
            root_cause_analysis=root_cause_analysis,
            current_code=current_code,
            code_language=code_language,
            available_strategies=strategies_str,
            kb_suggestions=kb_suggestions_str,
        )
        
        try:
            response = await self._llm_client.generate(
                prompt,
                temperature=0.3,
                max_tokens=2000,
            )
            
            result = FixResult.from_llm_response(response)
            
            self._logger.info(
                "Fix generated",
                fix_type=result.fix_type.value,
                confidence=result.confidence,
                num_changes=len(result.code_changes),
            )
            
            return result
            
        except Exception as e:
            self._logger.error("Fix generation failed", error=str(e))
            return FixResult(
                fix_type=FixType.OTHER,
                description=f"Generation failed: {str(e)}",
                code_changes=[],
                confidence=0.0,
            )
    
    async def _try_knowledge_base(
        self,
        error_type: str,
        error_message: str,
        context: dict[str, Any],
    ) -> Optional[FixResult]:
        """Try to get a fix from the knowledge base.
        
        Args:
            error_type: Type of error
            error_message: Error message
            context: Additional context
            
        Returns:
            FixResult from KB or None
        """
        if not self._knowledge_client:
            return None
        
        try:
            # Extract error pattern
            error_pattern = self._extract_error_pattern(error_message)
            
            suggestion = await self._knowledge_client.suggest_fix(
                error_type=error_type,
                error_pattern=error_pattern,
                context=context,
            )
            
            if suggestion:
                return FixResult.from_knowledge_base(suggestion)
            
            return None
            
        except Exception as e:
            self._logger.warning("Knowledge base lookup failed", error=str(e))
            return None
    
    def _extract_error_pattern(self, error_message: str) -> str:
        """Extract a pattern from error message for KB matching.
        
        Args:
            error_message: Full error message
            
        Returns:
            Extracted pattern
        """
        if not error_message:
            return ""
        
        # Remove specific values, keep structure
        # Replace numbers with placeholder
        pattern = re.sub(r'\d+', 'N', error_message)
        # Replace quoted strings with placeholder
        pattern = re.sub(r'"[^"]*"', '"..."', pattern)
        pattern = re.sub(r"'[^']*'", "'...'", pattern)
        
        # Take first 200 chars
        return pattern[:200]
    
    def _format_strategies(self, strategies: Optional[List[str]]) -> str:
        """Format available strategies for prompt.
        
        Args:
            strategies: List of strategy names
            
        Returns:
            Formatted string
        """
        if not strategies:
            return "All strategies available: selector_update, add_wait, retry_logic, assertion_change, refactor"
        
        return ", ".join(strategies)


def _extract_json(text: str) -> dict[str, Any]:
    """Extract JSON from text that may contain markdown or other content.
    
    Args:
        text: Text containing JSON
        
    Returns:
        Parsed JSON dictionary
    """
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    json_pattern = r"```(?:json)?\s*(\{.*?\})\s*```"
    matches = re.findall(json_pattern, text, re.DOTALL)
    if matches:
        return json.loads(matches[0])
    
    brace_start = text.find("{")
    brace_end = text.rfind("}")
    if brace_start != -1 and brace_end != -1:
        json_str = text[brace_start:brace_end + 1]
        return json.loads(json_str)
    
    raise ValueError("No valid JSON found in response")
