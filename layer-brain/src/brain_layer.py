"""Brain Layer - Main integration module.

The Brain Layer orchestrates LLM-powered analysis and decision-making
for the AI Debugger. It coordinates error analysis, selector healing,
and fix generation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, List, Protocol
import structlog

from .analyzers.error_analyzer import ErrorAnalyzer, ErrorAnalysis, FailureType
from .analyzers.selector_analyzer import SelectorAnalyzer, SelectorAnalysisResult, SelectorAlternative
from .generators.fix_generator import FixGenerator, FixResult, CodeChange


logger = structlog.get_logger(__name__)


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
        """Get a fix suggestion from knowledge base."""
        ...
    
    async def record_fix(
        self,
        error_type: str,
        error_pattern: str,
        fix: dict[str, Any],
        success: bool,
    ) -> None:
        """Record a fix result in knowledge base."""
        ...


@dataclass
class AnalysisContext:
    """Context for brain layer analysis."""
    test_name: str = ""
    step_description: str = ""
    error_type: str = ""
    error_message: str = ""
    selector: str = ""
    dom_snapshot: str = ""
    recent_events: List[dict[str, Any]] = field(default_factory=list)
    current_code: str = ""
    code_language: str = "python"
    historical_selectors: List[str] = field(default_factory=list)


@dataclass
class BrainResult:
    """Complete result from brain layer processing."""
    error_analysis: Optional[ErrorAnalysis] = None
    selector_analysis: Optional[SelectorAnalysisResult] = None
    fix_result: Optional[FixResult] = None
    success: bool = False
    error: Optional[str] = None
    
    @property
    def has_fix(self) -> bool:
        """Check if a fix was generated.
        
        Returns:
            True if there's a fix with changes
        """
        return self.fix_result is not None and self.fix_result.has_changes
    
    @property
    def recommended_selector(self) -> Optional[SelectorAlternative]:
        """Get recommended selector if available.
        
        Returns:
            Recommended SelectorAlternative or None
        """
        if self.selector_analysis:
            return self.selector_analysis.recommended
        return None
    
    @property
    def confidence(self) -> float:
        """Get overall confidence in the result.
        
        Returns:
            Confidence score between 0 and 1
        """
        scores = []
        if self.error_analysis:
            scores.append(self.error_analysis.confidence)
        if self.selector_analysis and self.selector_analysis.recommended:
            scores.append(self.selector_analysis.recommended.confidence)
        if self.fix_result:
            scores.append(self.fix_result.confidence)
        
        if not scores:
            return 0.0
        return sum(scores) / len(scores)


class BrainLayer:
    """Main Brain Layer orchestrating LLM-based analysis and fix generation.
    
    The BrainLayer coordinates multiple analyzers and generators to:
    1. Analyze test failures and identify root causes
    2. Generate alternative selectors for healing
    3. Produce concrete fixes for failing tests
    
    Example:
        ```python
        brain = BrainLayer(llm_client=my_llm_client)
        
        context = AnalysisContext(
            test_name="test_login",
            error_type="TimeoutError",
            error_message="Element not found",
            selector="#login-button",
        )
        
        result = await brain.process(context)
        if result.has_fix:
            print(f"Fix: {result.fix_result.description}")
        ```
    """
    
    def __init__(
        self,
        llm_client: LLMClient,
        knowledge_client: Optional[KnowledgeClient] = None,
        max_dom_length: int = 10000,
        prefer_knowledge_base: bool = True,
        min_kb_confidence: float = 0.7,
    ) -> None:
        """Initialize BrainLayer.
        
        Args:
            llm_client: Client for LLM interactions
            knowledge_client: Client for knowledge base (optional)
            max_dom_length: Maximum DOM snapshot length
            prefer_knowledge_base: Whether to prefer KB fixes
            min_kb_confidence: Minimum confidence for KB fixes
        """
        self._llm_client = llm_client
        self._knowledge_client = knowledge_client
        self._logger = structlog.get_logger(__name__)
        
        # Initialize components
        self._error_analyzer = ErrorAnalyzer(
            llm_client=llm_client,
            max_dom_length=max_dom_length,
        )
        
        self._selector_analyzer = SelectorAnalyzer(
            llm_client=llm_client,
            max_dom_length=max_dom_length,
        )
        
        self._fix_generator = FixGenerator(
            llm_client=llm_client,
            knowledge_client=knowledge_client,
            prefer_kb=prefer_knowledge_base,
            min_kb_confidence=min_kb_confidence,
        )
    
    async def process(self, context: AnalysisContext) -> BrainResult:
        """Process an error context through the full analysis pipeline.
        
        This method:
        1. Analyzes the error to identify root cause
        2. If selector-related, generates alternative selectors
        3. Generates a fix based on analysis
        
        Args:
            context: Analysis context with error details
            
        Returns:
            BrainResult with analysis and fix
        """
        self._logger.info(
            "Processing error context",
            test_name=context.test_name,
            error_type=context.error_type,
        )
        
        result = BrainResult()
        
        try:
            # Step 1: Analyze the error
            error_analysis = await self.analyze_error(context)
            result.error_analysis = error_analysis
            
            # Step 2: If selector-related, analyze selector
            if self._is_selector_error(error_analysis):
                selector_analysis = await self.analyze_selector(context)
                result.selector_analysis = selector_analysis
            
            # Step 3: Generate fix
            fix_result = await self.generate_fix(context, error_analysis)
            result.fix_result = fix_result
            
            result.success = True
            
            self._logger.info(
                "Processing complete",
                has_fix=result.has_fix,
                confidence=result.confidence,
            )
            
        except Exception as e:
            self._logger.error("Processing failed", error=str(e))
            result.error = str(e)
            result.success = False
        
        return result
    
    async def analyze_error(self, context: AnalysisContext) -> ErrorAnalysis:
        """Analyze an error to determine root cause.
        
        Args:
            context: Analysis context
            
        Returns:
            ErrorAnalysis result
        """
        return await self._error_analyzer.analyze(
            error_type=context.error_type,
            error_message=context.error_message,
            selector=context.selector,
            step_description=context.step_description,
            dom_snapshot=context.dom_snapshot,
            recent_events=context.recent_events,
        )
    
    async def analyze_selector(self, context: AnalysisContext) -> SelectorAnalysisResult:
        """Analyze a failed selector and generate alternatives.
        
        Args:
            context: Analysis context
            
        Returns:
            SelectorAnalysisResult with alternatives
        """
        return await self._selector_analyzer.analyze(
            original_selector=context.selector,
            selector_type=self._infer_selector_type(context.selector),
            error_message=context.error_message,
            element_description=context.step_description,
            dom_snapshot=context.dom_snapshot,
            historical_selectors=context.historical_selectors,
        )
    
    async def generate_fix(
        self,
        context: AnalysisContext,
        error_analysis: Optional[ErrorAnalysis] = None,
    ) -> FixResult:
        """Generate a fix for a test failure.
        
        Args:
            context: Analysis context
            error_analysis: Optional pre-computed error analysis
            
        Returns:
            FixResult with generated fix
        """
        # Get error analysis if not provided
        if error_analysis is None:
            error_analysis = await self.analyze_error(context)
        
        root_cause = error_analysis.root_cause if error_analysis else "Unknown"
        
        return await self._fix_generator.generate(
            test_name=context.test_name,
            step_description=context.step_description,
            error_type=context.error_type,
            error_message=context.error_message,
            root_cause_analysis=root_cause,
            current_code=context.current_code,
            code_language=context.code_language,
        )
    
    async def heal_selector(
        self,
        selector: str,
        dom_snapshot: str,
        error_message: str = "",
        historical_selectors: Optional[List[str]] = None,
    ) -> Optional[SelectorAlternative]:
        """Convenience method to heal a single selector.
        
        Args:
            selector: Failed selector
            dom_snapshot: Current page DOM
            error_message: Error message
            historical_selectors: Previous working selectors
            
        Returns:
            Best alternative selector or None
        """
        result = await self._selector_analyzer.analyze(
            original_selector=selector,
            selector_type=self._infer_selector_type(selector),
            error_message=error_message,
            dom_snapshot=dom_snapshot,
            historical_selectors=historical_selectors or [],
        )
        
        return result.recommended
    
    async def record_fix_result(
        self,
        fix: FixResult,
        success: bool,
        context: AnalysisContext,
    ) -> None:
        """Record the result of applying a fix to knowledge base.
        
        Args:
            fix: The fix that was applied
            success: Whether the fix worked
            context: Original analysis context
        """
        if not self._knowledge_client:
            return
        
        try:
            await self._knowledge_client.record_fix(
                error_type=context.error_type,
                error_pattern=context.error_message[:200],
                fix={
                    "fix_type": fix.fix_type.value,
                    "description": fix.description,
                    "code_changes": [
                        {
                            "file": c.file,
                            "original": c.original,
                            "replacement": c.replacement,
                        }
                        for c in fix.code_changes
                    ],
                },
                success=success,
            )
            
            self._logger.info(
                "Recorded fix result",
                success=success,
                fix_type=fix.fix_type.value,
            )
            
        except Exception as e:
            self._logger.warning("Failed to record fix result", error=str(e))
    
    def _is_selector_error(self, analysis: ErrorAnalysis) -> bool:
        """Check if the error is selector-related.
        
        Args:
            analysis: Error analysis result
            
        Returns:
            True if error is selector-related
        """
        selector_types = {
            FailureType.SELECTOR_STALE,
            FailureType.ELEMENT_NOT_FOUND,
        }
        return analysis.failure_type in selector_types
    
    def _infer_selector_type(self, selector: str) -> str:
        """Infer the type of selector from its format.
        
        Args:
            selector: The selector string
            
        Returns:
            Selector type string
        """
        if not selector:
            return "css"
        
        if selector.startswith("//") or selector.startswith("(//"):
            return "xpath"
        if selector.startswith("#") and " " not in selector[:20]:
            return "id"
        if selector.startswith(".") and " " not in selector[:20]:
            return "class"
        if selector.startswith("text=") or selector.startswith("'") or selector.startswith('"'):
            return "text"
        
        return "css"
    
    @property
    def error_analyzer(self) -> ErrorAnalyzer:
        """Access the error analyzer component.
        
        Returns:
            ErrorAnalyzer instance
        """
        return self._error_analyzer
    
    @property
    def selector_analyzer(self) -> SelectorAnalyzer:
        """Access the selector analyzer component.
        
        Returns:
            SelectorAnalyzer instance
        """
        return self._selector_analyzer
    
    @property
    def fix_generator(self) -> FixGenerator:
        """Access the fix generator component.
        
        Returns:
            FixGenerator instance
        """
        return self._fix_generator
