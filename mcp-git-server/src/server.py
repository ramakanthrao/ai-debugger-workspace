"""
Git MCP Server.

Extends BaseMCPServer with Git-specific tools.
"""

from typing import Any, Dict, Optional
import structlog

# Import from local src modules for mcp-base-server
import sys
from pathlib import Path

# Add parent paths to support cross-project imports during development
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
if base_server_path.exists():
    sys.path.insert(0, str(base_server_path))
if shared_config_path.exists():
    sys.path.insert(0, str(shared_config_path))

from src.base_server import BaseMCPServer
from src.settings import get_settings

from .git_client import GitClient

logger = structlog.get_logger()


class GitMCPServer(BaseMCPServer):
    """
    MCP Server for Git operations.
    
    Tools:
    - git_clone: Clone a repository
    - git_read_file: Read file contents
    - git_list_files: List files in repo
    - git_diff: Get file diff
    - git_blame: Get file blame
    - git_create_branch: Create branch
    - git_commit: Commit changes
    - git_push: Push to remote
    """
    
    def __init__(
        self,
        git_client: Optional[GitClient] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(name="git-mcp-server", version="1.0.0", config=config)
        
        if git_client:
            self._client = git_client
        else:
            settings = get_settings()
            self._client = GitClient(
                default_branch=settings.GIT_DEFAULT_BRANCH,
                clone_depth=settings.GIT_CLONE_DEPTH,
            )
    
    def _register_tools(self):
        """Register Git tools."""
        
        self.add_tool(
            name="git_clone",
            description="Clone a git repository",
            input_schema={
                "type": "object",
                "properties": {
                    "url": {"type": "string", "description": "Repository URL"},
                    "name": {"type": "string", "description": "Local name (optional)"},
                    "branch": {"type": "string", "description": "Branch to checkout"},
                },
                "required": ["url"]
            },
            handler=self._handle_clone,
        )
        
        self.add_tool(
            name="git_read_file",
            description="Read a file from a cloned repository",
            input_schema={
                "type": "object",
                "properties": {
                    "repo_name": {"type": "string"},
                    "file_path": {"type": "string"},
                },
                "required": ["repo_name", "file_path"]
            },
            handler=self._handle_read_file,
        )
        
        self.add_tool(
            name="git_list_files",
            description="List files in repository",
            input_schema={
                "type": "object",
                "properties": {
                    "repo_name": {"type": "string"},
                    "path": {"type": "string", "default": ""},
                    "pattern": {"type": "string", "default": "*.py"},
                },
                "required": ["repo_name"]
            },
            handler=self._handle_list_files,
        )
        
        self.add_tool(
            name="git_diff",
            description="Get diff for file or repository",
            input_schema={
                "type": "object",
                "properties": {
                    "repo_name": {"type": "string"},
                    "file_path": {"type": "string"},
                },
                "required": ["repo_name"]
            },
            handler=self._handle_diff,
        )
        
        self.add_tool(
            name="git_blame",
            description="Get blame information for a file",
            input_schema={
                "type": "object",
                "properties": {
                    "repo_name": {"type": "string"},
                    "file_path": {"type": "string"},
                },
                "required": ["repo_name", "file_path"]
            },
            handler=self._handle_blame,
        )
        
        self.add_tool(
            name="git_create_branch",
            description="Create and checkout a new branch",
            input_schema={
                "type": "object",
                "properties": {
                    "repo_name": {"type": "string"},
                    "branch_name": {"type": "string"},
                },
                "required": ["repo_name", "branch_name"]
            },
            handler=self._handle_create_branch,
        )
        
        self.add_tool(
            name="git_commit",
            description="Commit changes to repository",
            input_schema={
                "type": "object",
                "properties": {
                    "repo_name": {"type": "string"},
                    "message": {"type": "string"},
                    "files": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["repo_name", "message"]
            },
            handler=self._handle_commit,
        )
    
    async def _handle_clone(self, args: Dict[str, Any]) -> Dict[str, Any]:
        path = await self._client.clone(
            url=args["url"],
            name=args.get("name"),
            branch=args.get("branch"),
        )
        return {"success": True, "path": path}
    
    async def _handle_read_file(self, args: Dict[str, Any]) -> Dict[str, Any]:
        content = await self._client.read_file(args["repo_name"], args["file_path"])
        return {"content": content}
    
    async def _handle_list_files(self, args: Dict[str, Any]) -> Dict[str, Any]:
        files = await self._client.list_files(
            args["repo_name"],
            args.get("path", ""),
            args.get("pattern", "*"),
        )
        return {"files": files}
    
    async def _handle_diff(self, args: Dict[str, Any]) -> Dict[str, Any]:
        diff = await self._client.get_diff(args["repo_name"], args.get("file_path"))
        return {"diff": diff}
    
    async def _handle_blame(self, args: Dict[str, Any]) -> Dict[str, Any]:
        blame = await self._client.get_blame(args["repo_name"], args["file_path"])
        return {"blame": blame}
    
    async def _handle_create_branch(self, args: Dict[str, Any]) -> Dict[str, Any]:
        success = await self._client.create_branch(args["repo_name"], args["branch_name"])
        return {"success": success}
    
    async def _handle_commit(self, args: Dict[str, Any]) -> Dict[str, Any]:
        hash = await self._client.commit(
            args["repo_name"],
            args["message"],
            args.get("files"),
        )
        return {"success": True, "commit_hash": hash}
    
    async def stop(self):
        await super().stop()
        self._client.cleanup()
