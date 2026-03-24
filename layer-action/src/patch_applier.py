"""Patch Applier.

Applies code patches to files with backup and validation.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import List, Optional, Tuple
import difflib
import shutil
import structlog

logger = structlog.get_logger(__name__)


@dataclass
class Patch:
    """A code patch to apply to a file.
    
    Attributes:
        file_path: Path to the file to patch
        original_content: Content to find and replace
        patched_content: New content to insert
        description: Human-readable description of the patch
        line_start: Optional starting line number
        line_end: Optional ending line number
    """
    file_path: str
    original_content: str
    patched_content: str
    description: str = ""
    line_start: Optional[int] = None
    line_end: Optional[int] = None


@dataclass
class PatchResult:
    """Result of a patch application.
    
    Attributes:
        success: Whether the patch was applied successfully
        file_path: Path to the patched file
        backup_path: Path to the backup file (if created)
        error: Error message if failed
        diff: Unified diff of the changes
    """
    success: bool
    file_path: str
    backup_path: Optional[str] = None
    error: Optional[str] = None
    diff: Optional[str] = None


class PatchApplier:
    """Applies patches to source files.
    
    Features:
    - Automatic backup before patching
    - Syntax validation (optional)
    - Rollback support
    - Diff generation
    
    Example:
        ```python
        applier = PatchApplier(backup_dir=".backups")
        
        patch = Patch(
            file_path="test.py",
            original_content="old_code()",
            patched_content="new_code()",
            description="Update function call",
        )
        
        result = await applier.apply(patch)
        if result.success:
            print(f"Patched! Backup at: {result.backup_path}")
        else:
            print(f"Failed: {result.error}")
        ```
    """
    
    def __init__(
        self,
        backup_dir: str = "./.fix-backups",
        backup_enabled: bool = True,
        validate_syntax: bool = True,
    ) -> None:
        """Initialize PatchApplier.
        
        Args:
            backup_dir: Directory for backup files
            backup_enabled: Whether to create backups
            validate_syntax: Whether to validate syntax after patching
        """
        self._backup_dir = Path(backup_dir)
        self._backup_enabled = backup_enabled
        self._validate_syntax = validate_syntax
        self._applied_patches: List[PatchResult] = []
        self._logger = structlog.get_logger(__name__)
    
    @property
    def backup_dir(self) -> Path:
        """Get the backup directory path."""
        return self._backup_dir
    
    @property
    def backup_enabled(self) -> bool:
        """Get whether backup is enabled."""
        return self._backup_enabled
    
    @property
    def validate_syntax(self) -> bool:
        """Get whether syntax validation is enabled."""
        return self._validate_syntax
    
    async def apply(self, patch: Patch) -> PatchResult:
        """Apply a patch to a file.
        
        Args:
            patch: The patch to apply
            
        Returns:
            Result of the patch application
        """
        file_path = Path(patch.file_path)
        
        try:
            # Validate file exists
            if not file_path.exists():
                result = PatchResult(
                    success=False,
                    file_path=str(file_path),
                    error=f"File not found: {file_path}",
                )
                self._applied_patches.append(result)
                return result
            
            # Read current content
            current_content = file_path.read_text(encoding="utf-8")
            
            # Verify original content matches (if specified)
            if patch.original_content and patch.original_content not in current_content:
                result = PatchResult(
                    success=False,
                    file_path=str(file_path),
                    error="Original content not found in file",
                )
                self._applied_patches.append(result)
                return result
            
            # Create backup
            backup_path = None
            if self._backup_enabled:
                backup_path = await self._create_backup(file_path, current_content)
            
            # Apply patch
            if patch.original_content:
                new_content = current_content.replace(
                    patch.original_content,
                    patch.patched_content,
                    1  # Replace only first occurrence
                )
            else:
                new_content = patch.patched_content
            
            # Validate syntax if enabled
            if self._validate_syntax:
                is_valid, error = await self._validate(new_content, file_path.suffix)
                if not is_valid:
                    result = PatchResult(
                        success=False,
                        file_path=str(file_path),
                        error=f"Syntax validation failed: {error}",
                    )
                    self._applied_patches.append(result)
                    return result
            
            # Write patched content
            file_path.write_text(new_content, encoding="utf-8")
            
            # Generate diff
            diff = self._generate_diff(current_content, new_content, str(file_path))
            
            result = PatchResult(
                success=True,
                file_path=str(file_path),
                backup_path=backup_path,
                diff=diff,
            )
            
            self._applied_patches.append(result)
            self._logger.info(
                "Applied patch",
                file=str(file_path),
                description=patch.description,
            )
            
            return result
            
        except Exception as e:
            self._logger.error("Failed to apply patch", error=str(e), file=str(file_path))
            result = PatchResult(
                success=False,
                file_path=str(file_path),
                error=str(e),
            )
            self._applied_patches.append(result)
            return result
    
    async def apply_multiple(self, patches: List[Patch]) -> List[PatchResult]:
        """Apply multiple patches.
        
        Args:
            patches: List of patches to apply
            
        Returns:
            List of patch results
        """
        results = []
        for patch in patches:
            result = await self.apply(patch)
            results.append(result)
            if not result.success:
                self._logger.warning(
                    "Patch failed, stopping",
                    file=patch.file_path,
                    error=result.error,
                )
                break
        return results
    
    async def _create_backup(self, file_path: Path, content: str) -> str:
        """Create a backup of the file.
        
        Args:
            file_path: Original file path
            content: Content to backup
            
        Returns:
            Path to backup file
        """
        self._backup_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
        backup_path = self._backup_dir / backup_name
        
        backup_path.write_text(content, encoding="utf-8")
        self._logger.info("Created backup", backup_path=str(backup_path))
        
        return str(backup_path)
    
    async def _validate(self, content: str, file_extension: str) -> Tuple[bool, Optional[str]]:
        """Validate syntax of patched content.
        
        Args:
            content: Content to validate
            file_extension: File extension (e.g., ".py", ".js")
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if file_extension == ".py":
            return self._validate_python(content)
        elif file_extension in [".js", ".ts", ".mjs"]:
            return self._validate_javascript(content)
        
        # No validation for other file types
        return True, None
    
    def _validate_python(self, content: str) -> Tuple[bool, Optional[str]]:
        """Validate Python syntax.
        
        Args:
            content: Python code to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            compile(content, "<string>", "exec")
            return True, None
        except SyntaxError as e:
            return False, f"Line {e.lineno}: {e.msg}"
    
    def _validate_javascript(self, content: str) -> Tuple[bool, Optional[str]]:
        """Basic JavaScript/TypeScript validation.
        
        Args:
            content: JavaScript code to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            # Check for basic syntax issues - balanced brackets
            brackets = {"(": ")", "[": "]", "{": "}"}
            stack = []
            in_string = False
            string_char = None
            prev_char = None
            
            for char in content:
                # Handle string detection
                if char in ('"', "'", "`") and prev_char != "\\":
                    if not in_string:
                        in_string = True
                        string_char = char
                    elif char == string_char:
                        in_string = False
                        string_char = None
                
                if not in_string:
                    if char in brackets:
                        stack.append(brackets[char])
                    elif char in brackets.values():
                        if not stack or stack.pop() != char:
                            return False, "Mismatched brackets"
                
                prev_char = char
            
            if stack:
                return False, "Unclosed brackets"
            
            return True, None
            
        except Exception as e:
            return False, str(e)
    
    def _generate_diff(self, original: str, patched: str, file_path: str) -> str:
        """Generate unified diff.
        
        Args:
            original: Original content
            patched: Patched content
            file_path: File path for diff header
            
        Returns:
            Unified diff string
        """
        diff_lines = difflib.unified_diff(
            original.splitlines(keepends=True),
            patched.splitlines(keepends=True),
            fromfile=f"a/{file_path}",
            tofile=f"b/{file_path}",
        )
        return "".join(diff_lines)
    
    async def rollback(self, result: PatchResult) -> bool:
        """Rollback a patch using its backup.
        
        Args:
            result: The patch result to rollback
            
        Returns:
            True if rollback succeeded
        """
        if not result.backup_path:
            self._logger.error("No backup available for rollback")
            return False
        
        try:
            backup_path = Path(result.backup_path)
            target_path = Path(result.file_path)
            
            if backup_path.exists():
                shutil.copy2(backup_path, target_path)
                self._logger.info("Rolled back", file=str(target_path))
                return True
            
            self._logger.error("Backup file not found", backup=str(backup_path))
            return False
            
        except Exception as e:
            self._logger.error("Rollback failed", error=str(e))
            return False
    
    async def rollback_all(self) -> List[bool]:
        """Rollback all applied patches in reverse order.
        
        Returns:
            List of rollback results
        """
        results = []
        for patch_result in reversed(self._applied_patches):
            result = await self.rollback(patch_result)
            results.append(result)
        return results
    
    def get_applied_patches(self) -> List[PatchResult]:
        """Get list of applied patches.
        
        Returns:
            Copy of applied patches list
        """
        return self._applied_patches.copy()
    
    def clear_history(self) -> None:
        """Clear the applied patches history."""
        self._applied_patches.clear()
