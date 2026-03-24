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
