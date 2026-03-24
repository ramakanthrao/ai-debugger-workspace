"""
Pattern Detector.

Detects failure patterns in CDP events.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import re
import structlog

from .cdp_listener import CDPEvent, CDPEventType

logger = structlog.get_logger()


@dataclass
class FailurePattern:
    """A detected failure pattern."""
    
    pattern_type: str
    description: str
    events: List[CDPEvent] = field(default_factory=list)
    confidence: float = 0.0
    suggested_action: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert pattern to dictionary."""
        return {
            "pattern_type": self.pattern_type,
            "description": self.description,
            "confidence": self.confidence,
            "suggested_action": self.suggested_action,
            "metadata": self.metadata,
            "event_count": len(self.events),
        }


class PatternDetector:
    """
    Detects common failure patterns in events.
    
    Patterns detected:
    - Selector not found (timeout waiting for selector)
    - Element not visible
    - Network failures
    - JavaScript errors (TypeError, ReferenceError, etc.)
    - Assertion failures
    - Timeout errors
    
    Usage:
        detector = PatternDetector()
        patterns = detector.detect(events)
        selector = detector.extract_failed_selector(events)
    """
    
    # Selector-related error patterns
    SELECTOR_PATTERNS = [
        r"waiting for selector[:\s]+['\"]?([^'\"]+)['\"]?",
        r"selector[:\s]+['\"]?([^'\"]+)['\"]?\s+not found",
        r"locator[:\s]+['\"]?([^'\"]+)['\"]?\s+timed out",
        r"Element not found[:\s]+['\"]?([^'\"]+)['\"]?",
        r"Unable to find element[:\s]+['\"]?([^'\"]+)['\"]?",
        r"No element found for selector[:\s]+['\"]?([^'\"]+)['\"]?",
    ]
    
    # Timeout patterns
    TIMEOUT_PATTERNS = [
        r"timeout[:\s]+(\d+)ms exceeded",
        r"timed out after (\d+)",
        r"TimeoutError[:\s]+",
    ]
    
    # Assertion patterns
    ASSERTION_PATTERNS = [
        r"AssertionError[:\s]+(.+)",
        r"Expected[:\s]+(.+)\s+to\s+(be|equal|have|match)",
        r"expect\(.+\)\.(to|not)",
    ]
    
    def __init__(self, timeout_threshold_ms: int = 30000):
        """
        Initialize pattern detector.
        
        Args:
            timeout_threshold_ms: Threshold for timeout detection
        """
        self._timeout_threshold_ms = timeout_threshold_ms
    
    def detect(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """
        Detect patterns in events.
        
        Args:
            events: List of CDP events to analyze
            
        Returns:
            List of detected failure patterns
        """
        patterns = []
        
        patterns.extend(self._detect_selector_failures(events))
        patterns.extend(self._detect_network_failures(events))
        patterns.extend(self._detect_js_errors(events))
        patterns.extend(self._detect_timeout_errors(events))
        patterns.extend(self._detect_assertion_failures(events))
        
        return patterns
    
    def _detect_selector_failures(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect selector-related failures."""
        patterns = []
        
        exceptions = [e for e in events if e.type == CDPEventType.EXCEPTION]
        
        for exc in exceptions:
            message = exc.data.get("message", "") or ""
            
            for pattern in self.SELECTOR_PATTERNS:
                match = re.search(pattern, message, re.IGNORECASE)
                if match:
                    selector = match.group(1)
                    patterns.append(FailurePattern(
                        pattern_type="selector_not_found",
                        description=f"Selector not found: {selector}",
                        events=[exc],
                        confidence=0.9,
                        suggested_action="heal_selector",
                        metadata={"selector": selector},
                    ))
                    break
        
        return patterns
    
    def _detect_network_failures(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect network-related failures."""
        patterns = []
        
        network_failures = [e for e in events if e.type == CDPEventType.NETWORK_FAILED]
        
        if len(network_failures) >= 3:
            patterns.append(FailurePattern(
                pattern_type="network_issues",
                description=f"Multiple network failures detected ({len(network_failures)})",
                events=network_failures,
                confidence=0.8,
                suggested_action="check_network",
                metadata={"failure_count": len(network_failures)},
            ))
        elif len(network_failures) >= 1:
            for failure in network_failures:
                error = failure.data.get("error", "Unknown error")
                patterns.append(FailurePattern(
                    pattern_type="network_failure",
                    description=f"Network failure: {error}",
                    events=[failure],
                    confidence=0.7,
                    suggested_action="retry_request",
                    metadata={"error": error},
                ))
        
        return patterns
    
    def _detect_js_errors(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect JavaScript errors."""
        patterns = []
        
        exceptions = [e for e in events if e.type == CDPEventType.EXCEPTION]
        
        for exc in exceptions:
            exception_data = exc.data.get("exception", {})
            class_name = exception_data.get("className", "")
            message = exc.data.get("message", "") or ""
            
            if class_name in ["TypeError", "ReferenceError", "SyntaxError", "RangeError"]:
                patterns.append(FailurePattern(
                    pattern_type="js_error",
                    description=f"{class_name}: {message}",
                    events=[exc],
                    confidence=0.95,
                    suggested_action="fix_js_error",
                    metadata={
                        "error_class": class_name,
                        "message": message,
                    },
                ))
        
        return patterns
    
    def _detect_timeout_errors(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect timeout errors."""
        patterns = []
        
        exceptions = [e for e in events if e.type == CDPEventType.EXCEPTION]
        
        for exc in exceptions:
            message = exc.data.get("message", "") or ""
            
            for pattern in self.TIMEOUT_PATTERNS:
                match = re.search(pattern, message, re.IGNORECASE)
                if match:
                    timeout_ms = None
                    if match.lastindex and match.lastindex >= 1:
                        try:
                            timeout_ms = int(match.group(1))
                        except (ValueError, IndexError):
                            pass
                    
                    patterns.append(FailurePattern(
                        pattern_type="timeout",
                        description=f"Timeout error: {message[:100]}",
                        events=[exc],
                        confidence=0.85,
                        suggested_action="increase_timeout",
                        metadata={"timeout_ms": timeout_ms},
                    ))
                    break
        
        return patterns
    
    def _detect_assertion_failures(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect assertion failures."""
        patterns = []
        
        # Check console errors for assertions
        console_events = [e for e in events if e.type == CDPEventType.CONSOLE]
        error_consoles = [e for e in console_events if e.data.get("level") == "error"]
        
        for console_event in error_consoles:
            text = console_event.data.get("text", "") or ""
            
            for pattern in self.ASSERTION_PATTERNS:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    patterns.append(FailurePattern(
                        pattern_type="assertion_failure",
                        description=f"Assertion failed: {text[:100]}",
                        events=[console_event],
                        confidence=0.9,
                        suggested_action="fix_assertion",
                    ))
                    break
        
        return patterns
    
    def extract_failed_selector(self, events: List[CDPEvent]) -> Optional[str]:
        """
        Extract the failed selector from events.
        
        Args:
            events: List of CDP events
            
        Returns:
            Failed selector string or None
        """
        for exc in events:
            if exc.type != CDPEventType.EXCEPTION:
                continue
            
            message = exc.data.get("message", "") or ""
            
            for pattern in self.SELECTOR_PATTERNS:
                match = re.search(pattern, message, re.IGNORECASE)
                if match:
                    return match.group(1)
        
        return None
    
    def get_pattern_summary(self, patterns: List[FailurePattern]) -> Dict[str, Any]:
        """
        Get summary of detected patterns.
        
        Args:
            patterns: List of detected patterns
            
        Returns:
            Summary dictionary
        """
        by_type: Dict[str, int] = {}
        for pattern in patterns:
            by_type[pattern.pattern_type] = by_type.get(pattern.pattern_type, 0) + 1
        
        return {
            "total_patterns": len(patterns),
            "by_type": by_type,
            "high_confidence": len([p for p in patterns if p.confidence >= 0.8]),
            "selectors": [
                p.metadata.get("selector")
                for p in patterns
                if p.pattern_type == "selector_not_found"
            ],
        }
