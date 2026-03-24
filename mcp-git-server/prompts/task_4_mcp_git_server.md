# Task 4: Git MCP Server Project

> **Objective**: Create a Git MCP server for repository operations.
> **Dependencies**: Task 2 (mcp-base-server)
> **Project Folder**: `mcp-git-server/`
> **Estimated Time**: 40 minutes

---

## 📋 PRE-TASK CHECKLIST

- [ ] Task 2 completed (mcp-base-server exists)
- [ ] `mcp-git-server/` folder exists
- [ ] Git installed on system

---

## 🎯 TASK DESCRIPTION

Create a Git MCP server that:
1. Clones repositories
2. Reads source files
3. Gets file diffs and blame
4. Creates branches and commits
5. All operations configurable via settings

---

## 📁 PROJECT STRUCTURE

```
mcp-git-server/
├── prompts/
├── src/
│   ├── __init__.py
│   ├── server.py
│   └── git_client.py
├── tests/
├── pyproject.toml
└── README.md
```

---

## 🛠️ IMPLEMENTATION

### File 1: `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "mcp-git-server"
version = "0.1.0"
description = "Git MCP server for AI Debugger"
requires-python = ">=3.11"
dependencies = [
    "mcp-base-server",
    "ai-debugger-shared-config",
    "gitpython>=3.1.40",
]
```

### File 2: `src/git_client.py`

```python
"""
Git Operations Client.

Async wrapper around GitPython for repository operations.
"""

from typing import Any, Dict, List, Optional
from pathlib import Path
import asyncio
import tempfile
import shutil
import structlog
from git import Repo, GitCommandError

logger = structlog.get_logger()


class GitClient:
    """
    Git operations client.
    
    All paths and URLs are configurable - no hard-coded values.
    """
    
    def __init__(
        self,
        workspace_dir: Optional[str] = None,
        default_branch: str = "main",
        clone_depth: int = 1,
    ):
        """
        Initialize Git client.
        
        Args:
            workspace_dir: Base directory for cloned repos
            default_branch: Default branch name
            clone_depth: Shallow clone depth (0 = full)
        """
        self.workspace_dir = Path(workspace_dir) if workspace_dir else Path(tempfile.mkdtemp())
        self.default_branch = default_branch
        self.clone_depth = clone_depth
        
        self._repos: Dict[str, Repo] = {}
    
    async def clone(
        self,
        url: str,
        name: Optional[str] = None,
        branch: Optional[str] = None,
    ) -> str:
        """
        Clone a repository.
        
        Args:
            url: Repository URL
            name: Local directory name (optional)
            branch: Branch to checkout (optional)
        
        Returns:
            Path to cloned repository
        """
        loop = asyncio.get_event_loop()
        
        repo_name = name or url.split("/")[-1].replace(".git", "")
        repo_path = self.workspace_dir / repo_name
        
        # Clone in thread pool
        def _clone():
            if repo_path.exists():
                shutil.rmtree(repo_path)
            
            clone_args = {"to_path": str(repo_path)}
            
            if self.clone_depth > 0:
                clone_args["depth"] = self.clone_depth
            
            if branch:
                clone_args["branch"] = branch
            
            repo = Repo.clone_from(url, **clone_args)
            return repo
        
        repo = await loop.run_in_executor(None, _clone)
        self._repos[repo_name] = repo
        
        logger.info("Repository cloned", url=url, path=str(repo_path))
        return str(repo_path)
    
    async def read_file(self, repo_name: str, file_path: str) -> str:
        """
        Read file from repository.
        
        Args:
            repo_name: Repository name
            file_path: Path relative to repo root
        
        Returns:
            File contents
        """
        repo = self._repos.get(repo_name)
        if not repo:
            raise ValueError(f"Repository not found: {repo_name}")
        
        full_path = Path(repo.working_dir) / file_path
        
        if not full_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        return full_path.read_text()
    
    async def list_files(
        self,
        repo_name: str,
        path: str = "",
        pattern: str = "*",
    ) -> List[str]:
        """
        List files in repository.
        
        Args:
            repo_name: Repository name
            path: Directory path (relative)
            pattern: Glob pattern
        
        Returns:
            List of file paths
        """
        repo = self._repos.get(repo_name)
        if not repo:
            raise ValueError(f"Repository not found: {repo_name}")
        
        base_path = Path(repo.working_dir) / path
        files = [
            str(f.relative_to(repo.working_dir))
            for f in base_path.rglob(pattern)
            if f.is_file() and ".git" not in str(f)
        ]
        
        return files
    
    async def get_diff(
        self,
        repo_name: str,
        file_path: Optional[str] = None,
        commit: str = "HEAD",
    ) -> str:
        """
        Get diff for file or entire repo.
        
        Args:
            repo_name: Repository name
            file_path: Optional specific file
            commit: Commit to diff against
        
        Returns:
            Diff output
        """
        repo = self._repos.get(repo_name)
        if not repo:
            raise ValueError(f"Repository not found: {repo_name}")
        
        if file_path:
            return repo.git.diff(commit, "--", file_path)
        else:
            return repo.git.diff(commit)
    
    async def get_blame(self, repo_name: str, file_path: str) -> List[Dict[str, Any]]:
        """
        Get blame for file.
        
        Args:
            repo_name: Repository name
            file_path: File path
        
        Returns:
            List of blame entries
        """
        repo = self._repos.get(repo_name)
        if not repo:
            raise ValueError(f"Repository not found: {repo_name}")
        
        blame = repo.blame("HEAD", file_path)
        
        result = []
        for commit, lines in blame:
            result.append({
                "commit": commit.hexsha[:8],
                "author": commit.author.name,
                "date": commit.authored_datetime.isoformat(),
                "lines": [line for line in lines],
            })
        
        return result
    
    async def create_branch(self, repo_name: str, branch_name: str) -> bool:
        """
        Create a new branch.
        
        Args:
            repo_name: Repository name
            branch_name: New branch name
        
        Returns:
            Success boolean
        """
        repo = self._repos.get(repo_name)
        if not repo:
            raise ValueError(f"Repository not found: {repo_name}")
        
        try:
            repo.create_head(branch_name)
            repo.heads[branch_name].checkout()
            logger.info("Branch created", branch=branch_name)
            return True
        except GitCommandError as e:
            logger.error("Failed to create branch", error=str(e))
            return False
    
    async def commit(
        self,
        repo_name: str,
        message: str,
        files: Optional[List[str]] = None,
    ) -> str:
        """
        Commit changes.
        
        Args:
            repo_name: Repository name
            message: Commit message
            files: Optional list of files to stage
        
        Returns:
            Commit hash
        """
        repo = self._repos.get(repo_name)
        if not repo:
            raise ValueError(f"Repository not found: {repo_name}")
        
        if files:
            repo.index.add(files)
        else:
            repo.git.add("-A")
        
        commit = repo.index.commit(message)
        logger.info("Committed", hash=commit.hexsha[:8])
        
        return commit.hexsha
    
    async def push(self, repo_name: str, remote: str = "origin") -> bool:
        """Push changes to remote."""
        repo = self._repos.get(repo_name)
        if not repo:
            raise ValueError(f"Repository not found: {repo_name}")
        
        try:
            origin = repo.remote(remote)
            origin.push()
            return True
        except GitCommandError as e:
            logger.error("Push failed", error=str(e))
            return False
    
    def cleanup(self, repo_name: Optional[str] = None):
        """Clean up cloned repositories."""
        if repo_name and repo_name in self._repos:
            repo = self._repos.pop(repo_name)
            shutil.rmtree(repo.working_dir, ignore_errors=True)
        elif repo_name is None:
            for name, repo in self._repos.items():
                shutil.rmtree(repo.working_dir, ignore_errors=True)
            self._repos.clear()
```

### File 3: `src/server.py`

```python
"""
Git MCP Server.

Extends BaseMCPServer with Git-specific tools.
"""

from typing import Any, Dict, Optional
import structlog

from mcp_base_server import BaseMCPServer
from shared_config import get_settings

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
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `src/git_client.py` created with async operations
- [ ] `src/server.py` created with all tools
- [ ] Tests created and passing
- [ ] Can clone and read from repositories

---

## 🔍 VERIFICATION

```bash
cd mcp-git-server
pip install -e .
pytest tests/ -v
python -c "from mcp_git_server import GitMCPServer; print('OK')"
```

---

**Next Task**: `task_5_mcp_browser_server.md`
