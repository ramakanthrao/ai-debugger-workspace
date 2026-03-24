"""Tests for Playwright Builder."""

import pytest
from src.step_parser import StepType, ParsedStep
from src.playwright_builder import PlaywrightBuilder, BuilderConfig, SelectorMapping


class TestBuilderConfig:
    """Tests for BuilderConfig."""
    
    def test_defaults(self):
        """Test default configuration."""
        config = BuilderConfig()
        
        assert config.indent == "  "
        assert config.use_typescript is False
        assert config.include_comments is True
        assert config.default_timeout == 30000
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        config = BuilderConfig(indent="    ", use_typescript=True)
        result = config.to_dict()
        
        assert result["indent"] == "    "
        assert result["use_typescript"] is True
    
    def test_from_dict(self):
        """Test creation from dictionary."""
        data = {"indent": "\t", "include_comments": False}
        config = BuilderConfig.from_dict(data)
        
        assert config.indent == "\t"
        assert config.include_comments is False


class TestSelectorMapping:
    """Tests for SelectorMapping."""
    
    def test_creation(self):
        """Test creating a selector mapping."""
        mapping = SelectorMapping("login", "button.login", priority=10)
        
        assert mapping.description == "login"
        assert mapping.selector == "button.login"
        assert mapping.priority == 10


class TestPlaywrightBuilder:
    """Tests for PlaywrightBuilder."""
    
    @pytest.fixture
    def builder(self):
        """Create Playwright builder."""
        return PlaywrightBuilder()
    
    @pytest.fixture
    def builder_no_comments(self):
        """Create builder without comments."""
        config = BuilderConfig(include_comments=False)
        return PlaywrightBuilder(config=config)
    
    def test_build_goto(self, builder):
        """Test building goto step."""
        step = ParsedStep(
            step_type=StepType.GOTO,
            target="https://example.com",
            value=None,
            raw_text="Go to https://example.com",
        )
        
        code = builder.build_single(step)
        
        assert "page.goto" in code
        assert "example.com" in code
    
    def test_build_goto_adds_https(self, builder):
        """Test that goto adds https if missing."""
        step = ParsedStep(
            step_type=StepType.GOTO,
            target="example.com",
            value=None,
            raw_text="Go to example.com",
        )
        
        code = builder.build_single(step)
        
        assert "https://example.com" in code
    
    def test_build_click(self, builder):
        """Test building click step."""
        step = ParsedStep(
            step_type=StepType.CLICK,
            target="Login button",
            value=None,
            raw_text="Click on Login button",
        )
        
        code = builder.build_single(step)
        
        assert "page.click" in code
    
    def test_build_click_login_selector(self, builder):
        """Test that login gets proper selector."""
        step = ParsedStep(
            step_type=StepType.CLICK,
            target="login button",
            value=None,
            raw_text="Click login",
        )
        
        code = builder.build_single(step)
        
        assert "button:has-text('Login')" in code
    
    def test_build_fill(self, builder):
        """Test building fill step."""
        step = ParsedStep(
            step_type=StepType.FILL,
            target="email field",
            value="test@example.com",
            raw_text="Enter test@example.com in email field",
        )
        
        code = builder.build_single(step)
        
        assert "page.fill" in code
        assert "test@example.com" in code
    
    def test_build_fill_escapes_quotes(self, builder):
        """Test that fill escapes single quotes."""
        step = ParsedStep(
            step_type=StepType.FILL,
            target="name field",
            value="O'Brien",
            raw_text="Enter O'Brien in name field",
        )
        
        code = builder.build_single(step)
        
        assert "O\\'Brien" in code
    
    def test_build_press(self, builder):
        """Test building press step."""
        step = ParsedStep(
            step_type=StepType.PRESS,
            target="Enter",
            value=None,
            raw_text="Press Enter",
        )
        
        code = builder.build_single(step)
        
        assert "page.keyboard.press" in code
        assert "Enter" in code
    
    def test_build_press_normalizes_key(self, builder):
        """Test that press normalizes key names."""
        step = ParsedStep(
            step_type=StepType.PRESS,
            target="esc",
            value=None,
            raw_text="Press esc",
        )
        
        code = builder.build_single(step)
        
        assert "Escape" in code
    
    def test_build_wait_timeout(self, builder):
        """Test building wait with timeout."""
        step = ParsedStep(
            step_type=StepType.WAIT,
            target="5",
            value=None,
            raw_text="Wait for 5 seconds",
        )
        
        code = builder.build_single(step)
        
        assert "waitForTimeout" in code
        assert "5000" in code
    
    def test_build_wait_selector(self, builder):
        """Test building wait for selector."""
        step = ParsedStep(
            step_type=StepType.WAIT,
            target="loading spinner",
            value=None,
            raw_text="Wait for loading spinner to appear",
        )
        
        code = builder.build_single(step)
        
        assert "waitForSelector" in code
    
    def test_build_wait_load(self, builder):
        """Test building wait for page load."""
        step = ParsedStep(
            step_type=StepType.WAIT,
            target="page to load",
            value=None,
            raw_text="Wait for page to load",
        )
        
        code = builder.build_single(step)
        
        assert "waitForLoadState" in code
    
    def test_build_expect(self, builder):
        """Test building expect step."""
        step = ParsedStep(
            step_type=StepType.EXPECT,
            target="welcome message",
            value=None,
            raw_text="Verify welcome message is displayed",
        )
        
        code = builder.build_single(step)
        
        assert "expect" in code
        assert "toBeVisible" in code
    
    def test_build_select(self, builder):
        """Test building select step."""
        step = ParsedStep(
            step_type=StepType.SELECT,
            target="country dropdown",
            value="USA",
            raw_text="Select USA from country dropdown",
        )
        
        code = builder.build_single(step)
        
        assert "selectOption" in code
        assert "USA" in code
    
    def test_build_hover(self, builder):
        """Test building hover step."""
        step = ParsedStep(
            step_type=StepType.HOVER,
            target="menu item",
            value=None,
            raw_text="Hover over menu item",
        )
        
        code = builder.build_single(step)
        
        assert "page.hover" in code
    
    def test_build_scroll_down(self, builder):
        """Test building scroll down."""
        step = ParsedStep(
            step_type=StepType.SCROLL,
            target="down",
            value=None,
            raw_text="Scroll down",
        )
        
        code = builder.build_single(step)
        
        assert "scrollBy" in code
    
    def test_build_scroll_to_element(self, builder):
        """Test building scroll to element."""
        step = ParsedStep(
            step_type=StepType.SCROLL,
            target="footer",
            value=None,
            raw_text="Scroll to footer",
        )
        
        code = builder.build_single(step)
        
        assert "scrollIntoViewIfNeeded" in code
    
    def test_build_unknown(self, builder):
        """Test building unknown step as comment."""
        step = ParsedStep(
            step_type=StepType.UNKNOWN,
            target=None,
            value="Do something",
            raw_text="Do something magical",
        )
        
        code = builder.build_single(step)
        
        assert "// TODO:" in code
        assert "Do something magical" in code
    
    def test_build_steps_multiple(self, builder_no_comments):
        """Test building multiple steps."""
        steps = [
            ParsedStep(StepType.GOTO, "https://example.com", None, "Go to example.com"),
            ParsedStep(StepType.CLICK, "login", None, "Click login"),
        ]
        
        code = builder_no_comments.build_steps(steps)
        
        assert "page.goto" in code
        assert "page.click" in code
    
    def test_build_steps_with_comments(self, builder):
        """Test building steps includes comments."""
        steps = [
            ParsedStep(StepType.GOTO, "https://example.com", None, "Go to example.com"),
        ]
        
        code = builder.build_steps(steps)
        
        assert "// Step 1:" in code
    
    def test_infer_selector_email(self, builder):
        """Test selector inference for email."""
        step = ParsedStep(
            step_type=StepType.CLICK,
            target="email input",
            value=None,
            raw_text="Click email input",
        )
        
        code = builder.build_single(step)
        
        assert "type='email'" in code or "name='email'" in code
    
    def test_infer_selector_password(self, builder):
        """Test selector inference for password."""
        step = ParsedStep(
            step_type=StepType.CLICK,
            target="password field",
            value=None,
            raw_text="Click password field",
        )
        
        code = builder.build_single(step)
        
        assert "type='password'" in code
    
    def test_infer_selector_id(self, builder):
        """Test selector inference for ID."""
        step = ParsedStep(
            step_type=StepType.CLICK,
            target="#submit-btn",
            value=None,
            raw_text="Click #submit-btn",
        )
        
        code = builder.build_single(step)
        
        assert "#submit-btn" in code
    
    def test_add_selector_mapping(self, builder):
        """Test adding custom selector mapping."""
        builder.add_selector_mapping("checkout", "button.checkout-btn", priority=10)
        
        step = ParsedStep(
            step_type=StepType.CLICK,
            target="checkout button",
            value=None,
            raw_text="Click checkout button",
        )
        
        code = builder.build_single(step)
        
        assert "button.checkout-btn" in code
    
    def test_register_custom_handler(self, builder):
        """Test registering custom handler."""
        def custom_handler(step):
            return f"// Custom: {step.target}"
        
        builder.register_handler(StepType.GOTO, custom_handler)
        
        step = ParsedStep(StepType.GOTO, "test", None, "test")
        code = builder.build_single(step)
        
        assert "// Custom: test" in code
    
    def test_config_property(self, builder):
        """Test accessing config property."""
        assert builder.config is not None
        assert isinstance(builder.config, BuilderConfig)
