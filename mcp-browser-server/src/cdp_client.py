"""
Chrome DevTools Protocol Client.

Provides low-level CDP access for debugging operations.
"""

from typing import Any, Callable, Dict, List, Optional, Awaitable
from dataclasses import dataclass, field
from datetime import datetime
import structlog

logger = structlog.get_logger()

EventHandler = Callable[[Dict[str, Any]], Awaitable[None]]


@dataclass
class ConsoleEntry:
    """Console log entry."""
    type: str
    text: str
    timestamp: datetime
    args: List[Any] = field(default_factory=list)


@dataclass
class ExceptionEntry:
    """Exception entry."""
    message: str
    url: str
    line: int
    column: int
    stack: List[Dict[str, Any]] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class NetworkEntry:
    """Network request entry."""
    request_id: str
    url: str
    method: str
    status: Optional[int] = None
    response_time: Optional[float] = None


class CDPClient:
    """
    CDP Client wrapper for Playwright CDPSession.
    
    Provides:
    - Domain enablement
    - Event subscription
    - Console/exception/network capture
    - Debugger control
    """
    
    def __init__(self, cdp_session, config: Optional[Dict[str, Any]] = None):
        """
        Initialize CDP client.
        
        Args:
            cdp_session: Playwright CDPSession object
            config: Optional configuration
        """
        self._cdp = cdp_session
        self._config = config or {}
        
        # Capture buffers
        self.console_logs: List[ConsoleEntry] = []
        self.exceptions: List[ExceptionEntry] = []
        self.network_requests: Dict[str, NetworkEntry] = {}
        self.call_stacks: List[Dict[str, Any]] = []
        
        # Event handlers
        self._event_handlers: Dict[str, List[EventHandler]] = {}
        
        # State
        self._initialized = False
        self._breakpoints: Dict[str, str] = {}  # id -> location
    
    async def initialize(
        self,
        enable_console: bool = True,
        enable_network: bool = True,
        enable_debugger: bool = True,
    ):
        """
        Initialize CDP domains.
        
        Args:
            enable_console: Enable Runtime domain for console
            enable_network: Enable Network domain
            enable_debugger: Enable Debugger domain
        """
        if enable_console:
            await self._cdp.send("Runtime.enable")
            self._cdp.on("Runtime.consoleAPICalled", self._on_console)
            self._cdp.on("Runtime.exceptionThrown", self._on_exception)
        
        if enable_network:
            await self._cdp.send("Network.enable")
            self._cdp.on("Network.requestWillBeSent", self._on_request)
            self._cdp.on("Network.responseReceived", self._on_response)
        
        if enable_debugger:
            await self._cdp.send("Debugger.enable")
            self._cdp.on("Debugger.paused", self._on_paused)
            self._cdp.on("Debugger.resumed", self._on_resumed)
        
        # Enable Log domain for additional logging
        await self._cdp.send("Log.enable")
        
        self._initialized = True
        logger.info("CDP domains initialized")
    
    # ========================================
    # Event Handlers
    # ========================================
    
    async def _on_console(self, event: Dict[str, Any]):
        """Handle console API calls."""
        entry = ConsoleEntry(
            type=event.get("type", "log"),
            text=" ".join(
                str(arg.get("value", arg.get("description", "")))
                for arg in event.get("args", [])
            ),
            timestamp=datetime.now(),
            args=event.get("args", []),
        )
        self.console_logs.append(entry)
        
        await self._emit("console", event)
    
    async def _on_exception(self, event: Dict[str, Any]):
        """Handle exceptions."""
        details = event.get("exceptionDetails", {})
        
        entry = ExceptionEntry(
            message=details.get("text", "Unknown error"),
            url=details.get("url", ""),
            line=details.get("lineNumber", 0),
            column=details.get("columnNumber", 0),
            stack=self._parse_stack_trace(details),
        )
        self.exceptions.append(entry)
        
        await self._emit("exception", event)
    
    async def _on_request(self, event: Dict[str, Any]):
        """Handle network request."""
        request = event.get("request", {})
        request_id = event.get("requestId")
        
        self.network_requests[request_id] = NetworkEntry(
            request_id=request_id,
            url=request.get("url", ""),
            method=request.get("method", "GET"),
        )
    
    async def _on_response(self, event: Dict[str, Any]):
        """Handle network response."""
        request_id = event.get("requestId")
        response = event.get("response", {})
        
        if request_id in self.network_requests:
            entry = self.network_requests[request_id]
            entry.status = response.get("status")
    
    async def _on_paused(self, event: Dict[str, Any]):
        """Handle debugger pause."""
        call_frames = event.get("callFrames", [])
        
        stack = {
            "reason": event.get("reason"),
            "frames": [
                {
                    "function": f.get("functionName", "<anonymous>"),
                    "url": f.get("url", ""),
                    "line": f.get("location", {}).get("lineNumber"),
                    "column": f.get("location", {}).get("columnNumber"),
                }
                for f in call_frames[:20]  # Limit frames
            ],
            "timestamp": datetime.now().isoformat(),
        }
        self.call_stacks.append(stack)
        
        await self._emit("paused", event)
    
    async def _on_resumed(self, event: Dict[str, Any]):
        """Handle debugger resume."""
        await self._emit("resumed", event)
    
    # ========================================
    # Public Methods
    # ========================================
    
    async def send(self, method: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """Send CDP command."""
        return await self._cdp.send(method, params or {})
    
    async def get_document(self) -> Dict[str, Any]:
        """Get DOM document."""
        return await self.send("DOM.getDocument")
    
    async def query_selector(self, selector: str, node_id: Optional[int] = None) -> Optional[int]:
        """Query DOM for element."""
        if node_id is None:
            doc = await self.get_document()
            node_id = doc.get("root", {}).get("nodeId")
        
        result = await self.send("DOM.querySelector", {
            "nodeId": node_id,
            "selector": selector,
        })
        return result.get("nodeId")
    
    async def capture_screenshot(self, format: str = "png") -> str:
        """Capture page screenshot."""
        result = await self.send("Page.captureScreenshot", {"format": format})
        return result.get("data", "")
    
    async def evaluate(self, expression: str) -> Any:
        """Evaluate JavaScript expression."""
        result = await self.send("Runtime.evaluate", {
            "expression": expression,
            "returnByValue": True,
        })
        return result.get("result", {}).get("value")
    
    # ========================================
    # Debugger Methods
    # ========================================
    
    async def set_breakpoint(self, url_pattern: str, line: int, column: int = 0) -> str:
        """
        Set breakpoint by URL pattern.
        
        Args:
            url_pattern: URL regex pattern
            line: Line number (0-indexed)
            column: Column number
        
        Returns:
            Breakpoint ID
        """
        result = await self.send("Debugger.setBreakpointByUrl", {
            "urlRegex": url_pattern,
            "lineNumber": line,
            "columnNumber": column,
        })
        
        bp_id = result.get("breakpointId")
        if bp_id:
            self._breakpoints[bp_id] = f"{url_pattern}:{line}"
        
        return bp_id
    
    async def remove_breakpoint(self, breakpoint_id: str):
        """Remove a breakpoint."""
        await self.send("Debugger.removeBreakpoint", {"breakpointId": breakpoint_id})
        self._breakpoints.pop(breakpoint_id, None)
    
    async def resume(self):
        """Resume execution."""
        await self.send("Debugger.resume")
    
    async def pause(self):
        """Pause execution."""
        await self.send("Debugger.pause")
    
    async def step_over(self):
        """Step over next statement."""
        await self.send("Debugger.stepOver")
    
    async def step_into(self):
        """Step into function."""
        await self.send("Debugger.stepInto")
    
    async def step_out(self):
        """Step out of function."""
        await self.send("Debugger.stepOut")
    
    # ========================================
    # Event Subscription
    # ========================================
    
    def on(self, event: str, handler: EventHandler):
        """Subscribe to CDP event."""
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        self._event_handlers[event].append(handler)
    
    async def _emit(self, event: str, data: Dict[str, Any]):
        """Emit event to handlers."""
        for handler in self._event_handlers.get(event, []):
            try:
                await handler(data)
            except Exception as e:
                logger.error("Event handler error", event=event, error=str(e))
    
    # ========================================
    # Utility
    # ========================================
    
    def _parse_stack_trace(self, details: Dict) -> List[Dict]:
        """Parse stack trace from exception details."""
        stack = details.get("stackTrace", {})
        return [
            {
                "function": f.get("functionName", ""),
                "url": f.get("url", ""),
                "line": f.get("lineNumber"),
            }
            for f in stack.get("callFrames", [])[:20]
        ]
    
    def get_console_logs(self, limit: int = 100) -> List[ConsoleEntry]:
        """Get recent console logs."""
        return self.console_logs[-limit:]
    
    def get_exceptions(self) -> List[ExceptionEntry]:
        """Get captured exceptions."""
        return self.exceptions
    
    def clear_captures(self):
        """Clear all captured data."""
        self.console_logs.clear()
        self.exceptions.clear()
        self.network_requests.clear()
        self.call_stacks.clear()
