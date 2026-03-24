"""CDP Setup.

Configures Chrome DevTools Protocol for test execution.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Protocol
import structlog

logger = structlog.get_logger(__name__)


class Page(Protocol):
    """Protocol for Playwright Page."""
    
    @property
    def context(self) -> Any:
        """Get the browser context."""
        ...


class CDPSession(Protocol):
    """Protocol for CDP Session."""
    
    async def send(self, method: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Send a CDP command."""
        ...
    
    async def detach(self) -> None:
        """Detach the CDP session."""
        ...
    
    def on(self, event: str, handler: Callable) -> None:
        """Register an event handler."""
        ...


class CDPSetup:
    """Sets up CDP for test instrumentation.
    
    Enables:
    - Console capture
    - Exception monitoring
    - Network tracking
    - Debugger pausing
    
    Example:
        ```python
        cdp = await CDPSetup(page).initialize()
        await cdp.enable_all()
        
        cdp.on("Console.messageAdded", handle_console)
        
        # Get DOM snapshot
        html = await cdp.get_dom_snapshot()
        
        await cdp.close()
        ```
    """
    
    def __init__(self, page: Optional[Page] = None) -> None:
        """Initialize CDP setup.
        
        Args:
            page: Playwright page object
        """
        self._page = page
        self._cdp_session: Optional[CDPSession] = None
        self._event_handlers: Dict[str, List[Callable]] = {}
        self._is_initialized = False
        self._logger = structlog.get_logger(__name__)
    
    async def initialize(self) -> "CDPSetup":
        """Initialize CDP session.
        
        Returns:
            Self for chaining
        """
        if self._page is None:
            self._logger.warning("No page provided, CDP session not initialized")
            return self
        
        try:
            context = self._page.context
            self._cdp_session = await context.new_cdp_session(self._page)
            self._is_initialized = True
            self._logger.info("CDP session initialized")
        except Exception as e:
            self._logger.error("Failed to initialize CDP session", error=str(e))
        
        return self
    
    @property
    def session(self) -> Optional[CDPSession]:
        """Get the CDP session."""
        return self._cdp_session
    
    @property
    def is_initialized(self) -> bool:
        """Check if CDP session is initialized."""
        return self._is_initialized
    
    async def enable_all(self) -> None:
        """Enable all CDP domains for monitoring."""
        await self.enable_runtime()
        await self.enable_console()
        await self.enable_network()
        await self.enable_debugger()
    
    async def enable_runtime(self) -> bool:
        """Enable Runtime domain.
        
        Returns:
            True if enabled successfully
        """
        if not self._cdp_session:
            return False
        
        try:
            await self._cdp_session.send("Runtime.enable")
            self._logger.info("CDP Runtime domain enabled")
            return True
        except Exception as e:
            self._logger.error("Failed to enable Runtime domain", error=str(e))
            return False
    
    async def enable_console(self) -> bool:
        """Enable Console domain.
        
        Returns:
            True if enabled successfully
        """
        if not self._cdp_session:
            return False
        
        try:
            await self._cdp_session.send("Console.enable")
            self._logger.info("CDP Console domain enabled")
            return True
        except Exception as e:
            self._logger.error("Failed to enable Console domain", error=str(e))
            return False
    
    async def enable_network(self) -> bool:
        """Enable Network domain.
        
        Returns:
            True if enabled successfully
        """
        if not self._cdp_session:
            return False
        
        try:
            await self._cdp_session.send("Network.enable")
            self._logger.info("CDP Network domain enabled")
            return True
        except Exception as e:
            self._logger.error("Failed to enable Network domain", error=str(e))
            return False
    
    async def enable_debugger(self) -> bool:
        """Enable Debugger domain.
        
        Returns:
            True if enabled successfully
        """
        if not self._cdp_session:
            return False
        
        try:
            await self._cdp_session.send("Debugger.enable")
            self._logger.info("CDP Debugger domain enabled")
            return True
        except Exception as e:
            self._logger.error("Failed to enable Debugger domain", error=str(e))
            return False
    
    async def set_pause_on_exception(self, state: str = "uncaught") -> bool:
        """Configure debugger to pause on exceptions.
        
        Args:
            state: "none", "uncaught", or "all"
            
        Returns:
            True if set successfully
        """
        if not self._cdp_session:
            return False
        
        try:
            await self._cdp_session.send("Debugger.setPauseOnExceptions", {
                "state": state,
            })
            self._logger.info(f"Debugger pause on exception: {state}")
            return True
        except Exception as e:
            self._logger.error("Failed to set pause on exception", error=str(e))
            return False
    
    async def set_breakpoint(
        self,
        url: str,
        line_number: int,
        condition: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Set a breakpoint.
        
        Args:
            url: Script URL pattern
            line_number: Line number (0-based)
            condition: Optional condition expression
            
        Returns:
            Breakpoint info or None
        """
        if not self._cdp_session:
            return None
        
        params: Dict[str, Any] = {
            "lineNumber": line_number,
            "url": url,
        }
        if condition:
            params["condition"] = condition
        
        try:
            result = await self._cdp_session.send("Debugger.setBreakpointByUrl", params)
            self._logger.info(f"Breakpoint set at {url}:{line_number}")
            return result
        except Exception as e:
            self._logger.error("Failed to set breakpoint", error=str(e))
            return None
    
    def on(self, event: str, handler: Callable) -> None:
        """Register an event handler.
        
        Args:
            event: CDP event name
            handler: Handler function
        """
        if not self._cdp_session:
            return
        
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        
        self._event_handlers[event].append(handler)
        self._cdp_session.on(event, handler)
    
    def get_handlers(self, event: str) -> List[Callable]:
        """Get handlers for an event.
        
        Args:
            event: CDP event name
            
        Returns:
            List of handlers
        """
        return self._event_handlers.get(event, [])
    
    async def evaluate(
        self,
        expression: str,
        return_by_value: bool = True,
    ) -> Any:
        """Evaluate an expression in page context.
        
        Args:
            expression: JavaScript expression
            return_by_value: Whether to serialize result
            
        Returns:
            Evaluation result
        """
        if not self._cdp_session:
            return None
        
        try:
            result = await self._cdp_session.send("Runtime.evaluate", {
                "expression": expression,
                "returnByValue": return_by_value,
            })
            return result.get("result", {}).get("value")
        except Exception as e:
            self._logger.error("Failed to evaluate expression", error=str(e))
            return None
    
    async def get_dom_snapshot(self, selector: str = "body") -> Optional[str]:
        """Get DOM snapshot around a selector.
        
        Args:
            selector: CSS selector for root element
            
        Returns:
            HTML string or None
        """
        escaped_selector = selector.replace("'", "\\'")
        html = await self.evaluate(f"""
            (() => {{
                const el = document.querySelector('{escaped_selector}');
                return el ? el.outerHTML : document.body.innerHTML;
            }})()
        """)
        return html
    
    async def get_page_info(self) -> Dict[str, Any]:
        """Get current page information.
        
        Returns:
            Dict with URL, title, etc.
        """
        url = await self.evaluate("window.location.href")
        title = await self.evaluate("document.title")
        
        return {
            "url": url,
            "title": title,
        }
    
    async def resume_execution(self) -> bool:
        """Resume execution if debugger is paused.
        
        Returns:
            True if resumed successfully
        """
        if not self._cdp_session:
            return False
        
        try:
            await self._cdp_session.send("Debugger.resume")
            self._logger.info("Debugger execution resumed")
            return True
        except Exception as e:
            self._logger.error("Failed to resume execution", error=str(e))
            return False
    
    async def close(self) -> None:
        """Close CDP session."""
        if self._cdp_session:
            try:
                await self._cdp_session.detach()
                self._is_initialized = False
                self._logger.info("CDP session closed")
            except Exception as e:
                self._logger.error("Failed to close CDP session", error=str(e))
