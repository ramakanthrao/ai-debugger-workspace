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
