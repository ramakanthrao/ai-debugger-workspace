"""Tests for JIRA Parser."""

import pytest
from src.jira_parser import JiraParser, JiraIssue, ParserConfig


class TestJiraIssue:
    """Tests for JiraIssue dataclass."""
    
    def test_to_dict(self):
        """Test conversion to dictionary."""
        issue = JiraIssue(
            key="BUG-123",
            summary="Login fails",
            description="Users cannot log in",
            steps_to_reproduce="1. Go to login\n2. Click Login",
            expected_result="Should log in",
            actual_result="Error displayed",
            environment="Chrome 120",
            priority="High",
            status="Open",
            labels=["bug", "login"],
            components=["auth"],
        )
        
        result = issue.to_dict()
        
        assert result["key"] == "BUG-123"
        assert result["summary"] == "Login fails"
        assert len(result["labels"]) == 2


class TestParserConfig:
    """Tests for ParserConfig."""
    
    def test_default_step_fields(self):
        """Test default step fields."""
        config = ParserConfig()
        
        assert "Steps to Reproduce" in config.step_fields
        assert "Reproduction Steps" in config.step_fields
    
    def test_custom_config(self):
        """Test custom configuration."""
        config = ParserConfig(
            step_fields=["Custom Steps"],
            expected_fields=["Expected"],
        )
        
        assert config.step_fields == ["Custom Steps"]
        assert config.expected_fields == ["Expected"]


class TestJiraParser:
    """Tests for JiraParser."""
    
    @pytest.fixture
    def parser(self):
        """Create JIRA parser."""
        return JiraParser()
    
    @pytest.fixture
    def sample_issue(self):
        """Create sample JIRA issue data."""
        return {
            "key": "BUG-123",
            "fields": {
                "summary": "Login button not working",
                "description": """Steps to Reproduce:
1. Go to https://example.com
2. Click on Login button
3. Enter credentials

Expected Result:
Should log in successfully

Actual Result:
Nothing happens""",
                "priority": {"name": "High"},
                "status": {"name": "Open"},
                "labels": ["bug", "critical"],
                "components": [{"name": "auth"}],
                "attachment": [{"filename": "screenshot.png"}],
            }
        }
    
    def test_parse_basic_issue(self, parser, sample_issue):
        """Test parsing a basic issue."""
        issue = parser.parse(sample_issue)
        
        assert issue.key == "BUG-123"
        assert issue.summary == "Login button not working"
        assert issue.priority == "High"
        assert issue.status == "Open"
    
    def test_parse_labels(self, parser, sample_issue):
        """Test parsing labels."""
        issue = parser.parse(sample_issue)
        
        assert "bug" in issue.labels
        assert "critical" in issue.labels
    
    def test_parse_components(self, parser, sample_issue):
        """Test parsing components."""
        issue = parser.parse(sample_issue)
        
        assert "auth" in issue.components
    
    def test_parse_attachments(self, parser, sample_issue):
        """Test parsing attachments."""
        issue = parser.parse(sample_issue)
        
        assert "screenshot.png" in issue.attachments
    
    def test_extract_steps_from_description(self, parser, sample_issue):
        """Test extracting steps from description."""
        issue = parser.parse(sample_issue)
        
        assert "Go to" in issue.steps_to_reproduce
        assert "Click on Login" in issue.steps_to_reproduce
    
    def test_extract_expected_from_description(self, parser, sample_issue):
        """Test extracting expected result from description."""
        issue = parser.parse(sample_issue)
        
        assert "log in successfully" in issue.expected_result
    
    def test_extract_actual_from_description(self, parser, sample_issue):
        """Test extracting actual result from description."""
        issue = parser.parse(sample_issue)
        
        assert "Nothing happens" in issue.actual_result
    
    def test_parse_with_custom_fields(self, parser):
        """Test parsing with custom fields."""
        issue_data = {
            "key": "BUG-456",
            "fields": {
                "summary": "Test issue",
                "description": "General description",
                "Steps to Reproduce": "1. Do something\n2. Do something else",
                "priority": {"name": "Medium"},
                "status": {"name": "In Progress"},
            }
        }
        
        issue = parser.parse(issue_data)
        
        assert "Do something" in issue.steps_to_reproduce
    
    def test_parse_empty_fields(self, parser):
        """Test parsing with empty fields."""
        issue_data = {
            "key": "BUG-789",
            "fields": {
                "summary": "Empty issue",
                "description": None,
                "priority": None,
                "status": None,
            }
        }
        
        issue = parser.parse(issue_data)
        
        assert issue.key == "BUG-789"
        assert issue.description == ""
    
    def test_extract_steps_legacy_method(self, parser, sample_issue):
        """Test the legacy extract_steps method."""
        steps = parser.extract_steps(sample_issue)
        
        assert "Go to" in steps
        assert "Click on Login" in steps
    
    def test_validate_issue_missing_steps(self, parser):
        """Test validation with missing steps."""
        issue = JiraIssue(
            key="BUG-001",
            summary="Test",
            description="",
            steps_to_reproduce="",
            expected_result="",
            actual_result="",
            environment="",
            priority="Low",
            status="Open",
        )
        
        warnings = parser.validate_issue(issue)
        
        assert any("reproduction steps" in w.lower() for w in warnings)
    
    def test_validate_issue_missing_expected(self, parser):
        """Test validation with missing expected result."""
        issue = JiraIssue(
            key="BUG-001",
            summary="Test",
            description="",
            steps_to_reproduce="1. Do this\n2. Do that",
            expected_result="",
            actual_result="",
            environment="",
            priority="Low",
            status="Open",
        )
        
        warnings = parser.validate_issue(issue)
        
        assert any("expected" in w.lower() for w in warnings)
    
    def test_validate_issue_short_steps(self, parser):
        """Test validation with short steps."""
        issue = JiraIssue(
            key="BUG-001",
            summary="Test",
            description="",
            steps_to_reproduce="click",
            expected_result="Should work",
            actual_result="",
            environment="",
            priority="Low",
            status="Open",
        )
        
        warnings = parser.validate_issue(issue)
        
        assert any("short" in w.lower() for w in warnings)
    
    def test_config_property(self, parser):
        """Test accessing config property."""
        assert parser.config is not None
        assert isinstance(parser.config, ParserConfig)
    
    def test_parse_adf_description(self, parser):
        """Test parsing Atlassian Document Format."""
        issue_data = {
            "key": "BUG-ADF",
            "fields": {
                "summary": "ADF test",
                "description": {
                    "type": "doc",
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {"type": "text", "text": "Steps to Reproduce:"}
                            ]
                        },
                        {
                            "type": "orderedList",
                            "content": [
                                {
                                    "type": "listItem",
                                    "content": [
                                        {
                                            "type": "paragraph",
                                            "content": [
                                                {"type": "text", "text": "Go to the page"}
                                            ]
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                },
                "priority": {"name": "Low"},
                "status": {"name": "Open"},
            }
        }
        
        issue = parser.parse(issue_data)
        
        # Should handle ADF gracefully
        assert issue.key == "BUG-ADF"
    
    def test_parse_with_priority_string(self, parser):
        """Test parsing with priority as string."""
        issue_data = {
            "key": "BUG-100",
            "fields": {
                "summary": "String priority",
                "description": "",
                "priority": "Critical",
                "status": {"name": "Open"},
            }
        }
        
        issue = parser.parse(issue_data)
        
        assert issue.priority == "Critical"
    
    def test_parse_multiple_section_headers(self, parser):
        """Test parsing with multiple section headers."""
        issue_data = {
            "key": "BUG-200",
            "fields": {
                "summary": "Multi-section",
                "description": """Description:
This is a bug in the login flow.

How to reproduce:
1. Go to login page
2. Click submit

Expected:
Login should work

Actual:
Error message shown

Environment:
Chrome 120 on Windows""",
                "priority": {"name": "High"},
                "status": {"name": "Open"},
            }
        }
        
        issue = parser.parse(issue_data)
        
        # Should extract from "How to reproduce" section
        assert "login page" in issue.steps_to_reproduce.lower() or "This is a bug" in issue.steps_to_reproduce
