"""Tests for runtime injector."""

import pytest
from unittest.mock import AsyncMock, MagicMock

from src.runtime_injector import RuntimeInjector


class MockCDPSession:
    """Mock CDP session for testing."""
    
    def __init__(self):
        self.send = AsyncMock()


class MockPage:
    """Mock Playwright page for testing."""
    
    def __init__(self):
        self.wait_for_selector = AsyncMock()
        self.evaluate = AsyncMock()


class TestRuntimeInjector:
    """Tests for RuntimeInjector class."""
    
    @pytest.fixture
    def mock_cdp(self):
        """Create mock CDP session."""
        return MockCDPSession()
    
    @pytest.fixture
    def mock_page(self):
        """Create mock page."""
        return MockPage()
    
    @pytest.fixture
    def injector_cdp(self, mock_cdp):
        """Create injector with CDP."""
        return RuntimeInjector(cdp_session=mock_cdp)
    
    @pytest.fixture
    def injector_page(self, mock_page):
        """Create injector with page."""
        return RuntimeInjector(page=mock_page)
    
    @pytest.fixture
    def injector_both(self, mock_cdp, mock_page):
        """Create injector with both."""
        return RuntimeInjector(cdp_session=mock_cdp, page=mock_page)
    
    @pytest.mark.asyncio
    async def test_inject_script_cdp(self, injector_cdp, mock_cdp):
        """Test script injection via CDP."""
        mock_cdp.send.return_value = {
            "result": {"value": "test result"}
        }
        
        result = await injector_cdp.inject_script("return 42")
        
        assert result["success"] is True
        assert result["result"] == "test result"
        mock_cdp.send.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_inject_script_page(self, injector_page, mock_page):
        """Test script injection via page."""
        mock_page.evaluate.return_value = "test result"
        
        result = await injector_page.inject_script("return 42")
        
        assert result["success"] is True
        assert result["result"] == "test result"
        mock_page.evaluate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_inject_script_no_session(self):
        """Test script injection with no session."""
        injector = RuntimeInjector()
        
        result = await injector.inject_script("return 42")
        
        assert result["success"] is False
        assert "No CDP session or page available" in result["error"]
    
    @pytest.mark.asyncio
    async def test_inject_script_error(self, injector_cdp, mock_cdp):
        """Test script injection error handling."""
        mock_cdp.send.side_effect = Exception("CDP error")
        
        result = await injector_cdp.inject_script("return 42")
        
        assert result["success"] is False
        assert "CDP error" in result["error"]
    
    @pytest.mark.asyncio
    async def test_inject_selector_override(self, injector_cdp, mock_cdp):
        """Test selector override injection."""
        mock_cdp.send.return_value = {"result": {"value": True}}
        
        success = await injector_cdp.inject_selector_override(
            "#old-btn",
            "#new-btn",
        )
        
        assert success is True
        assert injector_cdp.get_active_overrides() == {"#old-btn": "#new-btn"}
    
    @pytest.mark.asyncio
    async def test_inject_selector_override_escape(self, injector_cdp, mock_cdp):
        """Test that selectors are properly escaped."""
        mock_cdp.send.return_value = {"result": {"value": True}}
        
        # Selector with quotes
        await injector_cdp.inject_selector_override(
            "[data-test='value']",
            "[data-test='new']",
        )
        
        # Should not raise - proper escaping handled
        mock_cdp.send.assert_called()
    
    @pytest.mark.asyncio
    async def test_modify_variable(self, injector_cdp, mock_cdp):
        """Test variable modification."""
        mock_cdp.send.return_value = {"result": {"value": None}}
        
        success = await injector_cdp.modify_variable(
            "testVar",
            {"key": "value"},
            scope="window",
        )
        
        assert success is True
    
    @pytest.mark.asyncio
    async def test_wait_for_selector_page(self, injector_page, mock_page):
        """Test waiting for selector via page."""
        mock_page.wait_for_selector.return_value = MagicMock()
        
        found = await injector_page.wait_for_selector("#test", timeout_ms=5000)
        
        assert found is True
        mock_page.wait_for_selector.assert_called_with("#test", timeout=5000)
    
    @pytest.mark.asyncio
    async def test_wait_for_selector_not_found(self, injector_page, mock_page):
        """Test waiting for selector that doesn't exist."""
        mock_page.wait_for_selector.side_effect = Exception("Timeout")
        
        found = await injector_page.wait_for_selector("#missing", timeout_ms=100)
        
        assert found is False
    
    @pytest.mark.asyncio
    async def test_wait_for_selector_cdp_fallback(self, injector_cdp, mock_cdp):
        """Test waiting for selector via CDP fallback."""
        mock_cdp.send.return_value = {"result": {"value": True}}
        
        found = await injector_cdp.wait_for_selector("#test", timeout_ms=1000)
        
        assert found is True
    
    @pytest.mark.asyncio
    async def test_get_element_info(self, injector_cdp, mock_cdp):
        """Test getting element info."""
        mock_cdp.send.return_value = {
            "result": {
                "value": {
                    "tagName": "button",
                    "id": "test-btn",
                    "className": "btn primary",
                    "visible": True,
                }
            }
        }
        
        info = await injector_cdp.get_element_info("#test-btn")
        
        assert info is not None
        assert info["tagName"] == "button"
        assert info["id"] == "test-btn"
    
    @pytest.mark.asyncio
    async def test_get_element_info_not_found(self, injector_cdp, mock_cdp):
        """Test getting info for non-existent element."""
        mock_cdp.send.return_value = {"result": {"value": None}}
        
        info = await injector_cdp.get_element_info("#missing")
        
        assert info is None
    
    @pytest.mark.asyncio
    async def test_clear_overrides(self, injector_cdp, mock_cdp):
        """Test clearing selector overrides."""
        mock_cdp.send.return_value = {"result": {"value": True}}
        
        # Add some overrides
        await injector_cdp.inject_selector_override("#old1", "#new1")
        await injector_cdp.inject_selector_override("#old2", "#new2")
        
        assert len(injector_cdp.get_active_overrides()) == 2
        
        # Clear
        success = await injector_cdp.clear_overrides()
        
        assert success is True
        assert len(injector_cdp.get_active_overrides()) == 0
    
    def test_escape_js_string(self, injector_cdp):
        """Test JavaScript string escaping."""
        assert injector_cdp._escape_js_string("test") == "test"
        assert injector_cdp._escape_js_string("test's") == "test\\'s"
        assert injector_cdp._escape_js_string("line1\nline2") == "line1\\nline2"
        assert injector_cdp._escape_js_string("back\\slash") == "back\\\\slash"
