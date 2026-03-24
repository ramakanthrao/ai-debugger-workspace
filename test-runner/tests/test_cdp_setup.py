"""Tests for CDP setup."""

import pytest
from unittest.mock import AsyncMock, MagicMock

from src.cdp_setup import CDPSetup


class MockCDPSession:
    """Mock CDP session for testing."""
    
    def __init__(self):
        self.send = AsyncMock(return_value={})
        self.detach = AsyncMock()
        self.on = MagicMock()
        self._handlers = {}
    
    def on(self, event: str, handler):
        self._handlers[event] = handler


class MockContext:
    """Mock browser context."""
    
    def __init__(self):
        self._cdp_session = MockCDPSession()
        self.new_cdp_session = AsyncMock(return_value=self._cdp_session)


class MockPage:
    """Mock Playwright page."""
    
    def __init__(self):
        self._context = MockContext()
    
    @property
    def context(self):
        return self._context


class TestCDPSetup:
    """Tests for CDPSetup class."""
    
    @pytest.fixture
    def mock_page(self):
        """Create mock page."""
        return MockPage()
    
    @pytest.fixture
    async def cdp_setup(self, mock_page):
        """Create initialized CDP setup."""
        setup = CDPSetup(mock_page)
        await setup.initialize()
        return setup
    
    @pytest.mark.asyncio
    async def test_initialize(self, mock_page):
        """Test CDP session initialization."""
        setup = CDPSetup(mock_page)
        result = await setup.initialize()
        
        assert result is setup
        assert setup.is_initialized is True
        assert setup.session is not None
    
    @pytest.mark.asyncio
    async def test_initialize_no_page(self):
        """Test initialization without page."""
        setup = CDPSetup(None)
        await setup.initialize()
        
        assert setup.is_initialized is False
        assert setup.session is None
    
    @pytest.mark.asyncio
    async def test_enable_runtime(self, cdp_setup):
        """Test enabling Runtime domain."""
        result = await cdp_setup.enable_runtime()
        
        assert result is True
        cdp_setup.session.send.assert_called_with("Runtime.enable")
    
    @pytest.mark.asyncio
    async def test_enable_console(self, cdp_setup):
        """Test enabling Console domain."""
        result = await cdp_setup.enable_console()
        
        assert result is True
        cdp_setup.session.send.assert_called_with("Console.enable")
    
    @pytest.mark.asyncio
    async def test_enable_network(self, cdp_setup):
        """Test enabling Network domain."""
        result = await cdp_setup.enable_network()
        
        assert result is True
        cdp_setup.session.send.assert_called_with("Network.enable")
    
    @pytest.mark.asyncio
    async def test_enable_debugger(self, cdp_setup):
        """Test enabling Debugger domain."""
        result = await cdp_setup.enable_debugger()
        
        assert result is True
        cdp_setup.session.send.assert_called_with("Debugger.enable")
    
    @pytest.mark.asyncio
    async def test_enable_all(self, cdp_setup):
        """Test enabling all domains."""
        await cdp_setup.enable_all()
        
        # All domains should be enabled
        assert cdp_setup.session.send.call_count >= 4
    
    @pytest.mark.asyncio
    async def test_set_pause_on_exception(self, cdp_setup):
        """Test setting pause on exception."""
        result = await cdp_setup.set_pause_on_exception("uncaught")
        
        assert result is True
        cdp_setup.session.send.assert_called_with(
            "Debugger.setPauseOnExceptions",
            {"state": "uncaught"},
        )
    
    @pytest.mark.asyncio
    async def test_set_breakpoint(self, cdp_setup):
        """Test setting a breakpoint."""
        cdp_setup.session.send.return_value = {"breakpointId": "123"}
        
        result = await cdp_setup.set_breakpoint("test.js", 10)
        
        assert result is not None
        cdp_setup.session.send.assert_called_with(
            "Debugger.setBreakpointByUrl",
            {"lineNumber": 10, "url": "test.js"},
        )
    
    @pytest.mark.asyncio
    async def test_evaluate(self, cdp_setup):
        """Test evaluating expression."""
        cdp_setup.session.send.return_value = {
            "result": {"value": "test_result"}
        }
        
        result = await cdp_setup.evaluate("return 42")
        
        assert result == "test_result"
    
    @pytest.mark.asyncio
    async def test_get_dom_snapshot(self, cdp_setup):
        """Test getting DOM snapshot."""
        cdp_setup.session.send.return_value = {
            "result": {"value": "<div>test</div>"}
        }
        
        result = await cdp_setup.get_dom_snapshot("body")
        
        assert result == "<div>test</div>"
    
    @pytest.mark.asyncio
    async def test_close(self, cdp_setup):
        """Test closing CDP session."""
        await cdp_setup.close()
        
        cdp_setup.session.detach.assert_called_once()
        assert cdp_setup.is_initialized is False
    
    def test_on_event_handler(self, mock_page):
        """Test registering event handler."""
        setup = CDPSetup(mock_page)
        setup._cdp_session = MockCDPSession()
        setup._is_initialized = True
        
        handler = MagicMock()
        setup.on("Console.messageAdded", handler)
        
        assert "Console.messageAdded" in setup._event_handlers
        assert handler in setup._event_handlers["Console.messageAdded"]
    
    @pytest.mark.asyncio
    async def test_enable_runtime_no_session(self):
        """Test enabling Runtime without session."""
        setup = CDPSetup(None)
        result = await setup.enable_runtime()
        
        assert result is False
