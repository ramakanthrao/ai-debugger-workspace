"""Failure Handler.

Captures and processes test failures with full context.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Protocol
import traceback
import structlog

logger = structlog.get_logger(__name__)


class CDPSetupProtocol(Protocol):
    """Protocol for CDP Setup."""
    
    @property
    def session(self) -> Any:
        """Get the CDP session."""
        ...
    
    def on(self, event: str, handler: Any) -> None:
        """Register an event handler."""
        ...
    
    async def get_dom_snapshot(self, selector: str = "body") -> Optional[str]:
        """Get DOM snapshot."""
        ...


class PageProtocol(Protocol):
    """Protocol for Playwright Page."""
    
    async def screenshot(self, path: str = None, **kwargs) -> bytes:
        """Take a screenshot."""
        ...


@dataclass
class ConsoleMessage:
    """Captured console message."""
    level: str
    text: str
    timestamp: str
    source: Optional[str] = None
    line_number: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "level": self.level,
            "text": self.text,
            "timestamp": self.timestamp,
            "source": self.source,
            "line_number": self.line_number,
        }


@dataclass
class NetworkFailure:
    """Captured network failure."""
    request_id: str
    url: Optional[str] = None
    error_text: Optional[str] = None
    method: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "request_id": self.request_id,
            "url": self.url,
            "error_text": self.error_text,
            "method": self.method,
            "timestamp": self.timestamp,
        }


@dataclass
class FailureContext:
    """Context captured when a failure occurs."""
    error_message: str
    error_type: str
    stack_trace: Optional[str] = None
    console_logs: List[ConsoleMessage] = field(default_factory=list)
    network_failures: List[NetworkFailure] = field(default_factory=list)
    dom_snapshot: Optional[str] = None
    screenshot_path: Optional[str] = None
    page_url: Optional[str] = None
    page_title: Optional[str] = None
    selector: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "error_message": self.error_message,
            "error_type": self.error_type,
            "stack_trace": self.stack_trace,
            "console_logs": [log.to_dict() for log in self.console_logs],
            "network_failures": [nf.to_dict() for nf in self.network_failures],
            "dom_snapshot": self.dom_snapshot[:2000] if self.dom_snapshot else None,
            "screenshot_path": self.screenshot_path,
            "page_url": self.page_url,
            "page_title": self.page_title,
            "selector": self.selector,
            "timestamp": self.timestamp,
        }
    
    def get_summary(self) -> str:
        """Get a brief summary of the failure."""
        summary = f"{self.error_type}: {self.error_message}"
        if self.selector:
            summary += f" (selector: {self.selector})"
        if self.page_url:
            summary += f" on {self.page_url}"
        return summary


class FailureHandler:
    """Handles test failures with full context capture.
    
    Captures:
    - Error details and stack trace
    - Console logs
    - Network failures
    - DOM state
    - Screenshots
    
    Example:
        ```python
        handler = FailureHandler(cdp_setup, page)
        
        try:
            await page.click("#submit")
        except Exception as e:
            context = await handler.capture_failure(e)
            print(context.to_dict())
        ```
    """
    
    def __init__(
        self,
        cdp_setup: Optional[CDPSetupProtocol] = None,
        page: Optional[PageProtocol] = None,
        output_dir: str = "./test-results",
    ) -> None:
        """Initialize failure handler.
        
        Args:
            cdp_setup: CDPSetup instance
            page: Playwright page
            output_dir: Directory for artifacts
        """
        self._cdp = cdp_setup
        self._page = page
        self._output_dir = Path(output_dir)
        
        self._console_logs: List[ConsoleMessage] = []
        self._network_failures: List[NetworkFailure] = []
        self._network_requests: Dict[str, Dict[str, Any]] = {}
        
        self._setup_listeners()
        self._logger = structlog.get_logger(__name__)
    
    def _setup_listeners(self) -> None:
        """Set up CDP event listeners."""
        if self._cdp and self._cdp.session:
            # Console messages
            self._cdp.on("Console.messageAdded", self._on_console)
            
            # Network tracking
            self._cdp.on("Network.requestWillBeSent", self._on_request_sent)
            self._cdp.on("Network.loadingFailed", self._on_network_failed)
    
    def _on_console(self, event: Dict[str, Any]) -> None:
        """Handle console message event."""
        message = event.get("message", {})
        self._console_logs.append(ConsoleMessage(
            level=message.get("level", "log"),
            text=message.get("text", ""),
            timestamp=datetime.now(timezone.utc).isoformat(),
            source=message.get("source"),
            line_number=message.get("line"),
        ))
    
    def _on_request_sent(self, event: Dict[str, Any]) -> None:
        """Handle network request sent event."""
        request_id = event.get("requestId")
        request = event.get("request", {})
        
        if request_id:
            self._network_requests[request_id] = {
                "url": request.get("url"),
                "method": request.get("method"),
            }
    
    def _on_network_failed(self, event: Dict[str, Any]) -> None:
        """Handle network failure event."""
        request_id = event.get("requestId", "")
        request_info = self._network_requests.get(request_id, {})
        
        self._network_failures.append(NetworkFailure(
            request_id=request_id,
            url=request_info.get("url"),
            method=request_info.get("method"),
            error_text=event.get("errorText"),
        ))
    
    async def capture_failure(
        self,
        error: Exception,
        take_screenshot: bool = True,
        capture_dom: bool = True,
        selector: Optional[str] = None,
    ) -> FailureContext:
        """Capture full failure context.
        
        Args:
            error: The exception that occurred
            take_screenshot: Whether to capture screenshot
            capture_dom: Whether to capture DOM
            selector: Optional selector involved in failure
            
        Returns:
            FailureContext with all captured data
        """
        # Extract selector from error message if not provided
        if selector is None:
            selector = self._extract_selector_from_error(error)
        
        context = FailureContext(
            error_message=str(error),
            error_type=type(error).__name__,
            stack_trace=self._extract_stack_trace(error),
            console_logs=self._console_logs.copy(),
            network_failures=self._network_failures.copy(),
            selector=selector,
        )
        
        # Get page info
        if self._cdp:
            try:
                page_info = await self._get_page_info()
                context.page_url = page_info.get("url")
                context.page_title = page_info.get("title")
            except Exception:
                pass
        
        # Capture screenshot
        if take_screenshot and self._page:
            context.screenshot_path = await self._capture_screenshot()
        
        # Capture DOM
        if capture_dom and self._cdp:
            context.dom_snapshot = await self._capture_dom(selector)
        
        self._logger.info(
            "Captured failure context",
            error_type=context.error_type,
            selector=selector,
        )
        
        return context
    
    async def _capture_screenshot(self) -> Optional[str]:
        """Capture a screenshot.
        
        Returns:
            Path to screenshot or None
        """
        if not self._page:
            return None
        
        try:
            self._output_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
            screenshot_path = self._output_dir / f"failure_{timestamp}.png"
            
            await self._page.screenshot(path=str(screenshot_path))
            self._logger.info(f"Screenshot saved: {screenshot_path}")
            
            return str(screenshot_path)
        except Exception as e:
            self._logger.error(f"Failed to capture screenshot: {e}")
            return None
    
    async def _capture_dom(self, selector: Optional[str] = None) -> Optional[str]:
        """Capture DOM snapshot.
        
        Args:
            selector: Optional selector to focus on
            
        Returns:
            HTML string or None
        """
        if not self._cdp:
            return None
        
        try:
            if selector:
                # Try to get just the area around the selector
                return await self._cdp.get_dom_snapshot(selector)
            else:
                return await self._cdp.get_dom_snapshot("body")
        except Exception as e:
            self._logger.error(f"Failed to capture DOM: {e}")
            return None
    
    async def _get_page_info(self) -> Dict[str, Any]:
        """Get current page information."""
        if not self._cdp:
            return {}
        
        try:
            from .cdp_setup import CDPSetup
            if hasattr(self._cdp, 'get_page_info'):
                return await self._cdp.get_page_info()
        except Exception:
            pass
        
        return {}
    
    def _extract_stack_trace(self, error: Exception) -> str:
        """Extract stack trace from exception.
        
        Args:
            error: The exception
            
        Returns:
            Formatted stack trace
        """
        return "".join(traceback.format_exception(type(error), error, error.__traceback__))
    
    def _extract_selector_from_error(self, error: Exception) -> Optional[str]:
        """Try to extract selector from error message.
        
        Args:
            error: The exception
            
        Returns:
            Extracted selector or None
        """
        error_str = str(error)
        
        # Common patterns for selector extraction
        import re
        
        # Pattern: locator("selector")
        match = re.search(r'locator\(["\'](.+?)["\']\)', error_str)
        if match:
            return match.group(1)
        
        # Pattern: selector "selector"
        match = re.search(r'selector ["\'](.+?)["\']', error_str)
        if match:
            return match.group(1)
        
        # Pattern: click("#selector")
        match = re.search(r'(?:click|fill|type)\(["\'](.+?)["\']', error_str)
        if match:
            return match.group(1)
        
        return None
    
    def clear_logs(self) -> None:
        """Clear captured logs."""
        self._console_logs.clear()
        self._network_failures.clear()
        self._network_requests.clear()
    
    def get_console_logs(self, level: Optional[str] = None) -> List[ConsoleMessage]:
        """Get console logs, optionally filtered by level.
        
        Args:
            level: Optional log level filter
            
        Returns:
            List of console messages
        """
        if level:
            return [log for log in self._console_logs if log.level == level]
        return self._console_logs.copy()
    
    def get_network_failures(self) -> List[NetworkFailure]:
        """Get network failures.
        
        Returns:
            List of network failures
        """
        return self._network_failures.copy()
    
    def get_error_logs(self) -> List[ConsoleMessage]:
        """Get only error-level console logs.
        
        Returns:
            List of error messages
        """
        return self.get_console_logs("error")
