# Task 6: Filesystem MCP Server Project

> **Objective**: Create a Filesystem MCP server for file operations.
> **Dependencies**: Task 2 (mcp-base-server)
> **Project Folder**: `mcp-filesystem-server/`
> **Estimated Time**: 30 minutes

---

## 🎯 TASK DESCRIPTION

Create a Filesystem MCP server that:
1. Reads/writes files
2. Lists directories
3. Searches with glob patterns
4. Creates/deletes files and folders
5. Watches for file changes

---

## 📁 PROJECT STRUCTURE

```
mcp-filesystem-server/
├── src/
│   ├── __init__.py
│   ├── server.py
│   └── fs_operations.py
├── tests/
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `src/fs_operations.py`

```python
"""
Filesystem Operations.

Async file operations with proper error handling.
"""

from typing import Any, Dict, List, Optional
from pathlib import Path
import asyncio
import aiofiles
import fnmatch
import structlog

logger = structlog.get_logger()


class FilesystemOperations:
    """
    Async filesystem operations.
    
    Configurable base directory for security.
    """
    
    def __init__(
        self,
        base_dir: Optional[str] = None,
        allowed_patterns: Optional[List[str]] = None,
    ):
        """
        Initialize filesystem operations.
        
        Args:
            base_dir: Base directory (operations restricted to this)
            allowed_patterns: Allowed file patterns (e.g., ["*.py", "*.json"])
        """
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        self.allowed_patterns = allowed_patterns or ["*"]
    
    def _resolve_path(self, path: str) -> Path:
        """Resolve path relative to base_dir."""
        resolved = (self.base_dir / path).resolve()
        
        # Security check - must be under base_dir
        if not str(resolved).startswith(str(self.base_dir.resolve())):
            raise ValueError(f"Path escape attempt: {path}")
        
        return resolved
    
    async def read_file(self, path: str, encoding: str = "utf-8") -> str:
        """Read file contents."""
        full_path = self._resolve_path(path)
        
        async with aiofiles.open(full_path, mode="r", encoding=encoding) as f:
            return await f.read()
    
    async def write_file(self, path: str, content: str, encoding: str = "utf-8") -> bool:
        """Write file contents."""
        full_path = self._resolve_path(path)
        full_path.parent.mkdir(parents=True, exist_ok=True)
        
        async with aiofiles.open(full_path, mode="w", encoding=encoding) as f:
            await f.write(content)
        
        return True
    
    async def append_file(self, path: str, content: str) -> bool:
        """Append to file."""
        full_path = self._resolve_path(path)
        
        async with aiofiles.open(full_path, mode="a") as f:
            await f.write(content)
        
        return True
    
    async def delete_file(self, path: str) -> bool:
        """Delete a file."""
        full_path = self._resolve_path(path)
        full_path.unlink()
        return True
    
    async def list_directory(
        self,
        path: str = ".",
        pattern: str = "*",
        recursive: bool = False,
    ) -> List[Dict[str, Any]]:
        """List directory contents."""
        full_path = self._resolve_path(path)
        
        if recursive:
            items = list(full_path.rglob(pattern))
        else:
            items = list(full_path.glob(pattern))
        
        return [
            {
                "name": item.name,
                "path": str(item.relative_to(self.base_dir)),
                "is_file": item.is_file(),
                "is_dir": item.is_dir(),
                "size": item.stat().st_size if item.is_file() else 0,
            }
            for item in items
            if not item.name.startswith(".")
        ]
    
    async def create_directory(self, path: str) -> bool:
        """Create directory."""
        full_path = self._resolve_path(path)
        full_path.mkdir(parents=True, exist_ok=True)
        return True
    
    async def delete_directory(self, path: str, recursive: bool = False) -> bool:
        """Delete directory."""
        full_path = self._resolve_path(path)
        
        if recursive:
            import shutil
            shutil.rmtree(full_path)
        else:
            full_path.rmdir()
        
        return True
    
    async def file_exists(self, path: str) -> bool:
        """Check if file exists."""
        full_path = self._resolve_path(path)
        return full_path.exists()
    
    async def search_files(
        self,
        pattern: str,
        content_pattern: Optional[str] = None,
        path: str = ".",
    ) -> List[Dict[str, Any]]:
        """
        Search for files matching pattern.
        
        Args:
            pattern: Glob pattern for filenames
            content_pattern: Optional regex for content search
            path: Base path for search
        """
        import re
        
        full_path = self._resolve_path(path)
        matches = []
        
        for file_path in full_path.rglob(pattern):
            if file_path.is_file():
                match_info = {
                    "path": str(file_path.relative_to(self.base_dir)),
                    "name": file_path.name,
                }
                
                if content_pattern:
                    try:
                        content = file_path.read_text()
                        if re.search(content_pattern, content):
                            # Find matching lines
                            match_info["matches"] = [
                                {"line": i + 1, "text": line}
                                for i, line in enumerate(content.split("\n"))
                                if re.search(content_pattern, line)
                            ][:10]  # Limit matches
                            matches.append(match_info)
                    except Exception:
                        pass
                else:
                    matches.append(match_info)
        
        return matches[:100]  # Limit results
```

### `src/server.py`

```python
"""
Filesystem MCP Server.
"""

from typing import Any, Dict, Optional
import structlog

from mcp_base_server import BaseMCPServer
from .fs_operations import FilesystemOperations

logger = structlog.get_logger()


class FilesystemMCPServer(BaseMCPServer):
    """
    MCP Server for filesystem operations.
    
    Tools: fs_read, fs_write, fs_list, fs_search, fs_mkdir, fs_delete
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
        self.add_tool(
            name="fs_read",
            description="Read file contents",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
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
                    "path": {"type": "string"},
                    "content": {"type": "string"}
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
            description="Search for files",
            input_schema={
                "type": "object",
                "properties": {
                    "pattern": {"type": "string"},
                    "content_pattern": {"type": "string"},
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
                "properties": {"path": {"type": "string"}},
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
                    "path": {"type": "string"},
                    "recursive": {"type": "boolean", "default": False}
                },
                "required": ["path"]
            },
            handler=self._handle_delete,
        )
    
    async def _handle_read(self, args: Dict[str, Any]) -> Dict[str, Any]:
        content = await self._fs.read_file(args["path"], args.get("encoding", "utf-8"))
        return {"content": content}
    
    async def _handle_write(self, args: Dict[str, Any]) -> Dict[str, Any]:
        success = await self._fs.write_file(args["path"], args["content"])
        return {"success": success}
    
    async def _handle_list(self, args: Dict[str, Any]) -> Dict[str, Any]:
        items = await self._fs.list_directory(
            args.get("path", "."),
            args.get("pattern", "*"),
            args.get("recursive", False),
        )
        return {"items": items}
    
    async def _handle_search(self, args: Dict[str, Any]) -> Dict[str, Any]:
        matches = await self._fs.search_files(
            args["pattern"],
            args.get("content_pattern"),
            args.get("path", "."),
        )
        return {"matches": matches}
    
    async def _handle_mkdir(self, args: Dict[str, Any]) -> Dict[str, Any]:
        success = await self._fs.create_directory(args["path"])
        return {"success": success}
    
    async def _handle_delete(self, args: Dict[str, Any]) -> Dict[str, Any]:
        path = args["path"]
        if await self._fs.file_exists(path):
            # Check if it's a directory
            from pathlib import Path
            full_path = self._fs._resolve_path(path)
            if full_path.is_dir():
                success = await self._fs.delete_directory(path, args.get("recursive", False))
            else:
                success = await self._fs.delete_file(path)
            return {"success": success}
        return {"success": False, "error": "Path not found"}
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created with aiofiles dependency
- [ ] `src/fs_operations.py` created with all operations
- [ ] `src/server.py` created with all tools
- [ ] Security: Path traversal protection implemented
- [ ] Tests passing
- [ ] Can read/write files

---

## 🔍 VERIFICATION

```bash
cd mcp-filesystem-server
pip install -e .
pytest tests/ -v
python -c "from mcp_filesystem_server import FilesystemMCPServer; print('OK')"
```

---

**Next Task**: `task_7_mcp_llm_server.md`
