"""Selector Analyzer for Brain Layer.

Provides LLM-powered selector healing by analyzing failed selectors
and generating robust alternatives.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Protocol, Optional, List
from enum import Enum
import structlog

from ..prompts.templates import format_selector_healing_prompt


logger = structlog.get_logger(__name__)


class SelectorType(str, Enum):
    """Types of selectors."""
    CSS = "css"
    XPATH = "xpath"
    TEXT = "text"
    ID = "id"
    NAME = "name"
    CLASS = "class"


@dataclass
class SelectorAlternative:
    """An alternative selector suggestion."""
    selector: str
    selector_type: SelectorType
    confidence: float
    reasoning: str
    robustness_score: float
    
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SelectorAlternative":
        """Create SelectorAlternative from dictionary.
        
        Args:
            data: Dictionary with selector data
            
        Returns:
            SelectorAlternative instance
        """
        selector_type_str = data.get("selector_type", "css")
        try:
            selector_type = SelectorType(selector_type_str.lower())
        except ValueError:
            selector_type = SelectorType.CSS
        
        return cls(
            selector=data.get("selector", ""),
            selector_type=selector_type,
            confidence=float(data.get("confidence", 0.5)),
            reasoning=data.get("reasoning", ""),
            robustness_score=float(data.get("robustness_score", 0.5)),
        )


@dataclass
class SelectorAnalysisResult:
    """Result of selector analysis."""
    analysis: str
    alternatives: List[SelectorAlternative] = field(default_factory=list)
    recommended_index: int = 0
    raw_response: Optional[str] = None
    
    @property
    def recommended(self) -> Optional[SelectorAlternative]:
        """Get the recommended alternative selector.
        
        Returns:
            Recommended SelectorAlternative or None
        """
        if not self.alternatives:
            return None
        
        idx = min(self.recommended_index, len(self.alternatives) - 1)
        return self.alternatives[idx]
    
    @property
    def best_by_confidence(self) -> Optional[SelectorAlternative]:
        """Get the alternative with highest confidence.
        
        Returns:
            SelectorAlternative with highest confidence or None
        """
        if not self.alternatives:
            return None
        
        return max(self.alternatives, key=lambda x: x.confidence)
    
    @property
    def best_by_robustness(self) -> Optional[SelectorAlternative]:
        """Get the alternative with highest robustness.
        
        Returns:
            SelectorAlternative with highest robustness or None
        """
        if not self.alternatives:
            return None
        
        return max(self.alternatives, key=lambda x: x.robustness_score)
    
    @classmethod
    def from_llm_response(cls, response: str) -> "SelectorAnalysisResult":
        """Parse SelectorAnalysisResult from LLM JSON response.
        
        Args:
            response: JSON string from LLM
            
        Returns:
            SelectorAnalysisResult instance
        """
        try:
            data = _extract_json(response)
            
            alternatives_data = data.get("alternatives", [])
            alternatives = [SelectorAlternative.from_dict(a) for a in alternatives_data]
            
            return cls(
                analysis=data.get("analysis", ""),
                alternatives=alternatives,
                recommended_index=int(data.get("recommended_index", 0)),
                raw_response=response,
            )
        except Exception as e:
            logger.warning("Failed to parse selector analysis response", error=str(e))
            return cls(
                analysis=f"Parse error: {str(e)}",
                alternatives=[],
                recommended_index=0,
                raw_response=response,
            )


class LLMClient(Protocol):
    """Protocol for LLM client interface."""
    
    async def generate(self, prompt: str, **kwargs: Any) -> str:
        """Generate a response from the LLM."""
        ...


class SelectorAnalyzer:
    """Analyzes failed selectors and generates alternatives.
    
    Uses LLM to understand why a selector failed and generates
    more robust alternative selectors.
    """
    
    def __init__(
        self,
        llm_client: LLMClient,
        max_dom_length: int = 10000,
        max_alternatives: int = 5,
    ) -> None:
        """Initialize SelectorAnalyzer.
        
        Args:
            llm_client: Client for LLM interactions
            max_dom_length: Maximum DOM snapshot length
            max_alternatives: Maximum number of alternatives to return
        """
        self._llm_client = llm_client
        self._max_dom_length = max_dom_length
        self._max_alternatives = max_alternatives
        self._logger = structlog.get_logger(__name__)
    
    async def analyze(
        self,
        original_selector: str,
        selector_type: str = "css",
        error_message: str = "",
        element_description: str = "",
        dom_snapshot: str = "",
        historical_selectors: Optional[List[str]] = None,
    ) -> SelectorAnalysisResult:
        """Analyze a failed selector and generate alternatives.
        
        Args:
            original_selector: The selector that failed
            selector_type: Type of selector (css, xpath, etc.)
            error_message: Error message from the failure
            element_description: Description of the target element
            dom_snapshot: Current page DOM
            historical_selectors: Previously working selectors
            
        Returns:
            SelectorAnalysisResult with alternatives
        """
        self._logger.info(
            "Analyzing failed selector",
            selector=original_selector[:50] if original_selector else None,
            selector_type=selector_type,
        )
        
        # Truncate DOM
        truncated_dom = self._truncate_dom(dom_snapshot)
        
        # Format historical selectors
        history_str = self._format_historical_selectors(historical_selectors or [])
        
        # Build prompt
        prompt = format_selector_healing_prompt(
            original_selector=original_selector,
            selector_type=selector_type,
            error_message=error_message,
            element_description=element_description,
            dom_snapshot=truncated_dom,
            historical_selectors=history_str,
        )
        
        try:
            response = await self._llm_client.generate(
                prompt,
                temperature=0.4,
                max_tokens=1500,
            )
            
            result = SelectorAnalysisResult.from_llm_response(response)
            
            # Limit alternatives
            if len(result.alternatives) > self._max_alternatives:
                result.alternatives = result.alternatives[:self._max_alternatives]
            
            self._logger.info(
                "Selector analysis complete",
                num_alternatives=len(result.alternatives),
                recommended=result.recommended.selector if result.recommended else None,
            )
            
            return result
            
        except Exception as e:
            self._logger.error("Selector analysis failed", error=str(e))
            return SelectorAnalysisResult(
                analysis=f"Analysis failed: {str(e)}",
                alternatives=[],
            )
    
    async def validate_selector(
        self,
        selector: str,
        selector_type: str,
        dom_snapshot: str,
    ) -> tuple[bool, str]:
        """Validate if a selector would match in the given DOM.
        
        This is a heuristic validation without actually executing the selector.
        
        Args:
            selector: Selector to validate
            selector_type: Type of selector
            dom_snapshot: DOM to validate against
            
        Returns:
            Tuple of (is_valid, reason)
        """
        if not selector:
            return False, "Empty selector"
        
        if not dom_snapshot:
            return False, "No DOM to validate against"
        
        # Basic syntax validation
        if selector_type == "css":
            return self._validate_css_syntax(selector)
        elif selector_type == "xpath":
            return self._validate_xpath_syntax(selector)
        
        return True, "Syntax appears valid"
    
    def _validate_css_syntax(self, selector: str) -> tuple[bool, str]:
        """Basic CSS selector syntax validation.
        
        Args:
            selector: CSS selector string
            
        Returns:
            Tuple of (is_valid, reason)
        """
        # Check for common issues
        if selector.count("(") != selector.count(")"):
            return False, "Unbalanced parentheses"
        
        if selector.count("[") != selector.count("]"):
            return False, "Unbalanced brackets"
        
        if selector.strip().endswith(","):
            return False, "Trailing comma"
        
        return True, "CSS syntax appears valid"
    
    def _validate_xpath_syntax(self, selector: str) -> tuple[bool, str]:
        """Basic XPath selector syntax validation.
        
        Args:
            selector: XPath selector string
            
        Returns:
            Tuple of (is_valid, reason)
        """
        if not selector.startswith("/") and not selector.startswith("("):
            return False, "XPath should start with / or ("
        
        if selector.count("[") != selector.count("]"):
            return False, "Unbalanced brackets"
        
        if selector.count("(") != selector.count(")"):
            return False, "Unbalanced parentheses"
        
        return True, "XPath syntax appears valid"
    
    def _truncate_dom(self, dom: str) -> str:
        """Truncate DOM snapshot to max length.
        
        Args:
            dom: Full DOM string
            
        Returns:
            Truncated DOM string
        """
        if not dom:
            return "<html>No snapshot available</html>"
        
        if len(dom) <= self._max_dom_length:
            return dom
        
        truncated = dom[:self._max_dom_length]
        last_tag_end = truncated.rfind(">")
        if last_tag_end > self._max_dom_length - 500:
            truncated = truncated[:last_tag_end + 1]
        
        return truncated + "\n<!-- DOM truncated -->"
    
    def _format_historical_selectors(self, selectors: List[str]) -> str:
        """Format historical selectors for the prompt.
        
        Args:
            selectors: List of historical selector strings
            
        Returns:
            Formatted string
        """
        if not selectors:
            return "No historical data"
        
        return "\n".join(f"- `{s}`" for s in selectors[-5:])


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
