"""Tests for Git MCP Server."""

import pytest
import asyncio
import tempfile
from pathlib import Path
import sys

# Add parent paths
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
sys.path.insert(0, str(base_server_path))
sys.path.insert(0, str(shared_config_path))
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.git_client import GitClient
from src.server import GitMCPServer


@pytest.fixture
def temp_workspace():
    """Create temp workspace directory."""
    temp_dir = tempfile.mkdtemp()
    yield temp_dir
    import shutil
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def git_client(temp_workspace):
    """Create GitClient instance."""
    client = GitClient(workspace_dir=temp_workspace)
    yield client
    client.cleanup()


class TestGitClient:
    """Tests for GitClient."""
    
    def test_client_initialization(self, git_client, temp_workspace):
        """Test client initializes with workspace dir."""
        assert git_client.workspace_dir == Path(temp_workspace)
        assert git_client.default_branch == "main"
        assert git_client.clone_depth == 1
    
    def test_client_custom_config(self, temp_workspace):
        """Test client with custom config."""
        client = GitClient(
            workspace_dir=temp_workspace,
            default_branch="develop",
            clone_depth=5,
        )
        assert client.default_branch == "develop"
        assert client.clone_depth == 5
        client.cleanup()


class TestGitMCPServer:
    """Tests for GitMCPServer."""
    
    def test_server_creation(self, git_client):
        """Test server creation."""
        server = GitMCPServer(git_client=git_client)
        assert server.name == "git-mcp-server"
        assert server.version == "1.0.0"
    
    @pytest.mark.asyncio
    async def test_server_has_tools(self, git_client):
        """Test server has all Git tools after start."""
        server = GitMCPServer(git_client=git_client)
        await server.start()  # Tools are registered on start
        
        expected_tools = [
            "git_clone",
            "git_read_file",
            "git_list_files",
            "git_diff",
            "git_blame",
            "git_create_branch",
            "git_commit",
        ]
        
        tool_names = server.get_tool_names()
        for tool in expected_tools:
            assert tool in tool_names, f"Missing tool: {tool}"
        
        await server.stop()
    
    @pytest.mark.asyncio
    async def test_server_start_stop(self, git_client):
        """Test server lifecycle."""
        server = GitMCPServer(git_client=git_client)
        await server.start()
        assert server._initialized  # Check _initialized not _running
        
        await server.stop()


class TestGitOperations:
    """Tests for Git operations (requires actual git repo)."""
    
    @pytest.mark.asyncio
    async def test_read_file_not_found(self, git_client):
        """Test error on non-existent repo."""
        with pytest.raises(ValueError, match="Repository not found"):
            await git_client.read_file("nonexistent", "file.py")
    
    @pytest.mark.asyncio
    async def test_list_files_not_found(self, git_client):
        """Test error on non-existent repo."""
        with pytest.raises(ValueError, match="Repository not found"):
            await git_client.list_files("nonexistent")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
