"""
Playwright Wrapper.

High-level browser control with CDP integration.
"""

from typing import Any, Dict, Optional
import sys
from pathlib import Path

# Add parent paths for cross-project imports during development
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
if shared_config_path.exists():
    sys.path.insert(0, str(shared_config_path))

from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import structlog

from .cdp_client import CDPClient
from src.settings import get_settings
from src.providers import BrowserConfig, CDPConfig

logger = structlog.get_logger()


class PlaywrightWrapper:
    """
    Playwright browser wrapper with CDP support.
    
    All configuration via dependency injection.
    """
    
    def __init__(
        self,
        browser_config: Optional[BrowserConfig] = None,
        cdp_config: Optional[CDPConfig] = None,
    ):
        """
        Initialize wrapper.
        
        Args:
            browser_config: Browser configuration
            cdp_config: CDP configuration
        """
        settings = get_settings()
        
        self._browser_config = browser_config or BrowserConfig.from_settings(settings)
        self._cdp_config = cdp_config or CDPConfig.from_settings(settings)
        
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context: Optional[BrowserContext] = None
        self._page: Optional[Page] = None
        self._cdp: Optional[CDPClient] = None
    
    async def launch(self) -> Page:
        """
        Launch browser and return page.
        
        Returns:
            Playwright Page object
        """
        self._playwright = await async_playwright().start()
        
        # Select browser type
        browser_type = getattr(self._playwright, self._browser_config.browser_type)
        
        # Launch with config
        self._browser = await browser_type.launch(
            headless=self._browser_config.headless,
            devtools=self._browser_config.devtools,
            slow_mo=self._browser_config.slow_mo,
        )
        
        self._context = await self._browser.new_context()
        self._page = await self._context.new_page()
        
        # Set default timeout
        self._page.set_default_timeout(self._browser_config.timeout)
        
        logger.info("Browser launched", browser=self._browser_config.browser_type)
        
        return self._page
    
    async def get_cdp_client(self) -> CDPClient:
        """
        Get CDP client for current page.
        
        Returns:
            CDPClient instance
        """
        if self._cdp is None:
            if self._page is None:
                raise RuntimeError("Browser not launched")
            
            cdp_session = await self._context.new_cdp_session(self._page)
            self._cdp = CDPClient(cdp_session)
            
            await self._cdp.initialize(
                enable_console=self._cdp_config.enable_console,
                enable_network=self._cdp_config.enable_network,
                enable_debugger=self._cdp_config.enable_debugger,
            )
        
        return self._cdp
    
    @property
    def page(self) -> Optional[Page]:
        """Get current page."""
        return self._page
    
    @property
    def browser(self) -> Optional[Browser]:
        """Get browser instance."""
        return self._browser
    
    async def navigate(self, url: str, wait_until: str = "load") -> None:
        """Navigate to URL."""
        if self._page:
            await self._page.goto(url, wait_until=wait_until)
    
    async def screenshot(self, path: Optional[str] = None, full_page: bool = False) -> bytes:
        """Take screenshot."""
        if self._page:
            return await self._page.screenshot(path=path, full_page=full_page)
        return b""
    
    async def close(self):
        """Close browser and cleanup."""
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        
        self._page = None
        self._context = None
        self._browser = None
        self._cdp = None
        
        logger.info("Browser closed")
