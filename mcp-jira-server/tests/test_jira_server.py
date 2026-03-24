"""Tests for JIRA MCP server."""

import pytest
from src.parsers import BugReportParser


class TestBugReportParser:
    """Test BugReportParser class."""
    
    @pytest.fixture
    def parser(self):
        return BugReportParser()
    
    def test_extract_steps_to_reproduce(self, parser):
        """Test steps extraction."""
        description = """
        Steps to Reproduce:
        1. Open the application
        2. Click on login button
        3. Enter credentials
        
        Expected: Login succeeds
        Actual: Error message shown
        """
        
        steps = parser.extract_steps_to_reproduce(description)
        assert len(steps) >= 1
    
    def test_extract_expected_result(self, parser):
        """Test expected result extraction."""
        description = """
        Steps: Click button
        Expected Result: Page loads
        Actual Result: Error
        """
        
        expected = parser.extract_expected_result(description)
        assert "Page loads" in expected or "loads" in expected.lower()
    
    def test_extract_url(self, parser):
        """Test URL extraction."""
        description = "Open https://example.com/login and click submit"
        
        url = parser.extract_url(description)
        assert url == "https://example.com/login"
    
    def test_extract_url_none(self, parser):
        """Test URL extraction with no URL."""
        description = "Open the application"
        
        url = parser.extract_url(description)
        assert url is None
    
    def test_extract_credentials(self, parser):
        """Test credentials extraction."""
        description = """
        Credentials:
        username: testuser
        password: testpass123
        """
        
        creds = parser.extract_credentials(description)
        assert creds.get("username") == "testuser"
        assert creds.get("password") == "testpass123"
    
    def test_parse_full_report(self, parser):
        """Test full report parsing."""
        description = """
        Bug found at https://app.example.com/dashboard
        
        Steps to reproduce:
        1. Login to the app
        2. Navigate to dashboard
        3. Click export button
        
        Expected: Export starts
        Actual: Button does nothing
        
        Credentials:
        User: admin@test.com
        Pass: admin123
        """
        
        result = parser.parse_full_report(description)
        
        assert "url" in result
        assert result["url"] == "https://app.example.com/dashboard"
        assert "steps_to_reproduce" in result
        assert "expected_result" in result
        assert "actual_result" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
