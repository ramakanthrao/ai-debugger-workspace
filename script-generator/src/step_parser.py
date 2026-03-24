"""
Step Parser.

Parses reproduction steps from text into structured format.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
from enum import Enum
import re
import structlog

logger = structlog.get_logger()


class StepType(str, Enum):
    """Types of test steps."""
    GOTO = "goto"
    CLICK = "click"
    FILL = "fill"
    PRESS = "press"
    WAIT = "wait"
    EXPECT = "expect"
    SELECT = "select"
    HOVER = "hover"
    SCROLL = "scroll"
    UNKNOWN = "unknown"


@dataclass
class ParsedStep:
    """A parsed step from reproduction text."""
    step_type: StepType
    target: Optional[str]
    value: Optional[str]
    raw_text: str
    confidence: float = 0.8
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert step to dictionary."""
        return {
            "type": self.step_type.value,
            "target": self.target,
            "value": self.value,
            "raw": self.raw_text,
            "confidence": self.confidence,
            "metadata": self.metadata,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ParsedStep":
        """Create step from dictionary."""
        return cls(
            step_type=StepType(data.get("type", "unknown")),
            target=data.get("target"),
            value=data.get("value"),
            raw_text=data.get("raw", ""),
            confidence=data.get("confidence", 0.8),
            metadata=data.get("metadata", {}),
        )


class StepParser:
    """
    Parses reproduction steps into structured format.
    
    Recognizes patterns like:
    - "Go to https://..."
    - "Click on 'Login' button"
    - "Enter 'user@email.com' in the email field"
    - "Press Enter"
    - "Wait for the page to load"
    - "Verify that 'Welcome' message appears"
    
    Usage:
        parser = StepParser()
        steps = parser.parse("1. Go to https://example.com\\n2. Click Login")
        for step in steps:
            print(step.step_type, step.target)
    """
    
    PATTERNS: Dict[StepType, List[str]] = {
        StepType.GOTO: [
            r"(?:go to|navigate to|open|visit)\s+['\"]?([^'\"]+)['\"]?",
            r"url[:\s]+['\"]?([^'\"]+)['\"]?",
            r"access\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?(?:\s+page|\s+site|\s+url)?",
        ],
        StepType.PRESS: [
            r"^press\s+(?:the\s+)?(?:key\s+)?['\"]?(enter|tab|escape|esc|space|backspace|delete|up|down|left|right)['\"]?(?:\s+key)?$",
            r"^hit\s+(?:the\s+)?['\"]?(\w+)['\"]?(?:\s+key)?$",
        ],
        StepType.CLICK: [
            r"click\s+(?:on\s+)?(?:the\s+)?['\"]?([^'\"]+)['\"]?(?:\s+button|\s+link)?",
            r"(?:tap)\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?(?:\s+button)?",
        ],
        StepType.FILL: [
            r"(?:enter|type|input)\s+['\"]?([^'\"]+)['\"]?\s+(?:in|into)\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?",
            r"fill\s+(?:in\s+)?(?:the\s+)?['\"]?([^'\"]+)['\"]?\s+(?:field\s+)?with\s+['\"]?([^'\"]+)['\"]?",
            r"set\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?\s+(?:to|as)\s+['\"]?([^'\"]+)['\"]?",
        ],
        StepType._OLD_PRESS: [
            # Moved to top of dict
        ],
        StepType.WAIT: [
            r"wait\s+(?:for\s+)?(\d+)\s*(?:seconds?|s|ms|milliseconds?)?",
            r"wait\s+(?:for\s+)?(?:the\s+)?['\"]?([^'\"]+)['\"]?\s+(?:to\s+)?(?:appear|load|visible|display)",
            r"wait\s+(?:until\s+)?(?:the\s+)?['\"]?([^'\"]+)['\"]?\s+(?:is\s+)?(?:visible|loaded|displayed)",
        ],
        StepType.EXPECT: [
            r"(?:verify|check|expect|assert|confirm)\s+(?:that\s+)?['\"]?([^'\"]+)['\"]?(?:\s+is|\s+appears|\s+displays|\s+shows)",
            r"(?:should\s+)?(?:see|display|show)\s+['\"]?([^'\"]+)['\"]?",
            r"(?:the\s+)?['\"]?([^'\"]+)['\"]?\s+(?:should\s+be\s+)?(?:visible|displayed|shown)",
        ],
        StepType.SELECT: [
            r"select\s+['\"]?([^'\"]+)['\"]?\s+from\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?(?:\s+dropdown)?",
            r"choose\s+['\"]?([^'\"]+)['\"]?\s+(?:from|in)\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?",
        ],
        StepType.HOVER: [
            r"hover\s+(?:over\s+)?(?:the\s+)?['\"]?([^'\"]+)['\"]?",
            r"mouse\s+over\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?",
        ],
        StepType.SCROLL: [
            r"scroll\s+(?:to\s+)?(?:the\s+)?['\"]?([^'\"]+)['\"]?",
            r"scroll\s+(up|down|left|right)(?:\s+to\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?)?",
        ],
    }
    
    def __init__(self, custom_patterns: Optional[Dict[StepType, List[str]]] = None):
        """
        Initialize step parser.
        
        Args:
            custom_patterns: Additional patterns to use
        """
        self._patterns = dict(self.PATTERNS)
        if custom_patterns:
            for step_type, patterns in custom_patterns.items():
                if step_type in self._patterns:
                    self._patterns[step_type].extend(patterns)
                else:
                    self._patterns[step_type] = patterns
        
        # Compile patterns for efficiency
        self._compiled_patterns: Dict[StepType, List[re.Pattern]] = {}
        for step_type, patterns in self._patterns.items():
            self._compiled_patterns[step_type] = [
                re.compile(p, re.IGNORECASE) for p in patterns
            ]
    
    def parse(self, text: str) -> List[ParsedStep]:
        """
        Parse text into steps.
        
        Args:
            text: Raw text with steps
        
        Returns:
            List of parsed steps
        """
        steps = []
        
        # Split into lines
        lines = self._extract_lines(text)
        
        for line in lines:
            step = self._parse_line(line)
            if step:
                steps.append(step)
        
        logger.info("parsed_steps", count=len(steps), from_lines=len(lines))
        return steps
    
    def parse_single(self, text: str) -> ParsedStep:
        """
        Parse a single step.
        
        Args:
            text: Single step text
        
        Returns:
            Parsed step
        """
        step = self._parse_line(text.strip())
        return step or ParsedStep(
            step_type=StepType.UNKNOWN,
            target=None,
            value=text,
            raw_text=text,
            confidence=0.3,
        )
    
    def _extract_lines(self, text: str) -> List[str]:
        """Extract step lines from text."""
        lines = []
        
        # Split by newlines
        for line in text.split("\n"):
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # Remove numbered prefixes (1., 2., -, *, •, etc.)
            line = re.sub(r"^[\d\.\)\-\*\•\○\■\□]+\s*", "", line)
            
            # Remove common prefixes
            line = re.sub(r"^(?:step\s*\d*:?\s*)", "", line, flags=re.IGNORECASE)
            
            if line:
                lines.append(line)
        
        return lines
    
    def _parse_line(self, line: str) -> Optional[ParsedStep]:
        """Parse a single line into a step."""
        line_stripped = line.strip()
        if not line_stripped:
            return None
        
        for step_type, patterns in self._compiled_patterns.items():
            for pattern in patterns:
                match = pattern.search(line_stripped)
                if match:
                    groups = match.groups()
                    
                    # Handle different group structures based on step type
                    if step_type == StepType.FILL and len(groups) >= 2:
                        # First pattern: "enter X in Y" -> value=X, target=Y
                        # Second pattern: "fill Y with X" -> target=Y, value=X
                        if "with" in line_stripped.lower():
                            return ParsedStep(
                                step_type=step_type,
                                target=groups[0],  # field name
                                value=groups[1],   # value to enter
                                raw_text=line,
                            )
                        else:
                            return ParsedStep(
                                step_type=step_type,
                                target=groups[1],  # field name
                                value=groups[0],   # value to enter
                                raw_text=line,
                            )
                    elif step_type == StepType.SELECT and len(groups) >= 2:
                        return ParsedStep(
                            step_type=step_type,
                            target=groups[1],  # dropdown
                            value=groups[0],   # option
                            raw_text=line,
                        )
                    else:
                        return ParsedStep(
                            step_type=step_type,
                            target=groups[0] if groups else None,
                            value=groups[1] if len(groups) > 1 else None,
                            raw_text=line,
                        )
        
        # Unknown step type
        return ParsedStep(
            step_type=StepType.UNKNOWN,
            target=None,
            value=line,
            raw_text=line,
            confidence=0.3,
        )
    
    def get_supported_step_types(self) -> List[StepType]:
        """Get list of supported step types."""
        return list(self._patterns.keys())
    
    def add_pattern(self, step_type: StepType, pattern: str) -> None:
        """
        Add a custom pattern for a step type.
        
        Args:
            step_type: The step type
            pattern: Regex pattern to add
        """
        if step_type not in self._patterns:
            self._patterns[step_type] = []
            self._compiled_patterns[step_type] = []
        
        self._patterns[step_type].append(pattern)
        self._compiled_patterns[step_type].append(
            re.compile(pattern, re.IGNORECASE)
        )
