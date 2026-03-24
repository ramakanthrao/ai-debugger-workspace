# Task 5: Browser CDP MCP Server Project

> **Objective**: Create a Browser MCP server with Chrome DevTools Protocol integration.
> **Dependencies**: Task 2 (mcp-base-server)
> **Project Folder**: `mcp-browser-server/`
> **Estimated Time**: 60 minutes

---

## 📋 PRE-TASK CHECKLIST

- [ ] Task 2 completed (mcp-base-server exists)
- [ ] `mcp-browser-server/` folder exists
- [ ] Playwright installed (`playwright install chromium`)

---

## 🎯 TASK DESCRIPTION

Create a Browser MCP server that:
1. Launches browser via Playwright
2. Provides CDP session for low-level control
3. Captures console logs, exceptions, network
4. Supports DOM inspection and screenshots
5. Enables debugger breakpoints
6. All fully configurable

---

## 📁 PROJECT STRUCTURE

```
mcp-browser-server/
├── prompts/
├── src/
│   ├── __init__.py
│   ├── server.py
│   ├── cdp_client.py
│   └── playwright_wrapper.py
├── tests/
├── pyproject.toml
└── README.md
```

---

## 🛠️ IMPLEMENTATION

### File 1: `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "mcp-browser-server"
version = "0.1.0"
description = "Browser CDP MCP server for AI Debugger"
requires-python = ">=3.11"
dependencies = [
    "mcp-base-server",
    "ai-debugger-shared-config",
    "playwright>=1.40.0",
]
```

### File 2: `src/cdp_client.py`

```python
"""
Chrome DevTools Protocol Client.

Provides low-level CDP access for debugging operations.
"""

from typing import Any, Callable, Dict, List, Optional, Awaitable
from dataclasses import dataclass, field
from datetime import datetime
import asyncio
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
```

### File 3: `src/playwright_wrapper.py`

```python
"""
Playwright Wrapper.

High-level browser control with CDP integration.
"""

from typing import Any, Dict, Optional
from playwright.async_api import async_playwright, Browser, BrowserContext, Page
import structlog

from .cdp_client import CDPClient
from shared_config import get_settings, BrowserConfig, CDPConfig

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
```

### File 4: `src/server.py`

```python
"""
Browser CDP MCP Server.

Extends BaseMCPServer with browser and CDP tools.
"""

from typing import Any, Dict, Optional
import base64
import structlog

from mcp_base_server import BaseMCPServer
from shared_config import get_settings

from .playwright_wrapper import PlaywrightWrapper
from .cdp_client import CDPClient

logger = structlog.get_logger()


class BrowserMCPServer(BaseMCPServer):
    """
    MCP Server for browser automation and CDP.
    
    Tools:
    - browser_launch: Launch browser
    - browser_navigate: Navigate to URL
    - browser_screenshot: Take screenshot
    - browser_close: Close browser
    - cdp_get_console: Get console logs
    - cdp_get_exceptions: Get exceptions
    - cdp_evaluate: Evaluate JavaScript
    - cdp_set_breakpoint: Set debugger breakpoint
    - cdp_resume: Resume execution
    """
    
    def __init__(
        self,
        browser_wrapper: Optional[PlaywrightWrapper] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(name="browser-mcp-server", version="1.0.0", config=config)
        
        self._wrapper = browser_wrapper or PlaywrightWrapper()
        self._cdp: Optional[CDPClient] = None
    
    def _register_tools(self):
        """Register browser tools."""
        
        # Browser lifecycle
        self.add_tool(
            name="browser_launch",
            description="Launch browser instance",
            input_schema={"type": "object", "properties": {}},
            handler=self._handle_launch,
        )
        
        self.add_tool(
            name="browser_navigate",
            description="Navigate to URL",
            input_schema={
                "type": "object",
                "properties": {
                    "url": {"type": "string"},
                    "wait_until": {"type": "string", "enum": ["load", "domcontentloaded", "networkidle"]}
                },
                "required": ["url"]
            },
            handler=self._handle_navigate,
        )
        
        self.add_tool(
            name="browser_screenshot",
            description="Take page screenshot",
            input_schema={
                "type": "object",
                "properties": {
                    "full_page": {"type": "boolean", "default": False}
                }
            },
            handler=self._handle_screenshot,
        )
        
        self.add_tool(
            name="browser_close",
            description="Close browser",
            input_schema={"type": "object", "properties": {}},
            handler=self._handle_close,
        )
        
        # CDP tools
        self.add_tool(
            name="cdp_get_console",
            description="Get console log entries",
            input_schema={
                "type": "object",
                "properties": {
                    "limit": {"type": "integer", "default": 50}
                }
            },
            handler=self._handle_get_console,
        )
        
        self.add_tool(
            name="cdp_get_exceptions",
            description="Get captured exceptions",
            input_schema={"type": "object", "properties": {}},
            handler=self._handle_get_exceptions,
        )
        
        self.add_tool(
            name="cdp_evaluate",
            description="Evaluate JavaScript expression",
            input_schema={
                "type": "object",
                "properties": {
                    "expression": {"type": "string"}
                },
                "required": ["expression"]
            },
            handler=self._handle_evaluate,
        )
        
        self.add_tool(
            name="cdp_set_breakpoint",
            description="Set debugger breakpoint",
            input_schema={
                "type": "object",
                "properties": {
                    "url_pattern": {"type": "string"},
                    "line": {"type": "integer"},
                    "column": {"type": "integer", "default": 0}
                },
                "required": ["url_pattern", "line"]
            },
            handler=self._handle_set_breakpoint,
        )
        
        self.add_tool(
            name="cdp_resume",
            description="Resume debugger execution",
            input_schema={"type": "object", "properties": {}},
            handler=self._handle_resume,
        )
        
        self.add_tool(
            name="cdp_get_call_stacks",
            description="Get captured call stacks from breakpoints",
            input_schema={"type": "object", "properties": {}},
            handler=self._handle_get_call_stacks,
        )
    
    async def _handle_launch(self, args: Dict[str, Any]) -> Dict[str, Any]:
        await self._wrapper.launch()
        self._cdp = await self._wrapper.get_cdp_client()
        return {"success": True, "message": "Browser launched"}
    
    async def _handle_navigate(self, args: Dict[str, Any]) -> Dict[str, Any]:
        await self._wrapper.navigate(
            args["url"],
            args.get("wait_until", "load"),
        )
        return {"success": True, "url": args["url"]}
    
    async def _handle_screenshot(self, args: Dict[str, Any]) -> Dict[str, Any]:
        data = await self._wrapper.screenshot(full_page=args.get("full_page", False))
        return {"success": True, "data": base64.b64encode(data).decode()}
    
    async def _handle_close(self, args: Dict[str, Any]) -> Dict[str, Any]:
        await self._wrapper.close()
        self._cdp = None
        return {"success": True}
    
    async def _handle_get_console(self, args: Dict[str, Any]) -> Dict[str, Any]:
        if not self._cdp:
            return {"error": "CDP not initialized"}
        
        logs = self._cdp.get_console_logs(args.get("limit", 50))
        return {
            "logs": [
                {"type": l.type, "text": l.text, "timestamp": l.timestamp.isoformat()}
                for l in logs
            ]
        }
    
    async def _handle_get_exceptions(self, args: Dict[str, Any]) -> Dict[str, Any]:
        if not self._cdp:
            return {"error": "CDP not initialized"}
        
        exceptions = self._cdp.get_exceptions()
        return {
            "exceptions": [
                {
                    "message": e.message,
                    "url": e.url,
                    "line": e.line,
                    "stack": e.stack,
                }
                for e in exceptions
            ]
        }
    
    async def _handle_evaluate(self, args: Dict[str, Any]) -> Dict[str, Any]:
        if not self._cdp:
            return {"error": "CDP not initialized"}
        
        result = await self._cdp.evaluate(args["expression"])
        return {"result": result}
    
    async def _handle_set_breakpoint(self, args: Dict[str, Any]) -> Dict[str, Any]:
        if not self._cdp:
            return {"error": "CDP not initialized"}
        
        bp_id = await self._cdp.set_breakpoint(
            args["url_pattern"],
            args["line"],
            args.get("column", 0),
        )
        return {"success": True, "breakpoint_id": bp_id}
    
    async def _handle_resume(self, args: Dict[str, Any]) -> Dict[str, Any]:
        if not self._cdp:
            return {"error": "CDP not initialized"}
        
        await self._cdp.resume()
        return {"success": True}
    
    async def _handle_get_call_stacks(self, args: Dict[str, Any]) -> Dict[str, Any]:
        if not self._cdp:
            return {"error": "CDP not initialized"}
        
        return {"call_stacks": self._cdp.call_stacks}
    
    async def stop(self):
        await super().stop()
        await self._wrapper.close()
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `src/cdp_client.py` created with full CDP support
- [ ] `src/playwright_wrapper.py` created
- [ ] `src/server.py` created with all tools
- [ ] Tests created and passing
- [ ] Can launch browser and capture CDP events

---

## 🔍 VERIFICATION

```bash
cd mcp-browser-server
pip install -e .
playwright install chromium

pytest tests/ -v

python -c "
import asyncio
from mcp_browser_server import BrowserMCPServer

async def test():
    server = BrowserMCPServer()
    await server.start()
    print('Tools:', server.get_tool_names())

asyncio.run(test())
"
```

---

**Next Task**: `task_6_mcp_filesystem_server.md`
