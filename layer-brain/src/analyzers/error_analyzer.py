"""Error Analyzer for Brain Layer.

Provides LLM-powered error analysis for test failures, identifying
root causes and suggesting potential fixes.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any, Protocol, Optional, List
from enum import Enum
import structlog

from ..prompts.templates import format_error_analysis_prompt


logger = structlog.get_logger(__name__)


class FailureType(str, Enum):
    """Types of test failures."""
    SELECTOR_STALE = "selector_stale"
    TIMING_ISSUE = "timing_issue"
    ELEMENT_NOT_FOUND = "element_not_found"
    ASSERTION_FAILED = "assertion_failed"
    NETWORK_ERROR = "network_error"
    JAVASCRIPT_ERROR = "javascript_error"
    OTHER = "other"


@dataclass
class SuggestedFix:
    """A suggested fix from error analysis."""
    description: str
    fix_type: str
    priority: int
    estimated_confidence: float
    
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SuggestedFix":
        """Create SuggestedFix from dictionary."""
        return cls(
            description=data.get("description", ""),
            fix_type=data.get("fix_type", "other"),
            priority=data.get("priority", 3),
            estimated_confidence=data.get("estimated_confidence", 0.5),
        )


@dataclass
class ErrorAnalysis:
    """Result of error analysis."""
    root_cause: str
    failure_type: FailureType
    confidence: float
    suggested_fixes: List[SuggestedFix] = field(default_factory=list)
    additional_context: str = ""
    raw_response: Optional[str] = None
    
    @classmethod
    def from_llm_response(cls, response: str) -> "ErrorAnalysis":
        """Parse ErrorAnalysis from LLM JSON response.
        
        Args:
            response: JSON string from LLM
            
        Returns:
            ErrorAnalysis instance
        """
        try:
            # Try to extract JSON from response
            data = _extract_json(response)
            
            # Parse failure type
            failure_type_str = data.get("failure_type", "other")
            try:
                failure_type = FailureType(failure_type_str)
            except ValueError:
                failure_type = FailureType.OTHER
            
            # Parse suggested fixes
            fixes_data = data.get("suggested_fixes", [])
            suggested_fixes = [SuggestedFix.from_dict(f) for f in fixes_data]
            
            return cls(
                root_cause=data.get("root_cause", "Unknown"),
                failure_type=failure_type,
                confidence=float(data.get("confidence", 0.5)),
                suggested_fixes=suggested_fixes,
                additional_context=data.get("additional_context", ""),
                raw_response=response,
            )
        except Exception as e:
            logger.warning("Failed to parse LLM response", error=str(e), response=response[:200])
            return cls(
                root_cause=f"Parse error: {str(e)}",
                failure_type=FailureType.OTHER,
                confidence=0.0,
                suggested_fixes=[],
                additional_context=response[:500] if response else "",
                raw_response=response,
            )


class LLMClient(Protocol):
    """Protocol for LLM client interface."""
    
    async def generate(self, prompt: str, **kwargs: Any) -> str:
        """Generate a response from the LLM.
        
        Args:
            prompt: The prompt to send
            **kwargs: Additional parameters
            
        Returns:
            Generated response string
        """
        ...


class ErrorAnalyzer:
    """Analyzes test errors using LLM to determine root cause.
    
    The ErrorAnalyzer takes error information and context (DOM snapshot,
    events) and uses an LLM to analyze the failure and suggest fixes.
    """
    
    def __init__(
        self,
        llm_client: LLMClient,
        max_dom_length: int = 10000,
        max_events: int = 20,
    ) -> None:
        """Initialize ErrorAnalyzer.
        
        Args:
            llm_client: Client for LLM interactions
            max_dom_length: Maximum DOM snapshot length
            max_events: Maximum number of events to include
        """
        self._llm_client = llm_client
        self._max_dom_length = max_dom_length
        self._max_events = max_events
        self._logger = structlog.get_logger(__name__)
    
    async def analyze(
        self,
        error_type: str,
        error_message: str,
        selector: str = "",
        step_description: str = "",
        dom_snapshot: str = "",
        recent_events: Optional[List[dict[str, Any]]] = None,
    ) -> ErrorAnalysis:
        """Analyze an error and determine root cause.
        
        Args:
            error_type: Type of error (e.g., "TimeoutError")
            error_message: The error message
            selector: The selector that failed (if applicable)
            step_description: Description of the test step
            dom_snapshot: HTML snapshot of the page
            recent_events: Recent CDP events
            
        Returns:
            ErrorAnalysis with root cause and suggestions
        """
        self._logger.info(
            "Analyzing error",
            error_type=error_type,
            selector=selector[:50] if selector else None,
        )
        
        # Truncate DOM if needed
        truncated_dom = self._truncate_dom(dom_snapshot)
        
        # Format events
        events_str = self._format_events(recent_events or [])
        
        # Build prompt
        prompt = format_error_analysis_prompt(
            error_type=error_type,
            error_message=error_message,
            selector=selector,
            step_description=step_description,
            dom_snapshot=truncated_dom,
            recent_events=events_str,
        )
        
        # Get LLM response
        try:
            response = await self._llm_client.generate(
                prompt,
                temperature=0.3,  # Lower temperature for more consistent analysis
                max_tokens=1500,
            )
            
            # Parse response
            analysis = ErrorAnalysis.from_llm_response(response)
            
            self._logger.info(
                "Error analysis complete",
                failure_type=analysis.failure_type.value,
                confidence=analysis.confidence,
                num_fixes=len(analysis.suggested_fixes),
            )
            
            return analysis
            
        except Exception as e:
            self._logger.error("Error analysis failed", error=str(e))
            return ErrorAnalysis(
                root_cause=f"Analysis failed: {str(e)}",
                failure_type=FailureType.OTHER,
                confidence=0.0,
                suggested_fixes=[],
            )
    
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
        
        # Try to truncate at a sensible point
        truncated = dom[:self._max_dom_length]
        last_tag_end = truncated.rfind(">")
        if last_tag_end > self._max_dom_length - 500:
            truncated = truncated[:last_tag_end + 1]
        
        return truncated + "\n<!-- DOM truncated -->"
    
    def _format_events(self, events: List[dict[str, Any]]) -> str:
        """Format events for the prompt.
        
        Args:
            events: List of event dictionaries
            
        Returns:
            Formatted events string
        """
        if not events:
            return "No recent events"
        
        # Take last N events
        recent = events[-self._max_events:]
        
        lines = []
        for event in recent:
            event_type = event.get("type", "unknown")
            timestamp = event.get("timestamp", "")
            details = event.get("details", {})
            
            detail_str = ", ".join(f"{k}={v}" for k, v in list(details.items())[:3])
            lines.append(f"- [{timestamp}] {event_type}: {detail_str}")
        
        return "\n".join(lines)


def _extract_json(text: str) -> dict[str, Any]:
    """Extract JSON from text that may contain markdown or other content.
    
    Args:
        text: Text containing JSON
        
    Returns:
        Parsed JSON dictionary
    """
    # First, try direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Try to find JSON in code blocks
    json_pattern = r"```(?:json)?\s*(\{.*?\})\s*```"
    matches = re.findall(json_pattern, text, re.DOTALL)
    if matches:
        return json.loads(matches[0])
    
    # Try to find raw JSON object
    brace_start = text.find("{")
    brace_end = text.rfind("}")
    if brace_start != -1 and brace_end != -1:
        json_str = text[brace_start:brace_end + 1]
        return json.loads(json_str)
    
    raise ValueError("No valid JSON found in response")
