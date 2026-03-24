"""Action Layer.

Central component for applying fixes and patches.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Tuple
import structlog

from .patch_applier import PatchApplier, Patch, PatchResult
from .runtime_injector import RuntimeInjector, CDPSession, Page
from .retry_manager import RetryManager, RetryConfig, RetryResult, is_transient_error

logger = structlog.get_logger(__name__)


@dataclass
class FixResult:
    """Result of a fix application."""
    success: bool
    patch_result: Optional[PatchResult] = None
    error: Optional[str] = None
    validated: bool = False
    retry_attempts: int = 0


class ActionLayer:
    """Action Layer - Execution and patching component.
    
    Coordinates:
    - File patching with backup and validation
    - Runtime injection via CDP
    - Retry management with exponential backoff
    - Fix validation
    
    Example:
        ```python
        action = ActionLayer(cdp_session=cdp, page=page)
        
        # Apply selector fix at runtime
        result = await action.apply_selector_fix("#old-btn", "#new-btn")
        
        # Apply code patch to file
        result = await action.apply_code_patch(
            file_path="test.py",
            original_content="old_code()",
            patched_content="new_code()",
        )
        
        # Execute with retry
        result = await action.execute_with_retry(flaky_operation)
        ```
    """
    
    def __init__(
        self,
        cdp_session: Optional[CDPSession] = None,
        page: Optional[Page] = None,
        config: Optional[Dict[str, Any]] = None,
        backup_dir: Optional[str] = None,
        backup_enabled: bool = True,
        validate_syntax: bool = True,
    ) -> None:
        """Initialize Action Layer.
        
        Args:
            cdp_session: CDP session for runtime injection
            page: Playwright page for validation
            config: Configuration options
            backup_dir: Directory for backup files (overrides config)
            backup_enabled: Whether to create backups (overrides config)
            validate_syntax: Whether to validate syntax (overrides config)
        """
        self._config = config or {}
        self._logger = structlog.get_logger(__name__)
        
        # Initialize patch applier (explicit params take precedence over config)
        patching_config = self._config.get("patching", {})
        self._patcher = PatchApplier(
            backup_dir=backup_dir or patching_config.get("backup_dir", "./.fix-backups"),
            backup_enabled=backup_enabled if backup_enabled is not True else patching_config.get("backup_original", True),
            validate_syntax=validate_syntax if validate_syntax is not True else patching_config.get("validate_syntax", True),
        )
        
        # Store for property access
        self._backup_enabled = backup_enabled
        self._validate_syntax = validate_syntax
        
        # Initialize runtime injector
        self._injector = RuntimeInjector(cdp_session, page) if (cdp_session or page) else None
        
        # Initialize retry manager
        retry_config = self._config.get("retry", {})
        self._retry = RetryManager(RetryConfig(
            max_attempts=retry_config.get("max_attempts", 3),
            backoff_base_ms=retry_config.get("backoff_base_ms", 1000),
            backoff_multiplier=retry_config.get("backoff_multiplier", 2.0),
            max_backoff_ms=retry_config.get("max_backoff_ms", 30000),
        ))
        
        self._page = page
        self._cdp_session = cdp_session
    
    async def apply_selector_fix(
        self,
        original_selector: str,
        fixed_selector: str,
        validate: bool = True,
    ) -> Dict[str, Any]:
        """Apply a selector fix at runtime.
        
        Args:
            original_selector: Original failing selector
            fixed_selector: New selector to use
            validate: Whether to validate the fix works
            
        Returns:
            Result dict with 'success' status
        """
        if not self._injector:
            return {"success": False, "error": "No CDP session or page available"}
        
        # Inject the fix
        injected = await self._injector.inject_selector_override(
            original_selector,
            fixed_selector,
        )
        
        if not injected:
            return {"success": False, "error": "Injection failed"}
        
        # Validate if requested
        if validate:
            timeout_ms = self._config.get("injection", {}).get("timeout_ms", 5000)
            found = await self._injector.wait_for_selector(
                fixed_selector,
                timeout_ms=timeout_ms,
            )
            if not found:
                return {
                    "success": False,
                    "error": f"Selector not found after fix: {fixed_selector}",
                    "validated": False,
                }
        
        self._logger.info(
            "Applied selector fix",
            original=original_selector,
            fixed=fixed_selector,
        )
        
        return {
            "success": True,
            "original": original_selector,
            "fixed": fixed_selector,
            "validated": validate,
        }
    
    async def apply_code_patch(
        self,
        file_path: str,
        original_content: str,
        patched_content: str,
        description: str = "",
    ) -> PatchResult:
        """Apply a code patch to a file.
        
        Args:
            file_path: Path to the file
            original_content: Content to replace
            patched_content: New content
            description: Patch description
            
        Returns:
            PatchResult with success status
        """
        patch = Patch(
            file_path=file_path,
            original_content=original_content,
            patched_content=patched_content,
            description=description,
        )
        
        return await self._patcher.apply(patch)
    
    async def apply_patches(self, patches: List[Patch]) -> List[PatchResult]:
        """Apply multiple code patches.
        
        Args:
            patches: List of patches to apply
            
        Returns:
            List of patch results
        """
        return await self._patcher.apply_multiple(patches)
    
    async def execute_with_retry(
        self,
        operation: Callable[..., Any],
        *args: Any,
        retry_transient_only: bool = True,
        **kwargs: Any,
    ) -> RetryResult:
        """Execute an operation with retry logic.
        
        Args:
            operation: Async function to execute
            *args: Positional arguments
            retry_transient_only: Only retry transient errors
            **kwargs: Keyword arguments
            
        Returns:
            RetryResult with success status
        """
        retry_condition = is_transient_error if retry_transient_only else None
        
        return await self._retry.execute(
            operation,
            *args,
            retry_condition=retry_condition,
            **kwargs,
        )
    
    async def validate_fix(
        self,
        validation_fn: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> bool:
        """Validate a fix by running a validation function.
        
        Args:
            validation_fn: Async validation function
            *args: Positional arguments
            **kwargs: Keyword arguments
            
        Returns:
            True if validation passes
        """
        try:
            result = await validation_fn(*args, **kwargs)
            return bool(result)
        except Exception as e:
            self._logger.error("Validation failed", error=str(e))
            return False
    
    async def inject_script(self, script: str) -> Dict[str, Any]:
        """Inject and execute a JavaScript script.
        
        Args:
            script: JavaScript code to execute
            
        Returns:
            Result dict with 'success' and 'result' or 'error'
        """
        if not self._injector:
            return {"success": False, "error": "No injector available"}
        
        return await self._injector.inject_script(script)
    
    async def get_element_info(self, selector: str) -> Optional[Dict[str, Any]]:
        """Get information about an element.
        
        Args:
            selector: CSS selector
            
        Returns:
            Element info or None
        """
        if not self._injector:
            return None
        
        return await self._injector.get_element_info(selector)
    
    async def rollback_last_patch(self) -> bool:
        """Rollback the last applied patch.
        
        Returns:
            True if rollback succeeded
        """
        patches = self._patcher.get_applied_patches()
        if patches:
            return await self._patcher.rollback(patches[-1])
        return False
    
    async def rollback_all_patches(self) -> List[bool]:
        """Rollback all applied patches in reverse order.
        
        Returns:
            List of rollback results
        """
        return await self._patcher.rollback_all()
    
    async def clear_selector_overrides(self) -> bool:
        """Clear all runtime selector overrides.
        
        Returns:
            True if cleared successfully
        """
        if not self._injector:
            return False
        
        return await self._injector.clear_overrides()
    
    def get_applied_patches(self) -> List[PatchResult]:
        """Get all applied patches.
        
        Returns:
            List of patch results
        """
        return self._patcher.get_applied_patches()
    
    def get_active_overrides(self) -> Dict[str, str]:
        """Get active selector overrides.
        
        Returns:
            Dict mapping original to new selectors
        """
        if not self._injector:
            return {}
        
        return self._injector.get_active_overrides()
    
    async def apply_patch(self, patch: Patch) -> PatchResult:
        """Apply a single patch (convenience wrapper).
        
        Args:
            patch: Patch to apply
            
        Returns:
            PatchResult
        """
        return await self._patcher.apply(patch)
    
    async def apply_fix(
        self,
        file_path: str,
        original_content: str,
        fixed_content: str,
        description: str = "",
        selector_override: Optional[Tuple[str, str]] = None,
        validation_fn: Optional[Callable[[], bool]] = None,
    ) -> FixResult:
        """Apply a fix with optional selector override and validation.
        
        Args:
            file_path: Path to file to patch
            original_content: Content to replace
            fixed_content: New content
            description: Patch description
            selector_override: Optional tuple of (original, new) selectors
            validation_fn: Optional async validation function
            
        Returns:
            FixResult with success status
        """
        # Create and apply patch
        patch = Patch(
            file_path=file_path,
            original_content=original_content,
            patched_content=fixed_content,
            description=description,
        )
        
        patch_result = await self._patcher.apply(patch)
        
        if not patch_result.success:
            return FixResult(
                success=False,
                patch_result=patch_result,
                error=patch_result.error,
            )
        
        # Apply selector override if provided
        if selector_override and self._injector:
            await self._injector.inject_selector_override(
                selector_override[0],
                selector_override[1],
            )
        
        # Run validation if provided
        if validation_fn:
            try:
                is_valid = await validation_fn()
                if not is_valid:
                    return FixResult(
                        success=False,
                        patch_result=patch_result,
                        error="Validation failed",
                        validated=False,
                    )
            except Exception as e:
                return FixResult(
                    success=False,
                    patch_result=patch_result,
                    error=f"Validation error: {e}",
                    validated=False,
                )
        
        return FixResult(
            success=True,
            patch_result=patch_result,
            validated=validation_fn is not None,
        )
    
    async def rollback_last_fix(self) -> bool:
        """Rollback the last applied fix.
        
        Returns:
            True if rollback succeeded
        """
        patches = self._patcher.get_applied_patches()
        if not patches:
            return False
        return await self._patcher.rollback(patches[-1])
    
    async def execute_script(self, script: str) -> Dict[str, Any]:
        """Execute a JavaScript script at runtime.
        
        Args:
            script: JavaScript code to execute
            
        Returns:
            Result dict
        """
        if not self._injector:
            return {"success": False, "error": "No injector available"}
        return await self._injector.inject_script(script)
    
    async def inject_selector_override(self, original: str, new: str) -> bool:
        """Inject a selector override at runtime.
        
        Args:
            original: Original selector
            new: New selector
            
        Returns:
            True if successful
        """
        if not self._injector:
            return False
        return await self._injector.inject_selector_override(original, new)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about applied patches and overrides.
        
        Returns:
            Dict with stats
        """
        patches = self._patcher.get_applied_patches()
        successful = sum(1 for p in patches if p.success)
        failed = sum(1 for p in patches if not p.success)
        
        return {
            "total_patches": len(patches),
            "successful_patches": successful,
            "failed_patches": failed,
            "active_overrides": len(self.get_active_overrides()),
        }
    
    @property
    def patch_applier(self) -> PatchApplier:
        """Access the patch applier component (alias for patcher).
        
        Returns:
            PatchApplier instance
        """
        return self._patcher
    
    @property
    def patcher(self) -> PatchApplier:
        """Access the patch applier component.
        
        Returns:
            PatchApplier instance
        """
        return self._patcher
    
    @property
    def injector(self) -> Optional[RuntimeInjector]:
        """Access the runtime injector component.
        
        Returns:
            RuntimeInjector instance or None
        """
        return self._injector
    
    @property
    def retry_manager(self) -> RetryManager:
        """Access the retry manager component.
        
        Returns:
            RetryManager instance
        """
        return self._retry
