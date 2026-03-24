"""Tests for Step Parser."""

import pytest
from src.step_parser import StepType, ParsedStep, StepParser


class TestStepType:
    """Tests for StepType enum."""
    
    def test_step_types_exist(self):
        """Verify all step types exist."""
        assert StepType.GOTO == "goto"
        assert StepType.CLICK == "click"
        assert StepType.FILL == "fill"
        assert StepType.PRESS == "press"
        assert StepType.WAIT == "wait"
        assert StepType.EXPECT == "expect"
        assert StepType.SELECT == "select"
        assert StepType.HOVER == "hover"
        assert StepType.SCROLL == "scroll"
        assert StepType.UNKNOWN == "unknown"


class TestParsedStep:
    """Tests for ParsedStep dataclass."""
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        step = ParsedStep(
            step_type=StepType.CLICK,
            target="Login button",
            value=None,
            raw_text="Click on Login button",
            confidence=0.9,
        )
        
        result = step.to_dict()
        
        assert result["type"] == "click"
        assert result["target"] == "Login button"
        assert result["value"] is None
        assert result["raw"] == "Click on Login button"
        assert result["confidence"] == 0.9
    
    def test_from_dict(self):
        """Test creation from dictionary."""
        data = {
            "type": "fill",
            "target": "email field",
            "value": "test@example.com",
            "raw": "Enter test@example.com in email field",
        }
        
        step = ParsedStep.from_dict(data)
        
        assert step.step_type == StepType.FILL
        assert step.target == "email field"
        assert step.value == "test@example.com"


class TestStepParser:
    """Tests for StepParser."""
    
    @pytest.fixture
    def parser(self):
        """Create step parser."""
        return StepParser()
    
    def test_parse_goto(self, parser):
        """Test parsing goto steps."""
        text = "Go to https://example.com"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.GOTO
        assert "example.com" in steps[0].target
    
    def test_parse_goto_navigate(self, parser):
        """Test parsing navigate variation."""
        text = "Navigate to https://app.example.com/login"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.GOTO
    
    def test_parse_goto_open(self, parser):
        """Test parsing open variation."""
        text = "Open https://example.com"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.GOTO
    
    def test_parse_click(self, parser):
        """Test parsing click steps."""
        text = "Click on the Login button"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.CLICK
    
    def test_parse_click_quoted(self, parser):
        """Test parsing click with quoted target."""
        text = "Click on 'Submit'"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.CLICK
        assert "Submit" in steps[0].target
    
    def test_parse_fill_enter_in(self, parser):
        """Test parsing fill with 'enter X in Y' pattern."""
        text = "Enter 'test@email.com' in the email field"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.FILL
        assert "test@email.com" in steps[0].value
        assert "email" in steps[0].target.lower()
    
    def test_parse_fill_type_into(self, parser):
        """Test parsing fill with 'type X into Y' pattern."""
        text = "Type 'password123' into the password field"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.FILL
    
    def test_parse_press_enter(self, parser):
        """Test parsing press Enter."""
        text = "Press Enter"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.PRESS
        assert steps[0].target.lower() == "enter"
    
    def test_parse_wait_seconds(self, parser):
        """Test parsing wait with seconds."""
        text = "Wait for 5 seconds"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.WAIT
        assert steps[0].target == "5"
    
    def test_parse_wait_element(self, parser):
        """Test parsing wait for element."""
        text = "Wait for the loading spinner to appear"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.WAIT
    
    def test_parse_expect(self, parser):
        """Test parsing expect/verify steps."""
        text = "Verify that the welcome message is displayed"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.EXPECT
    
    def test_parse_expect_should_see(self, parser):
        """Test parsing 'should see' variation."""
        text = "Should see 'Login successful'"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.EXPECT
    
    def test_parse_select(self, parser):
        """Test parsing select steps."""
        text = "Select 'United States' from the country dropdown"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.SELECT
    
    def test_parse_hover(self, parser):
        """Test parsing hover steps."""
        text = "Hover over the menu item"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.HOVER
    
    def test_parse_multiple_steps(self, parser):
        """Test parsing multiple steps."""
        text = """1. Go to https://example.com
2. Click on Login
3. Enter 'user@email.com' in the email field
4. Press Enter"""
        
        steps = parser.parse(text)
        
        assert len(steps) == 4
        assert steps[0].step_type == StepType.GOTO
        assert steps[1].step_type == StepType.CLICK
        assert steps[2].step_type == StepType.FILL
        assert steps[3].step_type == StepType.PRESS
    
    def test_parse_numbered_steps(self, parser):
        """Test parsing with various numbering formats."""
        text = """1. Go to example.com
2) Click Login
- Enter email
* Press Submit"""
        
        steps = parser.parse(text)
        
        assert len(steps) == 4
    
    def test_parse_unknown_step(self, parser):
        """Test parsing unknown step type."""
        text = "Do something magical"
        steps = parser.parse(text)
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.UNKNOWN
        assert steps[0].confidence == 0.3
    
    def test_parse_empty_text(self, parser):
        """Test parsing empty text."""
        steps = parser.parse("")
        assert len(steps) == 0
    
    def test_parse_single(self, parser):
        """Test parsing single step."""
        step = parser.parse_single("Click the button")
        
        assert step.step_type == StepType.CLICK
    
    def test_add_custom_pattern(self, parser):
        """Test adding custom pattern."""
        parser.add_pattern(StepType.CLICK, r"tap\s+(?:on\s+)?(.+)")
        
        steps = parser.parse("Tap on the icon")
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.CLICK
    
    def test_get_supported_step_types(self, parser):
        """Test getting supported step types."""
        types = parser.get_supported_step_types()
        
        assert StepType.GOTO in types
        assert StepType.CLICK in types
        assert StepType.FILL in types
    
    def test_custom_patterns_initialization(self):
        """Test initialization with custom patterns."""
        custom = {
            StepType.CLICK: [r"push\s+(.+)"],
        }
        parser = StepParser(custom_patterns=custom)
        
        steps = parser.parse("Push the button")
        
        assert len(steps) == 1
        assert steps[0].step_type == StepType.CLICK
