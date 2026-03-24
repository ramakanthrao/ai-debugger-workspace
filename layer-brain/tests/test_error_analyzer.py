"""Tests for error analyzer."""

import pytest
import json
from unittest.mock import AsyncMock, MagicMock

from src.analyzers.error_analyzer import (
    ErrorAnalyzer,
    ErrorAnalysis,
    FailureType,
    SuggestedFix,
    _extract_json,
)


class TestSuggestedFix:
    """Tests for SuggestedFix dataclass."""
    
    def test_from_dict(self):
        """Test creating SuggestedFix from dictionary."""
        data = {
            "description": "Update selector",
            "fix_type": "selector_update",
            "priority": 1,
            "estimated_confidence": 0.9,
        }
        fix = SuggestedFix.from_dict(data)
        
        assert fix.description == "Update selector"
        assert fix.fix_type == "selector_update"
        assert fix.priority == 1
        assert fix.estimated_confidence == 0.9
    
    def test_from_dict_with_defaults(self):
        """Test creating SuggestedFix with missing fields."""
        data = {"description": "Some fix"}
        fix = SuggestedFix.from_dict(data)
        
        assert fix.description == "Some fix"
        assert fix.fix_type == "other"
        assert fix.priority == 3
        assert fix.estimated_confidence == 0.5


class TestErrorAnalysis:
    """Tests for ErrorAnalysis dataclass."""
    
    def test_from_llm_response_valid_json(self):
        """Test parsing valid JSON response."""
        response = json.dumps({
            "root_cause": "Element was removed from DOM",
            "failure_type": "selector_stale",
            "confidence": 0.85,
            "suggested_fixes": [
                {
                    "description": "Use more stable selector",
                    "fix_type": "selector_update",
                    "priority": 1,
                    "estimated_confidence": 0.9,
                }
            ],
            "additional_context": "Consider using data-testid",
        })
        
        analysis = ErrorAnalysis.from_llm_response(response)
        
        assert analysis.root_cause == "Element was removed from DOM"
        assert analysis.failure_type == FailureType.SELECTOR_STALE
        assert analysis.confidence == 0.85
        assert len(analysis.suggested_fixes) == 1
        assert analysis.suggested_fixes[0].description == "Use more stable selector"
        assert analysis.additional_context == "Consider using data-testid"
    
    def test_from_llm_response_json_in_markdown(self):
        """Test parsing JSON wrapped in markdown code block."""
        response = '''Here's my analysis:

```json
{
    "root_cause": "Network timeout",
    "failure_type": "network_error",
    "confidence": 0.7,
    "suggested_fixes": []
}
```

This appears to be a network issue.'''
        
        analysis = ErrorAnalysis.from_llm_response(response)
        
        assert analysis.root_cause == "Network timeout"
        assert analysis.failure_type == FailureType.NETWORK_ERROR
        assert analysis.confidence == 0.7
    
    def test_from_llm_response_invalid_json(self):
        """Test handling invalid JSON response."""
        response = "This is not valid JSON at all"
        
        analysis = ErrorAnalysis.from_llm_response(response)
        
        assert "Parse error" in analysis.root_cause
        assert analysis.failure_type == FailureType.OTHER
        assert analysis.confidence == 0.0
        assert analysis.raw_response == response
    
    def test_from_llm_response_unknown_failure_type(self):
        """Test handling unknown failure type."""
        response = json.dumps({
            "root_cause": "Unknown error",
            "failure_type": "unknown_type",
            "confidence": 0.5,
            "suggested_fixes": [],
        })
        
        analysis = ErrorAnalysis.from_llm_response(response)
        
        assert analysis.failure_type == FailureType.OTHER


class TestErrorAnalyzer:
    """Tests for ErrorAnalyzer class."""
    
    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        client = MagicMock()
        client.generate = AsyncMock()
        return client
    
    @pytest.fixture
    def analyzer(self, mock_llm_client):
        """Create ErrorAnalyzer with mock client."""
        return ErrorAnalyzer(
            llm_client=mock_llm_client,
            max_dom_length=1000,
            max_events=10,
        )
    
    @pytest.mark.asyncio
    async def test_analyze_success(self, analyzer, mock_llm_client):
        """Test successful error analysis."""
        mock_llm_client.generate.return_value = json.dumps({
            "root_cause": "Button not clickable",
            "failure_type": "element_not_found",
            "confidence": 0.9,
            "suggested_fixes": [
                {"description": "Wait for element", "fix_type": "add_wait", "priority": 1, "estimated_confidence": 0.85}
            ],
        })
        
        result = await analyzer.analyze(
            error_type="TimeoutError",
            error_message="Element not found",
            selector="#submit-btn",
            step_description="Click submit button",
        )
        
        assert result.failure_type == FailureType.ELEMENT_NOT_FOUND
        assert result.confidence == 0.9
        assert len(result.suggested_fixes) == 1
        mock_llm_client.generate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_analyze_with_dom_and_events(self, analyzer, mock_llm_client):
        """Test analysis with DOM and events context."""
        mock_llm_client.generate.return_value = json.dumps({
            "root_cause": "Element hidden",
            "failure_type": "timing_issue",
            "confidence": 0.8,
            "suggested_fixes": [],
        })
        
        dom = "<html><body><button id='btn'>Click</button></body></html>"
        events = [
            {"type": "network", "timestamp": "12:00:01", "details": {"url": "/api"}},
            {"type": "console", "timestamp": "12:00:02", "details": {"message": "loaded"}},
        ]
        
        result = await analyzer.analyze(
            error_type="ElementHidden",
            error_message="Element is not visible",
            dom_snapshot=dom,
            recent_events=events,
        )
        
        assert result.failure_type == FailureType.TIMING_ISSUE
        # Check that prompt was called with context
        call_args = mock_llm_client.generate.call_args
        prompt = call_args[0][0]
        assert "ElementHidden" in prompt
    
    @pytest.mark.asyncio
    async def test_analyze_llm_error(self, analyzer, mock_llm_client):
        """Test handling LLM error."""
        mock_llm_client.generate.side_effect = Exception("LLM unavailable")
        
        result = await analyzer.analyze(
            error_type="Error",
            error_message="Test error",
        )
        
        assert "Analysis failed" in result.root_cause
        assert result.confidence == 0.0
    
    def test_truncate_dom_short(self, analyzer):
        """Test DOM truncation with short DOM."""
        short_dom = "<html><body>Short</body></html>"
        result = analyzer._truncate_dom(short_dom)
        assert result == short_dom
    
    def test_truncate_dom_long(self, analyzer):
        """Test DOM truncation with long DOM."""
        long_dom = "<html>" + "x" * 2000 + "</html>"
        result = analyzer._truncate_dom(long_dom)
        
        assert len(result) <= 1000 + 50  # max_length + truncation message
        assert "DOM truncated" in result
    
    def test_truncate_dom_empty(self, analyzer):
        """Test DOM truncation with empty DOM."""
        result = analyzer._truncate_dom("")
        assert "No snapshot available" in result
    
    def test_format_events_empty(self, analyzer):
        """Test formatting empty events."""
        result = analyzer._format_events([])
        assert result == "No recent events"
    
    def test_format_events_with_data(self, analyzer):
        """Test formatting events with data."""
        events = [
            {"type": "click", "timestamp": "12:00:00", "details": {"element": "button"}},
            {"type": "network", "timestamp": "12:00:01", "details": {"url": "/api", "status": 200}},
        ]
        result = analyzer._format_events(events)
        
        assert "click" in result
        assert "network" in result
        assert "12:00:00" in result


class TestExtractJson:
    """Tests for JSON extraction utility."""
    
    def test_extract_direct_json(self):
        """Test extracting direct JSON string."""
        text = '{"key": "value"}'
        result = _extract_json(text)
        assert result == {"key": "value"}
    
    def test_extract_json_from_markdown(self):
        """Test extracting JSON from markdown code block."""
        text = '''Some text
```json
{"key": "value"}
```
More text'''
        result = _extract_json(text)
        assert result == {"key": "value"}
    
    def test_extract_json_from_text(self):
        """Test extracting JSON embedded in text."""
        text = 'Here is the result: {"key": "value"} and that is all.'
        result = _extract_json(text)
        assert result == {"key": "value"}
    
    def test_extract_json_invalid(self):
        """Test that invalid JSON raises error."""
        text = "No JSON here"
        with pytest.raises(ValueError):
            _extract_json(text)
