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
        return cls(id=id, result=result, error=None)
    
    @classmethod
    def from_error(cls, id: Optional[Union[str, int]], error: MCPError) -> "MCPResponse":
        """Create error response."""
        return cls(id=id, error=error.to_dict(), result=None)
    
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
            return MCPResponse.from_error(req_id, e)
            
        except Exception as e:
            logger.exception("Unexpected error")
            return MCPResponse.from_error(
                None,
                MCPError(MCPErrorCode.INTERNAL_ERROR, str(e))
            )
