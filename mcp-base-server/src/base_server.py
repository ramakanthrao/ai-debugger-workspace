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
