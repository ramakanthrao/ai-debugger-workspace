"""
Browser CDP MCP Server.

Extends BaseMCPServer with browser and CDP tools.
"""

from typing import Any, Dict, Optional
import base64
import sys
from pathlib import Path
import structlog

# Add parent paths for cross-project imports during development
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
if base_server_path.exists():
    sys.path.insert(0, str(base_server_path))
if shared_config_path.exists():
    sys.path.insert(0, str(shared_config_path))

from src.base_server import BaseMCPServer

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
