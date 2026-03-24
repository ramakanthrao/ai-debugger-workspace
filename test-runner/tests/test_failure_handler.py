"""Tests for failure handler."""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

from src.failure_handler import (
    FailureHandler,
    FailureContext,
    ConsoleMessage,
    NetworkFailure,
)


class TestConsoleMessage:
    """Tests for ConsoleMessage dataclass."""
    
    def test_to_dict(self):
        """Test conversion to dict."""
        msg = ConsoleMessage(
            level="error",
            text="Test error",
            timestamp="2025-01-01T00:00:00Z",
            source="console-api",
            line_number=42,
        )
        
        result = msg.to_dict()
        
        assert result["level"] == "error"
        assert result["text"] == "Test error"
        assert result["line_number"] == 42


class TestNetworkFailure:
    """Tests for NetworkFailure dataclass."""
    
    def test_to_dict(self):
        """Test conversion to dict."""
        failure = NetworkFailure(
            request_id="123",
            url="https://example.com/api",
            error_text="net::ERR_CONNECTION_REFUSED",
            method="GET",
        )
        
        result = failure.to_dict()
        
        assert result["request_id"] == "123"
        assert result["url"] == "https://example.com/api"
        assert result["error_text"] == "net::ERR_CONNECTION_REFUSED"


class TestFailureContext:
    """Tests for FailureContext dataclass."""
    
    def test_to_dict(self):
        """Test conversion to dict."""
        context = FailureContext(
            error_message="Element not found",
            error_type="TimeoutError",
            stack_trace="...",
            console_logs=[
                ConsoleMessage(level="log", text="Loading", timestamp="..."),
            ],
            selector="#submit-btn",
        )
        
        result = context.to_dict()
        
        assert result["error_message"] == "Element not found"
        assert result["error_type"] == "TimeoutError"
        assert result["selector"] == "#submit-btn"
        assert len(result["console_logs"]) == 1
    
    def test_get_summary(self):
        """Test getting summary."""
        context = FailureContext(
            error_message="Timeout waiting for selector",
            error_type="TimeoutError",
            selector="#btn",
            page_url="https://example.com",
        )
        
        summary = context.get_summary()
        
        assert "TimeoutError" in summary
        assert "#btn" in summary
        assert "example.com" in summary
    
    def test_dom_snapshot_truncated(self):
        """Test DOM snapshot is truncated in dict."""
        long_dom = "<div>" + "x" * 5000 + "</div>"
        context = FailureContext(
            error_message="Error",
            error_type="Error",
            dom_snapshot=long_dom,
        )
        
        result = context.to_dict()
        
        assert len(result["dom_snapshot"]) == 2000


class TestFailureHandler:
    """Tests for FailureHandler class."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def mock_cdp(self):
        """Create mock CDP setup."""
        cdp = MagicMock()
        cdp.session = MagicMock()
        cdp.on = MagicMock()
        cdp.get_dom_snapshot = AsyncMock(return_value="<body>test</body>")
        cdp.get_page_info = AsyncMock(return_value={
            "url": "https://example.com",
            "title": "Test Page",
        })
        return cdp
    
    @pytest.fixture
    def mock_page(self):
        """Create mock page."""
        page = MagicMock()
        page.screenshot = AsyncMock()
        return page
    
    @pytest.fixture
    def handler(self, mock_cdp, mock_page, temp_dir):
        """Create failure handler."""
        return FailureHandler(mock_cdp, mock_page, str(temp_dir))
    
    @pytest.mark.asyncio
    async def test_capture_failure(self, handler):
        """Test capturing failure context."""
        error = ValueError("Test error")
        
        context = await handler.capture_failure(error)
        
        assert context.error_message == "Test error"
        assert context.error_type == "ValueError"
        assert context.stack_trace is not None
    
    @pytest.mark.asyncio
    async def test_capture_failure_with_selector(self, handler):
        """Test capturing failure with explicit selector."""
        error = ValueError("Click failed")
        
        context = await handler.capture_failure(error, selector="#btn")
        
        assert context.selector == "#btn"
    
    @pytest.mark.asyncio
    async def test_capture_dom(self, handler, mock_cdp):
        """Test DOM capture."""
        error = ValueError("Error")
        
        context = await handler.capture_failure(error, capture_dom=True)
        
        assert context.dom_snapshot == "<body>test</body>"
        mock_cdp.get_dom_snapshot.assert_called()
    
    @pytest.mark.asyncio
    async def test_capture_screenshot(self, handler, mock_page, temp_dir):
        """Test screenshot capture."""
        error = ValueError("Error")
        
        context = await handler.capture_failure(error, take_screenshot=True)
        
        mock_page.screenshot.assert_called_once()
    
    def test_extract_selector_from_locator_error(self, handler):
        """Test extracting selector from locator error."""
        error = Exception('locator("#submit-btn").click failed')
        
        selector = handler._extract_selector_from_error(error)
        
        assert selector == "#submit-btn"
    
    def test_extract_selector_from_click_error(self, handler):
        """Test extracting selector from click error."""
        error = Exception('click(".btn-primary") timed out')
        
        selector = handler._extract_selector_from_error(error)
        
        assert selector == ".btn-primary"
    
    def test_clear_logs(self, handler):
        """Test clearing logs."""
        handler._console_logs.append(
            ConsoleMessage(level="log", text="test", timestamp="...")
        )
        handler._network_failures.append(
            NetworkFailure(request_id="1")
        )
        
        handler.clear_logs()
        
        assert len(handler._console_logs) == 0
        assert len(handler._network_failures) == 0
    
    def test_get_console_logs(self, handler):
        """Test getting console logs."""
        handler._console_logs = [
            ConsoleMessage(level="log", text="info", timestamp="..."),
            ConsoleMessage(level="error", text="error", timestamp="..."),
        ]
        
        all_logs = handler.get_console_logs()
        error_logs = handler.get_console_logs("error")
        
        assert len(all_logs) == 2
        assert len(error_logs) == 1
        assert error_logs[0].level == "error"
    
    def test_get_error_logs(self, handler):
        """Test getting error logs."""
        handler._console_logs = [
            ConsoleMessage(level="log", text="info", timestamp="..."),
            ConsoleMessage(level="error", text="error1", timestamp="..."),
            ConsoleMessage(level="error", text="error2", timestamp="..."),
        ]
        
        errors = handler.get_error_logs()
        
        assert len(errors) == 2


class TestFailureHandlerWithoutDeps:
    """Tests for FailureHandler without dependencies."""
    
    @pytest.mark.asyncio
    async def test_capture_failure_no_cdp(self):
        """Test capturing failure without CDP."""
        handler = FailureHandler(None, None, "./temp")
        error = ValueError("Test")
        
        context = await handler.capture_failure(error)
        
        assert context.error_message == "Test"
        assert context.dom_snapshot is None
    
    @pytest.mark.asyncio
    async def test_capture_failure_no_page(self):
        """Test capturing failure without page."""
        handler = FailureHandler(None, None, "./temp")
        error = ValueError("Test")
        
        context = await handler.capture_failure(error)
        
        assert context.screenshot_path is None
