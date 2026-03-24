"""
Filesystem Operations.

Async file operations with proper error handling.
"""

from typing import Any, Dict, List, Optional
from pathlib import Path
import re
import shutil
import aiofiles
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
    
    async def get_file_info(self, path: str) -> Dict[str, Any]:
        """Get file metadata."""
        full_path = self._resolve_path(path)
        
        if not full_path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        stat = full_path.stat()
        return {
            "name": full_path.name,
            "path": str(full_path.relative_to(self.base_dir)),
            "is_file": full_path.is_file(),
            "is_dir": full_path.is_dir(),
            "size": stat.st_size,
            "modified": stat.st_mtime,
            "created": stat.st_ctime,
        }
