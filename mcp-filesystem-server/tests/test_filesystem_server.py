"""Tests for Filesystem MCP Server."""

import pytest
import tempfile
from pathlib import Path
import sys

# Add parent paths
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
sys.path.insert(0, str(base_server_path))
sys.path.insert(0, str(shared_config_path))
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.fs_operations import FilesystemOperations
from src.server import FilesystemMCPServer


@pytest.fixture
def temp_dir():
    """Create temp directory for testing."""
    with tempfile.TemporaryDirectory() as tmp:
        yield tmp


@pytest.fixture
def fs_ops(temp_dir):
    """Create FilesystemOperations instance."""
    return FilesystemOperations(base_dir=temp_dir)


class TestFilesystemOperations:
    """Tests for FilesystemOperations."""
    
    def test_initialization(self, fs_ops, temp_dir):
        """Test operations initialization."""
        assert fs_ops.base_dir == Path(temp_dir)
        assert fs_ops.allowed_patterns == ["*"]
    
    def test_path_resolution(self, fs_ops, temp_dir):
        """Test path resolution."""
        resolved = fs_ops._resolve_path("test.txt")
        assert str(resolved) == str(Path(temp_dir) / "test.txt")
    
    def test_path_escape_prevention(self, fs_ops):
        """Test path traversal prevention."""
        with pytest.raises(ValueError, match="Path escape attempt"):
            fs_ops._resolve_path("../../../etc/passwd")
    
    @pytest.mark.asyncio
    async def test_write_and_read_file(self, fs_ops):
        """Test writing and reading file."""
        content = "Hello, World!"
        await fs_ops.write_file("test.txt", content)
        
        read_content = await fs_ops.read_file("test.txt")
        assert read_content == content
    
    @pytest.mark.asyncio
    async def test_file_exists(self, fs_ops):
        """Test file existence check."""
        assert not await fs_ops.file_exists("nonexistent.txt")
        
        await fs_ops.write_file("exists.txt", "content")
        assert await fs_ops.file_exists("exists.txt")
    
    @pytest.mark.asyncio
    async def test_create_and_delete_directory(self, fs_ops):
        """Test directory creation and deletion."""
        await fs_ops.create_directory("subdir/nested")
        assert await fs_ops.file_exists("subdir/nested")
        
        await fs_ops.delete_directory("subdir", recursive=True)
        assert not await fs_ops.file_exists("subdir")
    
    @pytest.mark.asyncio
    async def test_list_directory(self, fs_ops):
        """Test directory listing."""
        await fs_ops.write_file("file1.txt", "content1")
        await fs_ops.write_file("file2.txt", "content2")
        await fs_ops.create_directory("subdir")
        
        items = await fs_ops.list_directory(".")
        names = [item["name"] for item in items]
        
        assert "file1.txt" in names
        assert "file2.txt" in names
        assert "subdir" in names
    
    @pytest.mark.asyncio
    async def test_search_files(self, fs_ops):
        """Test file search."""
        await fs_ops.write_file("test1.py", "def hello():\n    pass")
        await fs_ops.write_file("test2.py", "def world():\n    pass")
        await fs_ops.write_file("data.json", "{}")
        
        # Search by pattern
        matches = await fs_ops.search_files("*.py")
        assert len(matches) == 2
        
        # Search with content pattern
        matches = await fs_ops.search_files("*.py", content_pattern="hello")
        assert len(matches) == 1
        assert matches[0]["name"] == "test1.py"


class TestFilesystemMCPServer:
    """Tests for FilesystemMCPServer."""
    
    def test_server_creation(self, temp_dir):
        """Test server creation."""
        server = FilesystemMCPServer(base_dir=temp_dir)
        assert server.name == "filesystem-mcp-server"
        assert server.version == "1.0.0"
    
    @pytest.mark.asyncio
    async def test_server_has_tools(self, temp_dir):
        """Test server has all filesystem tools."""
        server = FilesystemMCPServer(base_dir=temp_dir)
        await server.start()
        
        expected_tools = [
            "fs_read",
            "fs_write",
            "fs_list",
            "fs_search",
            "fs_mkdir",
            "fs_delete",
            "fs_exists",
        ]
        
        tool_names = server.get_tool_names()
        for tool in expected_tools:
            assert tool in tool_names, f"Missing tool: {tool}"
        
        await server.stop()
    
    @pytest.mark.asyncio
    async def test_handle_write_and_read(self, temp_dir):
        """Test write and read handlers."""
        server = FilesystemMCPServer(base_dir=temp_dir)
        await server.start()
        
        # Write
        result = await server._handle_write({
            "path": "test.txt",
            "content": "Hello from test"
        })
        assert result["success"] is True
        
        # Read
        result = await server._handle_read({"path": "test.txt"})
        assert result["success"] is True
        assert result["content"] == "Hello from test"
        
        await server.stop()
    
    @pytest.mark.asyncio
    async def test_handle_read_not_found(self, temp_dir):
        """Test read handler with non-existent file."""
        server = FilesystemMCPServer(base_dir=temp_dir)
        await server.start()
        
        result = await server._handle_read({"path": "nonexistent.txt"})
        assert result["success"] is False
        assert "error" in result
        
        await server.stop()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
