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
