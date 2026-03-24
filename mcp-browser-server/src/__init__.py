"""
MCP Browser Server.

Provides browser automation and CDP debugging through the Model Context Protocol.
"""

from .cdp_client import CDPClient, ConsoleEntry, ExceptionEntry, NetworkEntry
from .playwright_wrapper import PlaywrightWrapper
from .server import BrowserMCPServer

__all__ = [
    "CDPClient",
    "ConsoleEntry",
    "ExceptionEntry",
    "NetworkEntry",
    "PlaywrightWrapper",
    "BrowserMCPServer",
]
