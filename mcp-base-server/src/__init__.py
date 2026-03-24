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
