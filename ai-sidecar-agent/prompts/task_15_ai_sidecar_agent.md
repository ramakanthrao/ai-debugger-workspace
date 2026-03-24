# Task 15: AI Sidecar Agent (CRITICAL)

> **Objective**: Create the AI Sidecar Agent - the central orchestrating intelligence.
> **Dependencies**: ALL previous tasks (Tasks 1-14, 16-19)
> **Project Folder**: `ai-sidecar-agent/`
> **Estimated Time**: 90 minutes

---

## ⚠️ CRITICAL IMPORTANCE

This is the **MOST CRITICAL** component. The AI Sidecar Agent is the:
- Central orchestrating intelligence ("brain")
- WebSocket server for real-time communication
- Integration point for all MCP servers
- Self-healing coordinator
- Cognitive loop orchestrator (Sense → Think → Act → Reflect)

**Ensure Tasks 1-14, 16-19 are complete before starting this task.**

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Tasks 1-14 completed and verified
- [ ] Task 16 (Reflex Layer) completed and verified
- [ ] Task 17 (Memory Layer) completed and verified
- [ ] Task 18 (Healing Engine) completed and verified
- [ ] Task 19 (Debugging Engine) completed and verified
- [ ] `ai-sidecar-agent/` folder exists in workspace

### Sub-Tasks
- [ ] **15.1**: Implement WebSocket server (`websocket_server.py`)
- [ ] **15.2**: Implement MCP coordinator (`mcp_coordinator.py`)
- [ ] **15.3**: Implement message handler (`message_handler.py`)
- [ ] **15.4**: Implement main sidecar agent (`sidecar_agent.py`)
  - [ ] Cognitive loop (Sense → Think → Act → Reflect)
  - [ ] Tool definitions for LLM
  - [ ] Session state management
- [ ] **15.5**: Implement LLM integration
- [ ] **15.6**: Implement fix application and verification

### Verification
- [ ] WebSocket server starts on configured port
- [ ] Can receive failure reports from Test Runner
- [ ] MCP servers are coordinated correctly
- [ ] Brain Layer generates fix suggestions
- [ ] Healing patches returned via WebSocket
- [ ] Successful fixes stored in knowledge base
- [ ] Unit tests pass

### Completion Checklist
- [ ] WebSocket server robust and tested
- [ ] MCP coordination working
- [ ] Cognitive loop implemented
- [ ] LLM integration verified
- [ ] Tests written and passing
- [ ] README.md with architecture diagram

---

## 🎯 TASK DESCRIPTION

Create the AI Sidecar Agent that:
1. Runs as a WebSocket server
2. Receives failure reports from Test Runner
3. Coordinates MCP servers for analysis
4. Uses Brain Layer for reasoning
5. Returns healing patches via WebSocket
6. Orchestrates the full debugging workflow
7. Provides debug-aware breakpoint management

---

## 📁 PROJECT STRUCTURE

```
ai-sidecar-agent/
├── src/
│   └── ai_sidecar_agent/
│       ├── __init__.py
│       ├── sidecar_agent.py
│       ├── websocket_server.py
│       ├── mcp_coordinator.py
│       └── message_handler.py
├── tests/
│   ├── __init__.py
│   ├── test_sidecar_agent.py
│   └── test_websocket.py
├── config/
│   └── agent.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/agent.yaml`

```yaml
agent:
  websocket:
    host: "0.0.0.0"
    port: 8080
    ping_interval: 30
    ping_timeout: 10
  
  mcp:
    servers:
      jira:
        url: "http://localhost:8081"
        enabled: true
      git:
        url: "http://localhost:8082"
        enabled: true
      browser:
        url: "http://localhost:8083"
        enabled: true
      filesystem:
        url: "http://localhost:8084"
        enabled: true
      llm:
        url: "http://localhost:8085"
        enabled: true
      knowledge:
        url: "http://localhost:8086"
        enabled: true
  
  healing:
    max_attempts: 3
    timeout_sec: 60
    auto_record_fixes: true
  
  debugging:
    pause_on_exception: true
    capture_stack: true
    capture_dom: true
```

### `src/mcp_coordinator.py`

```python
"""
MCP Coordinator.

Coordinates communication with MCP servers.
"""

from typing import Any, Callable, Dict, List, Optional
import asyncio
import httpx
import structlog

logger = structlog.get_logger()


class MCPClient:
    """Client for a single MCP server."""
    
    def __init__(self, name: str, url: str, timeout: int = 30):
        self.name = name
        self.url = url
        self._client = httpx.AsyncClient(base_url=url, timeout=timeout)
        self._available = False
    
    async def check_health(self) -> bool:
        """Check if server is healthy."""
        try:
            response = await self._client.get("/health")
            self._available = response.status_code == 200
        except Exception:
            self._available = False
        return self._available
    
    async def call_tool(self, tool_name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        """Call a tool on the MCP server."""
        response = await self._client.post(f"/tools/{tool_name}", json=args)
        response.raise_for_status()
        return response.json()
    
    async def list_tools(self) -> List[Dict[str, Any]]:
        """List available tools."""
        response = await self._client.get("/tools")
        response.raise_for_status()
        return response.json().get("tools", [])
    
    @property
    def is_available(self) -> bool:
        return self._available
    
    async def close(self):
        await self._client.aclose()


class MCPCoordinator:
    """
    Coordinates multiple MCP servers.
    
    Provides:
    - Unified tool calling interface
    - Health monitoring
    - Failover handling
    """
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize coordinator.
        
        Args:
            config: Server configuration
        """
        self._clients: Dict[str, MCPClient] = {}
        self._config = config
        
        # Create clients
        for name, server_config in config.get("servers", {}).items():
            if server_config.get("enabled", True):
                self._clients[name] = MCPClient(
                    name=name,
                    url=server_config["url"],
                )
    
    async def initialize(self):
        """Initialize and check all servers."""
        for name, client in self._clients.items():
            is_healthy = await client.check_health()
            logger.info(f"MCP server {name}: {'OK' if is_healthy else 'UNAVAILABLE'}")
    
    def get_client(self, name: str) -> Optional[MCPClient]:
        """Get a specific MCP client."""
        return self._clients.get(name)
    
    async def call_tool(
        self,
        server_name: str,
        tool_name: str,
        args: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Call a tool on a specific server.
        
        Args:
            server_name: Name of the MCP server
            tool_name: Name of the tool
            args: Tool arguments
        
        Returns:
            Tool result
        """
        client = self._clients.get(server_name)
        if not client:
            raise ValueError(f"Unknown MCP server: {server_name}")
        
        if not client.is_available:
            raise ConnectionError(f"MCP server {server_name} is not available")
        
        return await client.call_tool(tool_name, args)
    
    async def call_llm(self, messages: List[Dict[str, str]]) -> str:
        """Convenience method for LLM calls."""
        result = await self.call_tool("llm", "llm_complete", {"messages": messages})
        return result.get("content", "")
    
    async def get_jira_issue(self, issue_key: str) -> Dict[str, Any]:
        """Convenience method for JIRA calls."""
        return await self.call_tool("jira", "jira_get_issue", {"issue_key": issue_key})
    
    async def suggest_fix(self, **kwargs) -> Dict[str, Any]:
        """Convenience method for knowledge base calls."""
        return await self.call_tool("knowledge", "kb_suggest_fix", kwargs)
    
    async def record_fix(self, **kwargs) -> Dict[str, Any]:
        """Convenience method for recording fixes."""
        return await self.call_tool("knowledge", "kb_record_fix", kwargs)
    
    async def close(self):
        """Close all clients."""
        for client in self._clients.values():
            await client.close()
```

### `src/websocket_server.py`

```python
"""
WebSocket Server.

Handles WebSocket connections from Test Runner.
"""

from typing import Any, Callable, Dict, Set
import asyncio
import json
import websockets
from websockets.server import WebSocketServerProtocol
import structlog

logger = structlog.get_logger()


class WebSocketServer:
    """
    WebSocket server for agent communication.
    
    Message format:
    {
        "type": "failure_report" | "healing_request" | "status" | "ping",
        "payload": {...}
    }
    """
    
    def __init__(
        self,
        host: str = "0.0.0.0",
        port: int = 8080,
        on_message: Callable = None,
    ):
        """
        Initialize WebSocket server.
        
        Args:
            host: Bind host
            port: Bind port
            on_message: Message handler callback
        """
        self._host = host
        self._port = port
        self._on_message = on_message
        self._clients: Set[WebSocketServerProtocol] = set()
        self._server = None
    
    async def start(self):
        """Start the WebSocket server."""
        self._server = await websockets.serve(
            self._handle_client,
            self._host,
            self._port,
        )
        logger.info(f"WebSocket server started on ws://{self._host}:{self._port}")
    
    async def stop(self):
        """Stop the WebSocket server."""
        if self._server:
            self._server.close()
            await self._server.wait_closed()
            logger.info("WebSocket server stopped")
    
    async def _handle_client(self, websocket: WebSocketServerProtocol, path: str):
        """Handle a client connection."""
        self._clients.add(websocket)
        client_id = id(websocket)
        logger.info(f"Client connected: {client_id}")
        
        try:
            async for message in websocket:
                await self._process_message(websocket, message)
        except websockets.ConnectionClosed:
            logger.info(f"Client disconnected: {client_id}")
        finally:
            self._clients.discard(websocket)
    
    async def _process_message(
        self,
        websocket: WebSocketServerProtocol,
        message: str,
    ):
        """Process an incoming message."""
        try:
            data = json.loads(message)
            msg_type = data.get("type")
            payload = data.get("payload", {})
            
            logger.info(f"Received message: {msg_type}")
            
            # Handle ping
            if msg_type == "ping":
                await websocket.send(json.dumps({"type": "pong"}))
                return
            
            # Call message handler
            if self._on_message:
                response = await self._on_message(msg_type, payload)
                await websocket.send(json.dumps(response))
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON: {e}")
            await websocket.send(json.dumps({
                "type": "error",
                "error": "Invalid JSON",
            }))
        except Exception as e:
            logger.error(f"Message processing error: {e}")
            await websocket.send(json.dumps({
                "type": "error",
                "error": str(e),
            }))
    
    async def broadcast(self, message: Dict[str, Any]):
        """Broadcast message to all clients."""
        if not self._clients:
            return
        
        message_str = json.dumps(message)
        await asyncio.gather(
            *[client.send(message_str) for client in self._clients],
            return_exceptions=True,
        )
    
    @property
    def client_count(self) -> int:
        return len(self._clients)
```

### `src/message_handler.py`

```python
"""
Message Handler.

Handles different message types from clients.
"""

from typing import Any, Dict
import structlog

logger = structlog.get_logger()


class MessageHandler:
    """
    Handles messages from Test Runner.
    
    Message types:
    - failure_report: Test failure with context
    - healing_request: Request for fix suggestion
    - status: Status query
    - debug_pause: Debugger paused notification
    """
    
    def __init__(self, agent):
        """
        Initialize handler.
        
        Args:
            agent: AI Sidecar Agent instance
        """
        self._agent = agent
    
    async def handle(self, msg_type: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle a message.
        
        Args:
            msg_type: Message type
            payload: Message payload
        
        Returns:
            Response message
        """
        handlers = {
            "failure_report": self._handle_failure_report,
            "healing_request": self._handle_healing_request,
            "status": self._handle_status,
            "debug_pause": self._handle_debug_pause,
            "selector_failure": self._handle_selector_failure,
            "record_success": self._handle_record_success,
        }
        
        handler = handlers.get(msg_type)
        if not handler:
            return {"type": "error", "error": f"Unknown message type: {msg_type}"}
        
        try:
            result = await handler(payload)
            return {"type": f"{msg_type}_response", "payload": result}
        except Exception as e:
            logger.error(f"Handler error for {msg_type}: {e}")
            return {"type": "error", "error": str(e)}
    
    async def _handle_failure_report(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle failure report from test runner."""
        error_message = payload.get("error_message", "")
        stack_trace = payload.get("stack_trace", "")
        console_logs = payload.get("console_logs", [])
        dom_snapshot = payload.get("dom_snapshot", "")
        
        # Analyze the failure
        analysis = await self._agent.analyze_failure(
            error_message=error_message,
            stack_trace=stack_trace,
            console_logs=console_logs,
            dom_snapshot=dom_snapshot,
        )
        
        # Generate fix
        fix = await self._agent.generate_fix(analysis, payload.get("original_code", ""))
        
        return {
            "analysis": analysis.to_dict() if hasattr(analysis, 'to_dict') else analysis,
            "fix": fix,
        }
    
    async def _handle_healing_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle explicit healing request."""
        return await self._agent.heal(payload)
    
    async def _handle_status(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle status query."""
        return {
            "status": "running",
            "healing_enabled": True,
            "mcp_servers": await self._agent.get_mcp_status(),
        }
    
    async def _handle_debug_pause(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle debugger pause notification."""
        return await self._agent.handle_debug_pause(payload)
    
    async def _handle_selector_failure(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle specific selector failure."""
        failed_selector = payload.get("selector", "")
        dom_snippet = payload.get("dom_snippet", "")
        
        alternatives = await self._agent.heal_selector(
            failed_selector=failed_selector,
            dom_snippet=dom_snippet,
        )
        
        return {
            "original": failed_selector,
            "alternatives": alternatives,
        }
    
    async def _handle_record_success(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle successful fix recording."""
        await self._agent.record_successful_fix(payload)
        return {"recorded": True}
```

### `src/breakpoint_manager.py`

```python
"""
Breakpoint Manager.

Manages debugger breakpoints for multi-point analysis.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import structlog

logger = structlog.get_logger()


@dataclass
class Breakpoint:
    """A debugger breakpoint."""
    id: str
    url: str
    line_number: int
    condition: Optional[str] = None
    hit_count: int = 0
    captured_data: List[Dict[str, Any]] = field(default_factory=list)


class BreakpointManager:
    """
    Manages breakpoints for debugging.
    
    Supports:
    - Setting conditional breakpoints
    - Capturing data at breakpoints
    - Multi-point analysis
    """
    
    def __init__(self, cdp_session=None):
        """
        Initialize manager.
        
        Args:
            cdp_session: CDP session for setting breakpoints
        """
        self._cdp = cdp_session
        self._breakpoints: Dict[str, Breakpoint] = {}
    
    async def set_breakpoint(
        self,
        url: str,
        line_number: int,
        condition: Optional[str] = None,
    ) -> str:
        """
        Set a breakpoint.
        
        Args:
            url: Script URL
            line_number: Line number
            condition: Optional condition expression
        
        Returns:
            Breakpoint ID
        """
        if self._cdp:
            params = {
                "lineNumber": line_number,
                "url": url,
            }
            if condition:
                params["condition"] = condition
            
            result = await self._cdp.send("Debugger.setBreakpointByUrl", params)
            bp_id = result.get("breakpointId", f"bp_{len(self._breakpoints)}")
        else:
            bp_id = f"bp_{len(self._breakpoints)}"
        
        self._breakpoints[bp_id] = Breakpoint(
            id=bp_id,
            url=url,
            line_number=line_number,
            condition=condition,
        )
        
        logger.info(f"Set breakpoint {bp_id} at {url}:{line_number}")
        return bp_id
    
    async def remove_breakpoint(self, bp_id: str) -> bool:
        """Remove a breakpoint."""
        if bp_id not in self._breakpoints:
            return False
        
        if self._cdp:
            await self._cdp.send("Debugger.removeBreakpoint", {"breakpointId": bp_id})
        
        del self._breakpoints[bp_id]
        logger.info(f"Removed breakpoint {bp_id}")
        return True
    
    async def capture_at_breakpoint(
        self,
        bp_id: str,
        data: Dict[str, Any],
    ):
        """Capture data when breakpoint is hit."""
        if bp_id in self._breakpoints:
            bp = self._breakpoints[bp_id]
            bp.hit_count += 1
            bp.captured_data.append(data)
            logger.debug(f"Captured data at {bp_id} (hit #{bp.hit_count})")
    
    def get_breakpoint_data(self, bp_id: str) -> Optional[Breakpoint]:
        """Get breakpoint with captured data."""
        return self._breakpoints.get(bp_id)
    
    def get_all_breakpoints(self) -> List[Breakpoint]:
        """Get all breakpoints."""
        return list(self._breakpoints.values())
    
    async def set_exception_breakpoint(self, state: str = "uncaught"):
        """Set breakpoint on exceptions."""
        if self._cdp:
            await self._cdp.send("Debugger.setPauseOnExceptions", {"state": state})
            logger.info(f"Exception breakpoint set: {state}")
```

### `src/sidecar_agent.py`

```python
"""
AI Sidecar Agent.

Main agent class - the central orchestrating intelligence.
"""

from typing import Any, Callable, Dict, List, Optional
import asyncio
import structlog

from .websocket_server import WebSocketServer
from .mcp_coordinator import MCPCoordinator
from .message_handler import MessageHandler
from .breakpoint_manager import BreakpointManager

logger = structlog.get_logger()


class AISidecarAgent:
    """
    AI Sidecar Agent - Central orchestrating intelligence.
    
    This is the main entry point that:
    - Runs WebSocket server for communication
    - Coordinates MCP servers
    - Analyzes failures with LLM
    - Generates and applies fixes
    - Records learned fixes
    
    Usage:
        agent = AISidecarAgent(config)
        await agent.start()
        # Agent now accepting connections on ws://localhost:8080
        await agent.wait_forever()
    """
    
    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        brain_layer=None,
        action_layer=None,
    ):
        """
        Initialize AI Sidecar Agent.
        
        Args:
            config: Agent configuration
            brain_layer: Brain layer instance (optional)
            action_layer: Action layer instance (optional)
        """
        self._config = config or {}
        self._brain = brain_layer
        self._action = action_layer
        
        # Components
        ws_config = self._config.get("websocket", {})
        self._ws_server = WebSocketServer(
            host=ws_config.get("host", "0.0.0.0"),
            port=ws_config.get("port", 8080),
            on_message=self._handle_message,
        )
        
        mcp_config = self._config.get("mcp", {})
        self._mcp = MCPCoordinator(mcp_config)
        
        self._message_handler = MessageHandler(self)
        self._breakpoint_manager = BreakpointManager()
        
        self._running = False
    
    async def start(self):
        """Start the agent."""
        logger.info("Starting AI Sidecar Agent...")
        
        # Initialize MCP connections
        await self._mcp.initialize()
        
        # Start WebSocket server
        await self._ws_server.start()
        
        self._running = True
        logger.info("AI Sidecar Agent started")
    
    async def stop(self):
        """Stop the agent."""
        logger.info("Stopping AI Sidecar Agent...")
        
        self._running = False
        await self._ws_server.stop()
        await self._mcp.close()
        
        logger.info("AI Sidecar Agent stopped")
    
    async def wait_forever(self):
        """Wait until stopped."""
        while self._running:
            await asyncio.sleep(1)
    
    async def _handle_message(
        self,
        msg_type: str,
        payload: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Handle incoming WebSocket message."""
        return await self._message_handler.handle(msg_type, payload)
    
    async def analyze_failure(
        self,
        error_message: str,
        stack_trace: str = "",
        console_logs: List[Dict[str, Any]] = None,
        dom_snapshot: str = "",
    ) -> Dict[str, Any]:
        """
        Analyze a test failure.
        
        Args:
            error_message: Error message
            stack_trace: Stack trace
            console_logs: Console log entries
            dom_snapshot: DOM HTML snapshot
        
        Returns:
            Analysis result
        """
        # Use Brain Layer if available
        if self._brain:
            return await self._brain.analyze_failure(
                error_info=error_message,
                stack_trace=stack_trace,
                console_logs=str(console_logs or []),
                dom_context=dom_snapshot,
            )
        
        # Fallback to direct LLM call
        prompt = f"""Analyze this test failure:

Error: {error_message}

Stack Trace:
{stack_trace}

Console Logs:
{console_logs}

Provide:
1. Root cause
2. Error type (selector_not_found, assertion_failed, timeout, network_error, js_error)
3. Suggested fix
4. Confidence (high/medium/low)
"""
        
        response = await self._mcp.call_llm([
            {"role": "user", "content": prompt}
        ])
        
        return {
            "root_cause": response,
            "error_type": self._extract_error_type(error_message),
            "suggested_fix": response,
            "confidence": "medium",
        }
    
    def _extract_error_type(self, error_message: str) -> str:
        """Extract error type from message."""
        error_lower = error_message.lower()
        
        if "selector" in error_lower or "locator" in error_lower:
            return "selector_not_found"
        if "timeout" in error_lower:
            return "timeout"
        if "assert" in error_lower or "expect" in error_lower:
            return "assertion_failed"
        if "network" in error_lower or "fetch" in error_lower:
            return "network_error"
        
        return "unknown"
    
    async def generate_fix(
        self,
        analysis: Dict[str, Any],
        original_code: str = "",
    ) -> Dict[str, Any]:
        """
        Generate a fix based on analysis.
        
        Args:
            analysis: Error analysis result
            original_code: Original code
        
        Returns:
            Fix suggestion
        """
        error_type = analysis.get("error_type", "")
        
        # Selector fix
        if error_type == "selector_not_found":
            # Check knowledge base first
            try:
                known_fix = await self._mcp.suggest_fix(
                    error_signature=analysis.get("root_cause", ""),
                )
                if known_fix.get("found"):
                    return {
                        "type": "selector",
                        "fixed": known_fix.get("fix_content", {}).get("fixed_selector"),
                        "source": "knowledge_base",
                        "confidence": known_fix.get("confidence", 0.8),
                    }
            except Exception:
                pass
        
        # Use Brain Layer if available
        if self._brain:
            from brain_layer.analyzers.error_analyzer import ErrorAnalysis
            analysis_obj = ErrorAnalysis(
                root_cause=analysis.get("root_cause", ""),
                error_type=analysis.get("error_type", "unknown"),
                suggested_fix=analysis.get("suggested_fix", ""),
                confidence=analysis.get("confidence", "medium"),
                raw_response="",
            )
            fix_result = await self._brain.generate_fix(analysis_obj, original_code)
            return {
                "type": "code",
                "fixed_code": fix_result.fixed_code,
                "explanation": fix_result.explanation,
                "confidence": fix_result.confidence,
            }
        
        # Fallback to LLM
        prompt = f"""Generate fixed code based on this analysis:

Analysis: {analysis}

Original Code:
{original_code}

Provide ONLY the fixed code.
"""
        
        fixed_code = await self._mcp.call_llm([
            {"role": "user", "content": prompt}
        ])
        
        return {
            "type": "code",
            "fixed_code": fixed_code,
            "explanation": analysis.get("suggested_fix", ""),
        }
    
    async def heal_selector(
        self,
        failed_selector: str,
        dom_snippet: str = "",
    ) -> List[Dict[str, Any]]:
        """
        Generate alternative selectors.
        
        Args:
            failed_selector: Selector that failed
            dom_snippet: DOM context
        
        Returns:
            List of alternative selectors
        """
        if self._brain:
            alternatives = await self._brain.heal_selector(
                failed_selector=failed_selector,
                error_message="Selector not found",
                dom_snippet=dom_snippet,
            )
            return [a.to_dict() for a in alternatives]
        
        # Fallback to LLM
        prompt = f"""Generate alternative CSS selectors for:
Selector: {failed_selector}

DOM Context:
{dom_snippet[:2000]}

Return as JSON array:
[{{"selector": "...", "strategy": "...", "confidence": 0.9}}]
"""
        
        response = await self._mcp.call_llm([
            {"role": "user", "content": prompt}
        ])
        
        import json
        import re
        
        try:
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except Exception:
            pass
        
        return []
    
    async def heal(self, failure_context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Full healing workflow.
        
        Args:
            failure_context: Full failure context
        
        Returns:
            Healing result
        """
        # Analyze
        analysis = await self.analyze_failure(
            error_message=failure_context.get("error_message", ""),
            stack_trace=failure_context.get("stack_trace", ""),
            console_logs=failure_context.get("console_logs"),
            dom_snapshot=failure_context.get("dom_snapshot", ""),
        )
        
        # Generate fix
        fix = await self.generate_fix(
            analysis=analysis,
            original_code=failure_context.get("original_code", ""),
        )
        
        return {
            "analysis": analysis,
            "fix": fix,
        }
    
    async def handle_debug_pause(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle debugger pause event."""
        reason = payload.get("reason", "")
        call_frames = payload.get("call_frames", [])
        
        if reason == "exception":
            # Analyze the exception
            analysis = await self.analyze_failure(
                error_message=payload.get("exception_text", ""),
                stack_trace=str(call_frames),
            )
            
            return {
                "action": "analyze",
                "analysis": analysis,
            }
        
        return {"action": "continue"}
    
    async def record_successful_fix(self, fix_data: Dict[str, Any]):
        """Record a successful fix to knowledge base."""
        try:
            await self._mcp.record_fix(
                error_signature=fix_data.get("error_signature", ""),
                original_selector=fix_data.get("original_selector"),
                fixed_selector=fix_data.get("fixed_selector"),
                fix_type=fix_data.get("fix_type", "unknown"),
                fix_content=fix_data.get("fix_content", {}),
            )
            logger.info("Recorded successful fix to knowledge base")
        except Exception as e:
            logger.error(f"Failed to record fix: {e}")
    
    async def get_mcp_status(self) -> Dict[str, Any]:
        """Get status of MCP servers."""
        status = {}
        for name, client in self._mcp._clients.items():
            status[name] = {
                "available": client.is_available,
            }
        return status
```

### `src/debug_aware_agent.py`

```python
"""
Debug-Aware Sidecar Agent.

Extended agent with advanced debugging capabilities.
"""

from typing import Any, Dict, List, Optional
import structlog

from .sidecar_agent import AISidecarAgent
from .breakpoint_manager import BreakpointManager

logger = structlog.get_logger()


class DebugAwareSidecarAgent(AISidecarAgent):
    """
    Debug-Aware Sidecar Agent.
    
    Extended capabilities:
    - Multi-point breakpoint analysis
    - Variable inspection
    - Step-by-step debugging
    - State comparison
    """
    
    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        cdp_session=None,
        **kwargs,
    ):
        """
        Initialize debug-aware agent.
        
        Args:
            config: Agent configuration
            cdp_session: CDP session for debugging
        """
        super().__init__(config=config, **kwargs)
        
        self._cdp = cdp_session
        self._breakpoint_manager = BreakpointManager(cdp_session)
        self._captured_states: List[Dict[str, Any]] = []
    
    async def set_analysis_breakpoints(
        self,
        script_url: str,
        lines: List[int],
    ) -> List[str]:
        """
        Set breakpoints for multi-point analysis.
        
        Args:
            script_url: Script URL
            lines: Line numbers
        
        Returns:
            List of breakpoint IDs
        """
        bp_ids = []
        for line in lines:
            bp_id = await self._breakpoint_manager.set_breakpoint(
                url=script_url,
                line_number=line,
            )
            bp_ids.append(bp_id)
        
        logger.info(f"Set {len(bp_ids)} analysis breakpoints")
        return bp_ids
    
    async def capture_state(self) -> Dict[str, Any]:
        """
        Capture current execution state.
        
        Returns:
            State snapshot
        """
        if not self._cdp:
            return {}
        
        # Get local variables
        result = await self._cdp.send("Runtime.evaluate", {
            "expression": "JSON.stringify(this)",
            "returnByValue": True,
        })
        
        state = {
            "context": result.get("result", {}).get("value"),
            "call_stack": [],
        }
        
        self._captured_states.append(state)
        return state
    
    async def compare_states(
        self,
        state1: Dict[str, Any],
        state2: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Compare two captured states.
        
        Args:
            state1: First state
            state2: Second state
        
        Returns:
            Comparison result
        """
        differences = []
        
        # Compare contexts
        ctx1 = state1.get("context", {})
        ctx2 = state2.get("context", {})
        
        all_keys = set(list(ctx1.keys()) + list(ctx2.keys()))
        
        for key in all_keys:
            if key not in ctx1:
                differences.append({"key": key, "change": "added", "value": ctx2[key]})
            elif key not in ctx2:
                differences.append({"key": key, "change": "removed", "value": ctx1[key]})
            elif ctx1[key] != ctx2[key]:
                differences.append({
                    "key": key,
                    "change": "modified",
                    "old_value": ctx1[key],
                    "new_value": ctx2[key],
                })
        
        return {"differences": differences}
    
    async def analyze_execution_flow(self) -> Dict[str, Any]:
        """
        Analyze execution flow from captured states.
        
        Returns:
            Flow analysis
        """
        if len(self._captured_states) < 2:
            return {"error": "Need at least 2 captured states"}
        
        transitions = []
        for i in range(1, len(self._captured_states)):
            comparison = await self.compare_states(
                self._captured_states[i - 1],
                self._captured_states[i],
            )
            transitions.append({
                "from_index": i - 1,
                "to_index": i,
                "changes": comparison["differences"],
            })
        
        # Use LLM to analyze transitions
        prompt = f"""Analyze this execution flow:

Transitions:
{transitions}

Identify:
1. Any unexpected state changes
2. Potential issues
3. Recommendations
"""
        
        analysis = await self._mcp.call_llm([
            {"role": "user", "content": prompt}
        ])
        
        return {
            "transitions": transitions,
            "analysis": analysis,
        }
    
    async def step_with_analysis(self) -> Dict[str, Any]:
        """
        Step debugger and analyze state change.
        
        Returns:
            Step result with analysis
        """
        if not self._cdp:
            return {"error": "CDP session not available"}
        
        # Capture before state
        before_state = await self.capture_state()
        
        # Step
        await self._cdp.send("Debugger.stepOver")
        
        # Capture after state
        after_state = await self.capture_state()
        
        # Compare
        comparison = await self.compare_states(before_state, after_state)
        
        return {
            "stepped": True,
            "state_changes": comparison["differences"],
        }
    
    def clear_captured_states(self):
        """Clear captured states."""
        self._captured_states.clear()
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` with websockets, httpx dependencies
- [ ] `config/agent.yaml` with full configuration
- [ ] `src/mcp_coordinator.py` with MCP client management
- [ ] `src/websocket_server.py` with WebSocket handling
- [ ] `src/message_handler.py` with message routing
- [ ] `src/breakpoint_manager.py` with breakpoint management
- [ ] `src/sidecar_agent.py` - main agent implementation
- [ ] `src/debug_aware_agent.py` - extended debugging agent
- [ ] Tests passing
- [ ] Can start agent and accept connections
- [ ] Integration with all MCP servers verified
- [ ] Healing workflow functional

---

## 🔍 VERIFICATION

```bash
cd ai-sidecar-agent
pip install -e .
pytest tests/ -v

# Start the agent
python -m ai_sidecar_agent

# In another terminal, test connection
python -c "
import asyncio
import websockets
import json

async def test():
    async with websockets.connect('ws://localhost:8080') as ws:
        await ws.send(json.dumps({'type': 'status', 'payload': {}}))
        response = await ws.recv()
        print(response)

asyncio.run(test())
"
```

---

## 🎉 PROJECT COMPLETION

With this task complete, you have implemented the full AI Debugging Agent system:

1. **MCP Servers** (Tasks 2-8): JIRA, Git, Browser, Filesystem, LLM, Knowledge
2. **Layers** (Tasks 9-11): Sensory (CDP), Brain (LLM), Action (Patching)
3. **Components** (Tasks 12-14): Test Runner, Script Generator, Workflow Orchestrator
4. **AI Agent** (Task 15): AISidecarAgent + DebugAwareSidecarAgent

**To run the complete system:**

```bash
# Terminal 1: Start MCP servers
cd shared-config && python -m shared_config.server &
cd mcp-llm-server && python -m mcp_llm_server &
cd mcp-knowledge-server && python -m mcp_knowledge_server &

# Terminal 2: Start AI Agent
cd ai-sidecar-agent
python -m ai_sidecar_agent

# Terminal 3: Run test with healing
cd test-runner
python -m test_runner --script ./tests/example.spec.js --agent ws://localhost:8080
```

---

**🎊 CONGRATULATIONS! The AI Debugging Agent is complete!**
