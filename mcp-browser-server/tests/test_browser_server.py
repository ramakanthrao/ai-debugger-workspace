"""Tests for Browser MCP Server."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from datetime import datetime
import sys
from pathlib import Path

# Add parent paths
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
sys.path.insert(0, str(base_server_path))
sys.path.insert(0, str(shared_config_path))
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.cdp_client import CDPClient, ConsoleEntry, ExceptionEntry, NetworkEntry
from src.playwright_wrapper import PlaywrightWrapper
from src.server import BrowserMCPServer
from src.providers import BrowserConfig, CDPConfig


class TestCDPClient:
    """Tests for CDPClient."""
    
    def test_console_entry_creation(self):
        """Test ConsoleEntry dataclass."""
        entry = ConsoleEntry(
            type="log",
            text="test message",
            timestamp=datetime.now(),
            args=[],
        )
        assert entry.type == "log"
        assert entry.text == "test message"
    
    def test_exception_entry_creation(self):
        """Test ExceptionEntry dataclass."""
        entry = ExceptionEntry(
            message="Error occurred",
            url="http://example.com",
            line=42,
            column=10,
        )
        assert entry.message == "Error occurred"
        assert entry.line == 42
    
    def test_network_entry_creation(self):
        """Test NetworkEntry dataclass."""
        entry = NetworkEntry(
            request_id="123",
            url="http://example.com/api",
            method="GET",
        )
        assert entry.request_id == "123"
        assert entry.method == "GET"
    
    def test_cdp_client_initialization(self):
        """Test CDPClient initialization."""
        mock_session = MagicMock()
        client = CDPClient(mock_session)
        
        assert client.console_logs == []
        assert client.exceptions == []
        assert client.network_requests == {}
        assert client._initialized is False
    
    def test_cdp_client_get_console_logs(self):
        """Test getting console logs with limit."""
        mock_session = MagicMock()
        client = CDPClient(mock_session)
        
        # Add some logs
        for i in range(10):
            client.console_logs.append(ConsoleEntry(
                type="log",
                text=f"message {i}",
                timestamp=datetime.now(),
            ))
        
        logs = client.get_console_logs(limit=5)
        assert len(logs) == 5
        assert logs[0].text == "message 5"  # Last 5
    
    def test_cdp_client_clear_captures(self):
        """Test clearing captured data."""
        mock_session = MagicMock()
        client = CDPClient(mock_session)
        
        client.console_logs.append(ConsoleEntry(type="log", text="test", timestamp=datetime.now()))
        client.exceptions.append(ExceptionEntry(message="err", url="", line=0, column=0))
        client.network_requests["123"] = NetworkEntry(request_id="123", url="", method="GET")
        
        client.clear_captures()
        
        assert len(client.console_logs) == 0
        assert len(client.exceptions) == 0
        assert len(client.network_requests) == 0


class TestPlaywrightWrapper:
    """Tests for PlaywrightWrapper."""
    
    def test_wrapper_initialization(self):
        """Test wrapper initializes with config."""
        config = BrowserConfig(
            browser_type="chromium",
            headless=True,
            devtools=False,
        )
        cdp_config = CDPConfig(
            enable_console=True,
            enable_network=True,
        )
        
        wrapper = PlaywrightWrapper(
            browser_config=config,
            cdp_config=cdp_config,
        )
        
        assert wrapper._browser_config.browser_type == "chromium"
        assert wrapper._browser_config.headless is True
        assert wrapper._cdp_config.enable_console is True
    
    def test_wrapper_properties(self):
        """Test wrapper property accessors."""
        wrapper = PlaywrightWrapper()
        
        assert wrapper.page is None
        assert wrapper.browser is None


class TestBrowserMCPServer:
    """Tests for BrowserMCPServer."""
    
    def test_server_creation(self):
        """Test server creation."""
        mock_wrapper = MagicMock()
        server = BrowserMCPServer(browser_wrapper=mock_wrapper)
        
        assert server.name == "browser-mcp-server"
        assert server.version == "1.0.0"
    
    @pytest.mark.asyncio
    async def test_server_has_tools(self):
        """Test server has all browser tools after start."""
        mock_wrapper = MagicMock()
        server = BrowserMCPServer(browser_wrapper=mock_wrapper)
        await server.start()
        
        expected_tools = [
            "browser_launch",
            "browser_navigate",
            "browser_screenshot",
            "browser_close",
            "cdp_get_console",
            "cdp_get_exceptions",
            "cdp_evaluate",
            "cdp_set_breakpoint",
            "cdp_resume",
            "cdp_get_call_stacks",
        ]
        
        tool_names = server.get_tool_names()
        for tool in expected_tools:
            assert tool in tool_names, f"Missing tool: {tool}"
    
    @pytest.mark.asyncio
    async def test_server_lifecycle(self):
        """Test server start/stop."""
        mock_wrapper = MagicMock()
        mock_wrapper.close = AsyncMock()
        
        server = BrowserMCPServer(browser_wrapper=mock_wrapper)
        await server.start()
        assert server._initialized
        
        await server.stop()
        mock_wrapper.close.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_handle_get_console_no_cdp(self):
        """Test get console returns error when CDP not initialized."""
        mock_wrapper = MagicMock()
        server = BrowserMCPServer(browser_wrapper=mock_wrapper)
        await server.start()
        
        result = await server._handle_get_console({})
        assert "error" in result
        assert "CDP not initialized" in result["error"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
