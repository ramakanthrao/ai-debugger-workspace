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
