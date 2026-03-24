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
