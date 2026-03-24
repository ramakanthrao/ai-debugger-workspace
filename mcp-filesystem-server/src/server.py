"""
Filesystem MCP Server.

Extends BaseMCPServer with filesystem operations.
"""

from typing import Any, Dict, Optional
from pathlib import Path
import sys
import structlog

# Add parent paths for cross-project imports during development
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
if base_server_path.exists():
    sys.path.insert(0, str(base_server_path))
if shared_config_path.exists():
    sys.path.insert(0, str(shared_config_path))

from src.base_server import BaseMCPServer
from .fs_operations import FilesystemOperations

logger = structlog.get_logger()


class FilesystemMCPServer(BaseMCPServer):
    """
    MCP Server for filesystem operations.
    
    Tools:
    - fs_read: Read file contents
    - fs_write: Write content to file
    - fs_list: List directory contents
    - fs_search: Search for files
    - fs_mkdir: Create directory
    - fs_delete: Delete file or directory
    - fs_exists: Check if path exists
    """
    
    def __init__(
        self,
        fs_ops: Optional[FilesystemOperations] = None,
        base_dir: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(name="filesystem-mcp-server", version="1.0.0", config=config)
        self._fs = fs_ops or FilesystemOperations(base_dir=base_dir)
    
    def _register_tools(self):
        """Register filesystem tools."""
        
        self.add_tool(
            name="fs_read",
            description="Read file contents",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path relative to base directory"},
                    "encoding": {"type": "string", "default": "utf-8"}
                },
                "required": ["path"]
            },
            handler=self._handle_read,
        )
        
        self.add_tool(
            name="fs_write",
            description="Write content to file",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path relative to base directory"},
                    "content": {"type": "string", "description": "Content to write"}
                },
                "required": ["path", "content"]
            },
            handler=self._handle_write,
        )
        
        self.add_tool(
            name="fs_list",
            description="List directory contents",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "default": "."},
                    "pattern": {"type": "string", "default": "*"},
                    "recursive": {"type": "boolean", "default": False}
                }
            },
            handler=self._handle_list,
        )
        
        self.add_tool(
            name="fs_search",
            description="Search for files by pattern and optionally content",
            input_schema={
                "type": "object",
                "properties": {
                    "pattern": {"type": "string", "description": "Glob pattern for filenames"},
                    "content_pattern": {"type": "string", "description": "Regex pattern for content"},
                    "path": {"type": "string", "default": "."}
                },
                "required": ["pattern"]
            },
            handler=self._handle_search,
        )
        
        self.add_tool(
            name="fs_mkdir",
            description="Create directory",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Directory path to create"}
                },
                "required": ["path"]
            },
            handler=self._handle_mkdir,
        )
        
        self.add_tool(
            name="fs_delete",
            description="Delete file or directory",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to delete"},
                    "recursive": {"type": "boolean", "default": False, "description": "Recursively delete directories"}
                },
                "required": ["path"]
            },
            handler=self._handle_delete,
        )
        
        self.add_tool(
            name="fs_exists",
            description="Check if path exists",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "Path to check"}
                },
                "required": ["path"]
            },
            handler=self._handle_exists,
        )
    
    async def _handle_read(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle read file request."""
        try:
            content = await self._fs.read_file(args["path"], args.get("encoding", "utf-8"))
            return {"success": True, "content": content}
        except FileNotFoundError:
            return {"success": False, "error": "File not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _handle_write(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle write file request."""
        try:
            success = await self._fs.write_file(args["path"], args["content"])
            return {"success": success}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _handle_list(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle list directory request."""
        try:
            items = await self._fs.list_directory(
                args.get("path", "."),
                args.get("pattern", "*"),
                args.get("recursive", False),
            )
            return {"success": True, "items": items}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _handle_search(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle search files request."""
        try:
            matches = await self._fs.search_files(
                args["pattern"],
                args.get("content_pattern"),
                args.get("path", "."),
            )
            return {"success": True, "matches": matches}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _handle_mkdir(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle create directory request."""
        try:
            success = await self._fs.create_directory(args["path"])
            return {"success": success}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _handle_delete(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle delete request."""
        try:
            path = args["path"]
            if await self._fs.file_exists(path):
                full_path = self._fs._resolve_path(path)
                if full_path.is_dir():
                    success = await self._fs.delete_directory(path, args.get("recursive", False))
                else:
                    success = await self._fs.delete_file(path)
                return {"success": success}
            return {"success": False, "error": "Path not found"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _handle_exists(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle exists check request."""
        try:
            exists = await self._fs.file_exists(args["path"])
            return {"success": True, "exists": exists}
        except Exception as e:
            return {"success": False, "error": str(e)}
