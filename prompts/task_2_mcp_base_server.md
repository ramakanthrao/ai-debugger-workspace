# Task 2: Base MCP Server Project

> **Objective**: Create the abstract base MCP server that all other MCP servers will extend.
> **Dependencies**: Task 1 (shared-config)
> **Project Folder**: `mcp-base-server/`
> **Estimated Time**: 45 minutes

---

## 📋 PRE-TASK CHECKLIST

- [ ] Task 1 completed (shared-config exists and installs)
- [ ] `mcp-base-server/` folder exists
- [ ] Python 3.11+ available

---

## 🎯 TASK DESCRIPTION

Create an abstract base MCP server that:
1. Implements JSON-RPC 2.0 protocol
2. Provides tool registration mechanism
3. Provides resource registration mechanism
4. Handles standard MCP methods (initialize, tools/list, tools/call)
5. Is fully configurable via dependency injection
6. Can run standalone or be embedded

---

## 📁 PROJECT STRUCTURE

```
mcp-base-server/
├── prompts/
│   └── task_2_mcp_base_server.md
├── src/
│   ├── __init__.py
│   ├── base_server.py           # Abstract base class
│   ├── protocol.py              # JSON-RPC protocol handler
│   ├── types.py                 # MCP type definitions
│   └── transport.py             # Transport layer (stdio, websocket)
├── tests/
│   ├── __init__.py
│   └── test_base_server.py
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
name = "mcp-base-server"
version = "0.1.0"
description = "Base MCP server for AI Debugger"
requires-python = ">=3.11"
dependencies = [
    "ai-debugger-shared-config",
    "pydantic>=2.5.0",
    "structlog>=23.2.0",
    "aiohttp>=3.9.0",
    "websockets>=12.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
]

[tool.setuptools.packages.find]
where = ["."]
include = ["src*"]
```

### File 2: `src/__init__.py`

```python
"""
Base MCP Server Package.

Provides abstract base class for implementing MCP servers.
"""

from .base_server import BaseMCPServer, MCPTool, MCPResource
from .protocol import MCPProtocol, MCPRequest, MCPResponse
from .types import (
    MCPMethod,
    ToolDefinition,
    ResourceDefinition,
    MCPError,
    MCPErrorCode,
)
from .transport import StdioTransport, WebSocketTransport

__all__ = [
    "BaseMCPServer",
    "MCPTool",
    "MCPResource",
    "MCPProtocol",
    "MCPRequest",
    "MCPResponse",
    "MCPMethod",
    "ToolDefinition",
    "ResourceDefinition",
    "MCPError",
    "MCPErrorCode",
    "StdioTransport",
    "WebSocketTransport",
]

__version__ = "0.1.0"
```

### File 3: `src/types.py`

```python
"""
MCP Type Definitions.

Standard types for Model Context Protocol.
"""

from typing import Any, Dict, List, Optional, Callable, Awaitable
from dataclasses import dataclass, field
from enum import Enum, IntEnum
from pydantic import BaseModel


class MCPMethod(str, Enum):
    """Standard MCP methods."""
    INITIALIZE = "initialize"
    INITIALIZED = "initialized"
    TOOLS_LIST = "tools/list"
    TOOLS_CALL = "tools/call"
    RESOURCES_LIST = "resources/list"
    RESOURCES_READ = "resources/read"
    PROMPTS_LIST = "prompts/list"
    PROMPTS_GET = "prompts/get"
    SHUTDOWN = "shutdown"


class MCPErrorCode(IntEnum):
    """JSON-RPC error codes."""
    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603
    
    # MCP-specific error codes
    TOOL_NOT_FOUND = -32001
    RESOURCE_NOT_FOUND = -32002
    EXECUTION_ERROR = -32003


@dataclass
class MCPError(Exception):
    """MCP error with code and message."""
    code: MCPErrorCode
    message: str
    data: Optional[Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to JSON-RPC error object."""
        error = {
            "code": self.code,
            "message": self.message,
        }
        if self.data is not None:
            error["data"] = self.data
        return error


class ToolInputSchema(BaseModel):
    """JSON Schema for tool input."""
    type: str = "object"
    properties: Dict[str, Any] = {}
    required: List[str] = []


@dataclass
class ToolDefinition:
    """Definition of an MCP tool."""
    name: str
    description: str
    input_schema: Dict[str, Any] = field(default_factory=lambda: {"type": "object", "properties": {}})
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to MCP tool definition."""
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": self.input_schema,
        }


@dataclass
class ResourceDefinition:
    """Definition of an MCP resource."""
    uri: str
    name: str
    description: str = ""
    mime_type: str = "application/json"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to MCP resource definition."""
        return {
            "uri": self.uri,
            "name": self.name,
            "description": self.description,
            "mimeType": self.mime_type,
        }


# Type aliases for handlers
ToolHandler = Callable[[Dict[str, Any]], Awaitable[Any]]
ResourceHandler = Callable[[str], Awaitable[Any]]
```

### File 4: `src/protocol.py`

```python
"""
JSON-RPC 2.0 Protocol Handler.

Handles parsing and serialization of MCP messages.
"""

from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field
import json
import structlog

from .types import MCPError, MCPErrorCode

logger = structlog.get_logger()


@dataclass
class MCPRequest:
    """JSON-RPC request."""
    method: str
    id: Optional[Union[str, int]] = None
    params: Optional[Dict[str, Any]] = None
    jsonrpc: str = "2.0"
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MCPRequest":
        """Parse from dict."""
        return cls(
            method=data.get("method", ""),
            id=data.get("id"),
            params=data.get("params"),
            jsonrpc=data.get("jsonrpc", "2.0"),
        )
    
    @classmethod
    def from_json(cls, json_str: str) -> "MCPRequest":
        """Parse from JSON string."""
        try:
            data = json.loads(json_str)
            return cls.from_dict(data)
        except json.JSONDecodeError as e:
            raise MCPError(MCPErrorCode.PARSE_ERROR, f"Invalid JSON: {e}")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict."""
        result = {
            "jsonrpc": self.jsonrpc,
            "method": self.method,
        }
        if self.id is not None:
            result["id"] = self.id
        if self.params is not None:
            result["params"] = self.params
        return result


@dataclass
class MCPResponse:
    """JSON-RPC response."""
    id: Optional[Union[str, int]]
    result: Optional[Any] = None
    error: Optional[Dict[str, Any]] = None
    jsonrpc: str = "2.0"
    
    @classmethod
    def success(cls, id: Optional[Union[str, int]], result: Any) -> "MCPResponse":
        """Create success response."""
        return cls(id=id, result=result)
    
    @classmethod
    def error(cls, id: Optional[Union[str, int]], error: MCPError) -> "MCPResponse":
        """Create error response."""
        return cls(id=id, error=error.to_dict())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dict."""
        result = {
            "jsonrpc": self.jsonrpc,
            "id": self.id,
        }
        if self.error is not None:
            result["error"] = self.error
        else:
            result["result"] = self.result
        return result
    
    def to_json(self) -> str:
        """Convert to JSON string."""
        return json.dumps(self.to_dict())


class MCPProtocol:
    """
    MCP Protocol handler.
    
    Manages message parsing, validation, and routing.
    """
    
    def __init__(self):
        self._handlers: Dict[str, Any] = {}
    
    def register_handler(self, method: str, handler):
        """Register a method handler."""
        self._handlers[method] = handler
        logger.debug("Handler registered", method=method)
    
    async def handle_message(self, message: Union[str, Dict]) -> Optional[MCPResponse]:
        """
        Handle incoming message.
        
        Args:
            message: JSON string or dict.
        
        Returns:
            MCPResponse or None for notifications.
        """
        try:
            # Parse request
            if isinstance(message, str):
                request = MCPRequest.from_json(message)
            else:
                request = MCPRequest.from_dict(message)
            
            logger.debug("Handling request", method=request.method, id=request.id)
            
            # Find handler
            handler = self._handlers.get(request.method)
            if handler is None:
                raise MCPError(
                    MCPErrorCode.METHOD_NOT_FOUND,
                    f"Method not found: {request.method}"
                )
            
            # Execute handler
            result = await handler(request.params or {})
            
            # Return response (None for notifications without id)
            if request.id is not None:
                return MCPResponse.success(request.id, result)
            return None
            
        except MCPError as e:
            logger.error("MCP error", code=e.code, message=e.message)
            if isinstance(message, dict):
                req_id = message.get("id")
            else:
                req_id = None
            return MCPResponse.error(req_id, e)
            
        except Exception as e:
            logger.exception("Unexpected error")
            return MCPResponse.error(
                None,
                MCPError(MCPErrorCode.INTERNAL_ERROR, str(e))
            )
```

### File 5: `src/base_server.py`

```python
"""
Abstract Base MCP Server.

All MCP servers extend this class.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, Callable, Awaitable
from dataclasses import dataclass, field
import asyncio
import structlog

from .types import (
    MCPMethod,
    ToolDefinition,
    ResourceDefinition,
    MCPError,
    MCPErrorCode,
    ToolHandler,
    ResourceHandler,
)
from .protocol import MCPProtocol, MCPRequest, MCPResponse

logger = structlog.get_logger()


@dataclass
class MCPTool:
    """Registered MCP tool with handler."""
    definition: ToolDefinition
    handler: ToolHandler


@dataclass
class MCPResource:
    """Registered MCP resource with handler."""
    definition: ResourceDefinition
    handler: ResourceHandler


class BaseMCPServer(ABC):
    """
    Abstract base class for MCP servers.
    
    Subclasses must implement:
    - _register_tools(): Register available tools
    - _register_resources(): Register available resources (optional)
    
    Features:
    - Automatic tool/resource registration
    - JSON-RPC protocol handling
    - Configurable via constructor injection
    - Transport-agnostic (stdio, websocket, etc.)
    """
    
    def __init__(
        self,
        name: str,
        version: str = "1.0.0",
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize MCP server.
        
        Args:
            name: Server name.
            version: Server version.
            config: Optional configuration dict.
        """
        self.name = name
        self.version = version
        self.config = config or {}
        
        self._tools: Dict[str, MCPTool] = {}
        self._resources: Dict[str, MCPResource] = {}
        self._protocol = MCPProtocol()
        self._initialized = False
        
        # Register standard handlers
        self._register_standard_handlers()
    
    def _register_standard_handlers(self):
        """Register standard MCP method handlers."""
        self._protocol.register_handler(
            MCPMethod.INITIALIZE, self._handle_initialize
        )
        self._protocol.register_handler(
            MCPMethod.TOOLS_LIST, self._handle_tools_list
        )
        self._protocol.register_handler(
            MCPMethod.TOOLS_CALL, self._handle_tools_call
        )
        self._protocol.register_handler(
            MCPMethod.RESOURCES_LIST, self._handle_resources_list
        )
        self._protocol.register_handler(
            MCPMethod.RESOURCES_READ, self._handle_resources_read
        )
        self._protocol.register_handler(
            MCPMethod.SHUTDOWN, self._handle_shutdown
        )
    
    # ========================================
    # Abstract methods for subclasses
    # ========================================
    
    @abstractmethod
    def _register_tools(self):
        """
        Register tools for this server.
        
        Subclasses must implement this to add tools:
        
            self.add_tool(
                name="my_tool",
                description="Does something",
                input_schema={...},
                handler=self._my_tool_handler,
            )
        """
        pass
    
    def _register_resources(self):
        """
        Register resources for this server.
        
        Optional - override if server provides resources.
        """
        pass
    
    # ========================================
    # Tool/Resource registration
    # ========================================
    
    def add_tool(
        self,
        name: str,
        description: str,
        input_schema: Dict[str, Any],
        handler: ToolHandler,
    ):
        """
        Register a tool.
        
        Args:
            name: Tool name.
            description: Tool description.
            input_schema: JSON Schema for input.
            handler: Async handler function.
        """
        definition = ToolDefinition(
            name=name,
            description=description,
            input_schema=input_schema,
        )
        self._tools[name] = MCPTool(definition=definition, handler=handler)
        logger.info("Tool registered", tool=name, server=self.name)
    
    def add_resource(
        self,
        uri: str,
        name: str,
        description: str,
        handler: ResourceHandler,
        mime_type: str = "application/json",
    ):
        """
        Register a resource.
        
        Args:
            uri: Resource URI.
            name: Resource name.
            description: Resource description.
            handler: Async handler function.
            mime_type: Resource MIME type.
        """
        definition = ResourceDefinition(
            uri=uri,
            name=name,
            description=description,
            mime_type=mime_type,
        )
        self._resources[uri] = MCPResource(definition=definition, handler=handler)
        logger.info("Resource registered", uri=uri, server=self.name)
    
    # ========================================
    # Standard MCP handlers
    # ========================================
    
    async def _handle_initialize(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle initialize request."""
        if not self._initialized:
            # Register tools and resources
            self._register_tools()
            self._register_resources()
            self._initialized = True
        
        return {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {"listChanged": True} if self._tools else {},
                "resources": {"listChanged": True} if self._resources else {},
            },
            "serverInfo": {
                "name": self.name,
                "version": self.version,
            },
        }
    
    async def _handle_tools_list(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle tools/list request."""
        return {
            "tools": [tool.definition.to_dict() for tool in self._tools.values()]
        }
    
    async def _handle_tools_call(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle tools/call request."""
        tool_name = params.get("name")
        arguments = params.get("arguments", {})
        
        if tool_name not in self._tools:
            raise MCPError(
                MCPErrorCode.TOOL_NOT_FOUND,
                f"Tool not found: {tool_name}"
            )
        
        tool = self._tools[tool_name]
        
        try:
            result = await tool.handler(arguments)
            return {
                "content": [
                    {
                        "type": "text",
                        "text": str(result) if not isinstance(result, str) else result,
                    }
                ],
                "isError": False,
            }
        except Exception as e:
            logger.exception("Tool execution error", tool=tool_name)
            return {
                "content": [{"type": "text", "text": str(e)}],
                "isError": True,
            }
    
    async def _handle_resources_list(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle resources/list request."""
        return {
            "resources": [res.definition.to_dict() for res in self._resources.values()]
        }
    
    async def _handle_resources_read(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle resources/read request."""
        uri = params.get("uri")
        
        if uri not in self._resources:
            raise MCPError(
                MCPErrorCode.RESOURCE_NOT_FOUND,
                f"Resource not found: {uri}"
            )
        
        resource = self._resources[uri]
        content = await resource.handler(uri)
        
        return {
            "contents": [
                {
                    "uri": uri,
                    "mimeType": resource.definition.mime_type,
                    "text": content if isinstance(content, str) else str(content),
                }
            ]
        }
    
    async def _handle_shutdown(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle shutdown request."""
        logger.info("Server shutting down", server=self.name)
        return {"success": True}
    
    # ========================================
    # Message handling
    # ========================================
    
    async def handle_message(self, message: str) -> Optional[str]:
        """
        Handle incoming message.
        
        Args:
            message: JSON-RPC message string.
        
        Returns:
            Response JSON string or None.
        """
        response = await self._protocol.handle_message(message)
        if response:
            return response.to_json()
        return None
    
    # ========================================
    # Server lifecycle
    # ========================================
    
    async def start(self):
        """Start the server (for subclass override)."""
        logger.info("Server starting", server=self.name)
        
        # Register tools/resources
        self._register_tools()
        self._register_resources()
        self._initialized = True
    
    async def stop(self):
        """Stop the server (for subclass override)."""
        logger.info("Server stopping", server=self.name)
    
    # ========================================
    # Utility methods
    # ========================================
    
    def get_tool_names(self) -> List[str]:
        """Get list of registered tool names."""
        return list(self._tools.keys())
    
    def get_resource_uris(self) -> List[str]:
        """Get list of registered resource URIs."""
        return list(self._resources.keys())
    
    def get_config(self, key: str, default: Any = None) -> Any:
        """Get configuration value."""
        return self.config.get(key, default)
```

### File 6: `src/transport.py`

```python
"""
Transport Layer for MCP Servers.

Provides stdio and WebSocket transports.
"""

from abc import ABC, abstractmethod
from typing import Optional, Callable, Awaitable
import asyncio
import sys
import json
import structlog

logger = structlog.get_logger()

MessageHandler = Callable[[str], Awaitable[Optional[str]]]


class Transport(ABC):
    """Abstract transport base class."""
    
    @abstractmethod
    async def start(self, handler: MessageHandler):
        """Start the transport."""
        pass
    
    @abstractmethod
    async def stop(self):
        """Stop the transport."""
        pass
    
    @abstractmethod
    async def send(self, message: str):
        """Send a message."""
        pass


class StdioTransport(Transport):
    """
    Stdio transport for MCP.
    
    Reads from stdin, writes to stdout.
    """
    
    def __init__(self):
        self._running = False
        self._handler: Optional[MessageHandler] = None
    
    async def start(self, handler: MessageHandler):
        """Start reading from stdin."""
        self._handler = handler
        self._running = True
        
        logger.info("Stdio transport started")
        
        loop = asyncio.get_event_loop()
        reader = asyncio.StreamReader()
        protocol = asyncio.StreamReaderProtocol(reader)
        
        await loop.connect_read_pipe(lambda: protocol, sys.stdin)
        
        while self._running:
            try:
                line = await reader.readline()
                if not line:
                    break
                
                message = line.decode().strip()
                if message:
                    response = await self._handler(message)
                    if response:
                        await self.send(response)
                        
            except Exception as e:
                logger.exception("Stdio read error")
    
    async def stop(self):
        """Stop the transport."""
        self._running = False
        logger.info("Stdio transport stopped")
    
    async def send(self, message: str):
        """Write to stdout."""
        sys.stdout.write(message + "\n")
        sys.stdout.flush()


class WebSocketTransport(Transport):
    """
    WebSocket transport for MCP.
    
    Runs as WebSocket server or client.
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 8080,
        mode: str = "server",
    ):
        self.host = host
        self.port = port
        self.mode = mode
        
        self._running = False
        self._handler: Optional[MessageHandler] = None
        self._server = None
        self._connections = set()
    
    async def start(self, handler: MessageHandler):
        """Start WebSocket server."""
        import websockets
        
        self._handler = handler
        self._running = True
        
        if self.mode == "server":
            self._server = await websockets.serve(
                self._handle_connection,
                self.host,
                self.port,
            )
            logger.info("WebSocket server started", host=self.host, port=self.port)
            await self._server.wait_closed()
    
    async def _handle_connection(self, websocket, path):
        """Handle WebSocket connection."""
        self._connections.add(websocket)
        logger.info("Client connected", path=path)
        
        try:
            async for message in websocket:
                if self._handler:
                    response = await self._handler(message)
                    if response:
                        await websocket.send(response)
        except Exception as e:
            logger.exception("WebSocket error")
        finally:
            self._connections.discard(websocket)
            logger.info("Client disconnected")
    
    async def stop(self):
        """Stop WebSocket server."""
        self._running = False
        
        if self._server:
            self._server.close()
            await self._server.wait_closed()
        
        for ws in self._connections:
            await ws.close()
        
        logger.info("WebSocket transport stopped")
    
    async def send(self, message: str):
        """Send to all connected clients."""
        for ws in self._connections:
            try:
                await ws.send(message)
            except Exception:
                pass
```

### File 7: `tests/test_base_server.py`

```python
"""Tests for base MCP server."""

import pytest
import asyncio
import json
from src.base_server import BaseMCPServer, MCPTool
from src.protocol import MCPRequest, MCPResponse
from src.types import MCPMethod


class TestMCPServer(BaseMCPServer):
    """Concrete test server."""
    
    def _register_tools(self):
        self.add_tool(
            name="test_tool",
            description="A test tool",
            input_schema={"type": "object", "properties": {"value": {"type": "string"}}},
            handler=self._test_handler,
        )
    
    async def _test_handler(self, args):
        return f"Received: {args.get('value', 'nothing')}"


class TestBaseMCPServer:
    """Test BaseMCPServer class."""
    
    @pytest.fixture
    def server(self):
        return TestMCPServer(name="test-server", version="1.0.0")
    
    @pytest.mark.asyncio
    async def test_initialize(self, server):
        """Test initialize handler."""
        request = json.dumps({
            "jsonrpc": "2.0",
            "id": 1,
            "method": "initialize",
            "params": {},
        })
        
        response_str = await server.handle_message(request)
        response = json.loads(response_str)
        
        assert response["id"] == 1
        assert "result" in response
        assert response["result"]["serverInfo"]["name"] == "test-server"
    
    @pytest.mark.asyncio
    async def test_tools_list(self, server):
        """Test tools/list handler."""
        # First initialize
        await server.start()
        
        request = json.dumps({
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/list",
            "params": {},
        })
        
        response_str = await server.handle_message(request)
        response = json.loads(response_str)
        
        assert len(response["result"]["tools"]) == 1
        assert response["result"]["tools"][0]["name"] == "test_tool"
    
    @pytest.mark.asyncio
    async def test_tools_call(self, server):
        """Test tools/call handler."""
        await server.start()
        
        request = json.dumps({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {
                "name": "test_tool",
                "arguments": {"value": "hello"},
            },
        })
        
        response_str = await server.handle_message(request)
        response = json.loads(response_str)
        
        assert response["result"]["isError"] is False
        assert "Received: hello" in response["result"]["content"][0]["text"]
    
    @pytest.mark.asyncio
    async def test_method_not_found(self, server):
        """Test unknown method error."""
        request = json.dumps({
            "jsonrpc": "2.0",
            "id": 4,
            "method": "unknown/method",
            "params": {},
        })
        
        response_str = await server.handle_message(request)
        response = json.loads(response_str)
        
        assert "error" in response
        assert response["error"]["code"] == -32601


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

### File 8: `README.md`

```markdown
# Base MCP Server

Abstract base class for implementing MCP (Model Context Protocol) servers.

## Installation

```bash
pip install -e .
```

## Usage

### Creating a Server

```python
from mcp_base_server import BaseMCPServer

class MyServer(BaseMCPServer):
    def _register_tools(self):
        self.add_tool(
            name="my_tool",
            description="Does something useful",
            input_schema={
                "type": "object",
                "properties": {
                    "input": {"type": "string"}
                },
                "required": ["input"]
            },
            handler=self._my_handler,
        )
    
    async def _my_handler(self, args):
        return f"Result: {args['input']}"
```

### Running with Transport

```python
from mcp_base_server import WebSocketTransport

server = MyServer(name="my-server", version="1.0.0")
transport = WebSocketTransport(host="localhost", port=8080)

await transport.start(server.handle_message)
```

## Testing

```bash
pytest tests/ -v
```
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `src/__init__.py` created
- [ ] `src/types.py` created with MCP types
- [ ] `src/protocol.py` created with JSON-RPC handler
- [ ] `src/base_server.py` created with abstract base class
- [ ] `src/transport.py` created with stdio/websocket
- [ ] `tests/test_base_server.py` created
- [ ] `README.md` created
- [ ] Package installs with `pip install -e .`
- [ ] All tests pass

---

## 🔍 VERIFICATION STEPS

```bash
cd mcp-base-server

# Install
pip install -e .

# Run tests
pytest tests/ -v

# Test import
python -c "from mcp_base_server import BaseMCPServer; print('OK')"
```

---

## 📣 COMPLETION NOTIFICATION

When this task is complete:
1. All verification steps pass
2. Update `prompts/index.md` - mark Task 2 as complete ✅
3. Proceed to Tasks 3-8 (individual MCP servers)

---

**Next Tasks**: `task_3_mcp_jira_server.md`, `task_4_mcp_git_server.md`, etc.
