"""
Playwright Builder.

Builds Playwright code from parsed steps.
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional
from .step_parser import ParsedStep, StepType
import structlog

logger = structlog.get_logger()


@dataclass
class BuilderConfig:
    """Configuration for Playwright builder."""
    indent: str = "  "
    use_typescript: bool = False
    include_comments: bool = True
    default_timeout: int = 30000
    screenshot_on_failure: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "indent": self.indent,
            "use_typescript": self.use_typescript,
            "include_comments": self.include_comments,
            "default_timeout": self.default_timeout,
            "screenshot_on_failure": self.screenshot_on_failure,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "BuilderConfig":
        """Create from dictionary."""
        return cls(
            indent=data.get("indent", "  "),
            use_typescript=data.get("use_typescript", False),
            include_comments=data.get("include_comments", True),
            default_timeout=data.get("default_timeout", 30000),
            screenshot_on_failure=data.get("screenshot_on_failure", True),
        )


@dataclass
class SelectorMapping:
    """Mapping from description to selector."""
    description: str
    selector: str
    priority: int = 0  # Higher priority = checked first


class PlaywrightBuilder:
    """
    Builds Playwright code from parsed steps.
    
    Generates:
    - page.goto()
    - page.click()
    - page.fill()
    - page.keyboard.press()
    - expect() assertions
    
    Usage:
        builder = PlaywrightBuilder()
        code = builder.build_steps(parsed_steps)
        print(code)
    """
    
    # Common element patterns for selector inference
    DEFAULT_SELECTOR_MAPPINGS: List[SelectorMapping] = [
        SelectorMapping("login", "button:has-text('Login')", 10),
        SelectorMapping("log in", "button:has-text('Log in')", 10),
        SelectorMapping("submit", "button[type='submit']", 10),
        SelectorMapping("sign in", "button:has-text('Sign in')", 10),
        SelectorMapping("sign up", "button:has-text('Sign up')", 10),
        SelectorMapping("register", "button:has-text('Register')", 10),
        SelectorMapping("email", "input[type='email'], input[name='email']", 5),
        SelectorMapping("password", "input[type='password']", 5),
        SelectorMapping("username", "input[name='username'], input[id='username']", 5),
        SelectorMapping("search", "input[type='search'], input[name='search'], input[placeholder*='Search']", 5),
        SelectorMapping("name", "input[name='name'], input[id='name']", 3),
        SelectorMapping("first name", "input[name='firstName'], input[id='firstName']", 5),
        SelectorMapping("last name", "input[name='lastName'], input[id='lastName']", 5),
        SelectorMapping("phone", "input[type='tel'], input[name='phone']", 5),
        SelectorMapping("cancel", "button:has-text('Cancel')", 5),
        SelectorMapping("close", "button:has-text('Close'), [aria-label='Close']", 5),
        SelectorMapping("save", "button:has-text('Save')", 5),
        SelectorMapping("delete", "button:has-text('Delete')", 5),
        SelectorMapping("confirm", "button:has-text('Confirm')", 5),
        SelectorMapping("ok", "button:has-text('OK')", 5),
        SelectorMapping("next", "button:has-text('Next')", 5),
        SelectorMapping("previous", "button:has-text('Previous')", 5),
        SelectorMapping("back", "button:has-text('Back')", 5),
    ]
    
    def __init__(
        self,
        config: Optional[BuilderConfig] = None,
        custom_mappings: Optional[List[SelectorMapping]] = None,
    ):
        """
        Initialize builder.
        
        Args:
            config: Builder configuration
            custom_mappings: Custom selector mappings
        """
        self._config = config or BuilderConfig()
        self._mappings = list(self.DEFAULT_SELECTOR_MAPPINGS)
        if custom_mappings:
            self._mappings.extend(custom_mappings)
        
        # Sort by priority (higher first)
        self._mappings.sort(key=lambda m: m.priority, reverse=True)
        
        # Step handlers
        self._handlers: Dict[StepType, Callable[[ParsedStep], str]] = {
            StepType.GOTO: self._build_goto,
            StepType.CLICK: self._build_click,
            StepType.FILL: self._build_fill,
            StepType.PRESS: self._build_press,
            StepType.WAIT: self._build_wait,
            StepType.EXPECT: self._build_expect,
            StepType.SELECT: self._build_select,
            StepType.HOVER: self._build_hover,
            StepType.SCROLL: self._build_scroll,
            StepType.UNKNOWN: self._build_comment,
        }
    
    @property
    def config(self) -> BuilderConfig:
        """Get builder configuration."""
        return self._config
    
    def build_steps(self, steps: List[ParsedStep]) -> str:
        """
        Build Playwright code from steps.
        
        Args:
            steps: List of parsed steps
        
        Returns:
            Playwright code as string
        """
        code_lines = []
        
        for i, step in enumerate(steps):
            # Add comment if enabled
            if self._config.include_comments and step.step_type != StepType.UNKNOWN:
                comment = f"// Step {i + 1}: {step.raw_text}"
                code_lines.append(f"{self._config.indent}{comment}")
            
            code = self._build_step(step)
            if code:
                code_lines.append(f"{self._config.indent}{code}")
                code_lines.append("")  # Empty line between steps
        
        return "\n".join(code_lines).rstrip()
    
    def build_single(self, step: ParsedStep) -> str:
        """
        Build code for a single step.
        
        Args:
            step: Parsed step
        
        Returns:
            Code line
        """
        return self._build_step(step)
    
    def _build_step(self, step: ParsedStep) -> str:
        """Build code for a single step."""
        handler = self._handlers.get(step.step_type, self._build_comment)
        return handler(step)
    
    def _build_goto(self, step: ParsedStep) -> str:
        """Build goto step."""
        url = step.target or ""
        
        # Ensure URL has protocol
        if url and not url.startswith(("http://", "https://", "/")):
            url = f"https://{url}"
        
        return f"await page.goto('{url}');"
    
    def _build_click(self, step: ParsedStep) -> str:
        """Build click step."""
        target = step.target or ""
        selector = self._infer_selector(target)
        return f"await page.click('{selector}');"
    
    def _build_fill(self, step: ParsedStep) -> str:
        """Build fill step."""
        target = step.target or ""
        value = step.value or ""
        selector = self._infer_selector(target)
        
        # Escape single quotes in value
        value_escaped = value.replace("'", "\\'")
        return f"await page.fill('{selector}', '{value_escaped}');"
    
    def _build_press(self, step: ParsedStep) -> str:
        """Build keyboard press step."""
        key = step.target or "Enter"
        
        # Normalize key name
        key_map = {
            "enter": "Enter",
            "tab": "Tab",
            "escape": "Escape",
            "esc": "Escape",
            "space": "Space",
            "backspace": "Backspace",
            "delete": "Delete",
            "up": "ArrowUp",
            "down": "ArrowDown",
            "left": "ArrowLeft",
            "right": "ArrowRight",
        }
        
        normalized_key = key_map.get(key.lower(), key.capitalize())
        return f"await page.keyboard.press('{normalized_key}');"
    
    def _build_wait(self, step: ParsedStep) -> str:
        """Build wait step."""
        target = step.target or ""
        
        # Check if it's a numeric wait
        if target.isdigit():
            ms = int(target) * 1000  # Assume seconds
            return f"await page.waitForTimeout({ms});"
        
        # Check for common wait patterns
        if any(word in target.lower() for word in ["load", "ready", "page"]):
            return "await page.waitForLoadState('networkidle');"
        
        # Wait for selector
        selector = self._infer_selector(target)
        return f"await page.waitForSelector('{selector}');"
    
    def _build_expect(self, step: ParsedStep) -> str:
        """Build expect/assertion step."""
        target = step.target or ""
        
        # Check for text-based expectations
        if any(word in target.lower() for word in ["message", "text", "error", "success"]):
            return f"await expect(page.locator('text={target}')).toBeVisible();"
        
        selector = self._infer_selector(target)
        return f"await expect(page.locator('{selector}')).toBeVisible();"
    
    def _build_select(self, step: ParsedStep) -> str:
        """Build select option step."""
        target = step.target or ""  # dropdown selector
        value = step.value or ""    # option value
        selector = self._infer_selector(target)
        
        # Escape single quotes
        value_escaped = value.replace("'", "\\'")
        return f"await page.selectOption('{selector}', '{value_escaped}');"
    
    def _build_hover(self, step: ParsedStep) -> str:
        """Build hover step."""
        target = step.target or ""
        selector = self._infer_selector(target)
        return f"await page.hover('{selector}');"
    
    def _build_scroll(self, step: ParsedStep) -> str:
        """Build scroll step."""
        target = step.target or ""
        
        # Check for directional scroll
        direction_map = {
            "up": "await page.evaluate(() => window.scrollBy(0, -500));",
            "down": "await page.evaluate(() => window.scrollBy(0, 500));",
            "top": "await page.evaluate(() => window.scrollTo(0, 0));",
            "bottom": "await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));",
        }
        
        for direction, code in direction_map.items():
            if direction in target.lower():
                return code
        
        # Scroll to element
        selector = self._infer_selector(target)
        return f"await page.locator('{selector}').scrollIntoViewIfNeeded();"
    
    def _build_comment(self, step: ParsedStep) -> str:
        """Build comment for unknown step."""
        text = step.raw_text.replace("*/", "* /")  # Escape comment terminators
        return f"// TODO: {text}"
    
    def _infer_selector(self, text: str) -> str:
        """
        Infer a selector from descriptive text.
        
        Args:
            text: Element description
        
        Returns:
            CSS/Playwright selector
        """
        if not text:
            return ""
        
        text_lower = text.lower().strip()
        
        # Check against known mappings
        for mapping in self._mappings:
            if mapping.description in text_lower:
                return mapping.selector
        
        # Check for ID-like patterns
        if text.startswith("#"):
            return text
        
        # Check for class-like patterns
        if text.startswith("."):
            return text
        
        # Check for data-testid pattern
        if "testid" in text_lower or "data-" in text_lower:
            return f"[data-testid='{text}']"
        
        # Return text-based selector as fallback
        return f"text={text}"
    
    def add_selector_mapping(
        self,
        description: str,
        selector: str,
        priority: int = 0,
    ) -> None:
        """
        Add a custom selector mapping.
        
        Args:
            description: Text description to match
            selector: Playwright selector
            priority: Match priority
        """
        mapping = SelectorMapping(description, selector, priority)
        self._mappings.append(mapping)
        self._mappings.sort(key=lambda m: m.priority, reverse=True)
    
    def register_handler(
        self,
        step_type: StepType,
        handler: Callable[[ParsedStep], str],
    ) -> None:
        """
        Register a custom step handler.
        
        Args:
            step_type: Step type to handle
            handler: Handler function
        """
        self._handlers[step_type] = handler
