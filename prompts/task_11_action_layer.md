# Task 11: Action Layer (Execution & Patching)

> **Objective**: Create the Action Layer for applying fixes and patches.
> **Dependencies**: Task 5 (mcp-browser-server), Task 6 (mcp-filesystem-server)
> **Project Folder**: `layer-action/`
> **Estimated Time**: 40 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 5 (Browser CDP MCP) completed and verified
- [ ] Task 6 (Filesystem MCP) completed and verified
- [ ] `layer-action/` folder exists in workspace

### Sub-Tasks
- [ ] **11.1**: Create action layer interface (`action_layer.py`)
- [ ] **11.2**: Implement patch applier (`patch_applier.py`)
- [ ] **11.3**: Implement runtime injector (`runtime_injector.py`)
- [ ] **11.4**: Implement retry manager (`retry_manager.py`)
- [ ] **11.5**: Add Playwright action wrappers
- [ ] **11.6**: Add Git operations integration

### Verification
- [ ] Can apply code patches to files
- [ ] Patches are validated before application
- [ ] Backups are created before patching
- [ ] Runtime injection works for selector fixes
- [ ] Retry manager handles transient failures
- [ ] Unit tests pass

### Completion Checklist
- [ ] All action executors implemented
- [ ] Patch validation working
- [ ] Backup/restore functionality tested
- [ ] Tests written and passing
- [ ] README.md with usage examples

---

## 🎯 TASK DESCRIPTION

Create the Action Layer that:
1. Applies code patches to files
2. Injects selector fixes at runtime
3. Executes Playwright commands
4. Manages retry logic
5. Validates fixes after application

---

## 📁 PROJECT STRUCTURE

```
layer-action/
├── src/
│   └── layer_action/
│       ├── __init__.py
│       ├── action_layer.py
│       ├── patch_applier.py
│       ├── runtime_injector.py
│       └── retry_manager.py
├── tests/
│   ├── __init__.py
│   ├── test_action_layer.py
│   └── test_patch_applier.py
├── config/
│   └── action.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/action.yaml`

```yaml
action:
  patching:
    backup_original: true
    backup_dir: "./.fix-backups"
    validate_syntax: true
  
  injection:
    timeout_ms: 5000
    retry_on_failure: true
  
  retry:
    max_attempts: 3
    backoff_base_ms: 1000
    backoff_multiplier: 2
```

### `src/patch_applier.py`

```python
"""
Patch Applier.

Applies code patches to files with backup and validation.
"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import difflib
import shutil
import structlog

logger = structlog.get_logger()


@dataclass
class Patch:
    """A code patch."""
    file_path: str
    original_content: str
    patched_content: str
    description: str
    line_start: Optional[int] = None
    line_end: Optional[int] = None


@dataclass
class PatchResult:
    """Result of patch application."""
    success: bool
    file_path: str
    backup_path: Optional[str] = None
    error: Optional[str] = None
    diff: Optional[str] = None


class PatchApplier:
    """
    Applies patches to source files.
    
    Features:
    - Automatic backup before patching
    - Syntax validation (optional)
    - Rollback support
    - Diff generation
    """
    
    def __init__(
        self,
        backup_dir: str = "./.fix-backups",
        backup_enabled: bool = True,
        validate_syntax: bool = True,
    ):
        self._backup_dir = Path(backup_dir)
        self._backup_enabled = backup_enabled
        self._validate_syntax = validate_syntax
        self._applied_patches: List[PatchResult] = []
    
    async def apply(self, patch: Patch) -> PatchResult:
        """
        Apply a patch to a file.
        
        Args:
            patch: The patch to apply
        
        Returns:
            Result of the patch application
        """
        file_path = Path(patch.file_path)
        
        try:
            # Validate file exists
            if not file_path.exists():
                return PatchResult(
                    success=False,
                    file_path=str(file_path),
                    error=f"File not found: {file_path}",
                )
            
            # Read current content
            current_content = file_path.read_text()
            
            # Verify original content matches (if specified)
            if patch.original_content and patch.original_content not in current_content:
                return PatchResult(
                    success=False,
                    file_path=str(file_path),
                    error="Original content not found in file",
                )
            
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
                    return PatchResult(
                        success=False,
                        file_path=str(file_path),
                        error=f"Syntax validation failed: {error}",
                    )
            
            # Write patched content
            file_path.write_text(new_content)
            
            # Generate diff
            diff = self._generate_diff(current_content, new_content, str(file_path))
            
            result = PatchResult(
                success=True,
                file_path=str(file_path),
                backup_path=backup_path,
                diff=diff,
            )
            
            self._applied_patches.append(result)
            logger.info(f"Applied patch to {file_path}")
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to apply patch: {e}")
            return PatchResult(
                success=False,
                file_path=str(file_path),
                error=str(e),
            )
    
    async def _create_backup(self, file_path: Path, content: str) -> str:
        """Create a backup of the file."""
        self._backup_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        backup_name = f"{file_path.stem}_{timestamp}{file_path.suffix}"
        backup_path = self._backup_dir / backup_name
        
        backup_path.write_text(content)
        logger.info(f"Created backup: {backup_path}")
        
        return str(backup_path)
    
    async def _validate(self, content: str, file_extension: str) -> tuple:
        """Validate syntax of patched content."""
        if file_extension in [".js", ".ts", ".mjs"]:
            # Basic JavaScript/TypeScript validation
            try:
                # Check for basic syntax issues
                brackets = {"(": ")", "[": "]", "{": "}"}
                stack = []
                for char in content:
                    if char in brackets:
                        stack.append(brackets[char])
                    elif char in brackets.values():
                        if not stack or stack.pop() != char:
                            return False, "Mismatched brackets"
                if stack:
                    return False, "Unclosed brackets"
                return True, None
            except Exception as e:
                return False, str(e)
        
        # No validation for other file types
        return True, None
    
    def _generate_diff(self, original: str, patched: str, file_path: str) -> str:
        """Generate unified diff."""
        diff_lines = difflib.unified_diff(
            original.splitlines(keepends=True),
            patched.splitlines(keepends=True),
            fromfile=f"a/{file_path}",
            tofile=f"b/{file_path}",
        )
        return "".join(diff_lines)
    
    async def rollback(self, result: PatchResult) -> bool:
        """Rollback a patch using its backup."""
        if not result.backup_path:
            logger.error("No backup available for rollback")
            return False
        
        try:
            backup_path = Path(result.backup_path)
            target_path = Path(result.file_path)
            
            if backup_path.exists():
                shutil.copy2(backup_path, target_path)
                logger.info(f"Rolled back: {target_path}")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Rollback failed: {e}")
            return False
    
    def get_applied_patches(self) -> List[PatchResult]:
        """Get list of applied patches."""
        return self._applied_patches.copy()
```

### `src/runtime_injector.py`

```python
"""
Runtime Injector.

Injects fixes at runtime via CDP.
"""

from typing import Any, Dict, Optional
import structlog

logger = structlog.get_logger()


class RuntimeInjector:
    """
    Injects fixes at runtime via CDP.
    
    Used for:
    - Selector substitution
    - Script injection
    - Variable modification
    """
    
    def __init__(self, cdp_session, page=None):
        """
        Initialize injector.
        
        Args:
            cdp_session: CDP session for injection
            page: Playwright page object
        """
        self._cdp = cdp_session
        self._page = page
    
    async def inject_selector_override(
        self,
        original_selector: str,
        new_selector: str,
    ) -> bool:
        """
        Override a selector at runtime.
        
        Intercepts locator calls and substitutes the selector.
        """
        script = f"""
        (function() {{
            const originalQuerySelector = document.querySelector.bind(document);
            document.querySelector = function(selector) {{
                if (selector === '{original_selector}') {{
                    console.log('[AI-Debug] Selector override: {original_selector} -> {new_selector}');
                    selector = '{new_selector}';
                }}
                return originalQuerySelector(selector);
            }};
            
            const originalQuerySelectorAll = document.querySelectorAll.bind(document);
            document.querySelectorAll = function(selector) {{
                if (selector === '{original_selector}') {{
                    console.log('[AI-Debug] Selector override: {original_selector} -> {new_selector}');
                    selector = '{new_selector}';
                }}
                return originalQuerySelectorAll(selector);
            }};
        }})();
        """
        
        try:
            await self._cdp.send("Runtime.evaluate", {
                "expression": script,
                "returnByValue": True,
            })
            logger.info(f"Injected selector override: {original_selector} -> {new_selector}")
            return True
        except Exception as e:
            logger.error(f"Failed to inject selector override: {e}")
            return False
    
    async def inject_script(self, script: str) -> Dict[str, Any]:
        """
        Inject and execute a script.
        
        Args:
            script: JavaScript to execute
        
        Returns:
            Script execution result
        """
        try:
            result = await self._cdp.send("Runtime.evaluate", {
                "expression": script,
                "returnByValue": True,
                "awaitPromise": True,
            })
            return {
                "success": True,
                "result": result.get("result", {}).get("value"),
            }
        except Exception as e:
            logger.error(f"Script injection failed: {e}")
            return {"success": False, "error": str(e)}
    
    async def modify_variable(
        self,
        variable_name: str,
        new_value: Any,
        scope: str = "window",
    ) -> bool:
        """
        Modify a variable at runtime.
        
        Args:
            variable_name: Name of the variable
            new_value: New value to set
            scope: Scope (window, local, etc.)
        """
        import json
        
        value_str = json.dumps(new_value)
        script = f"{scope}.{variable_name} = {value_str};"
        
        result = await self.inject_script(script)
        return result.get("success", False)
    
    async def wait_for_selector(
        self,
        selector: str,
        timeout_ms: int = 5000,
    ) -> bool:
        """
        Wait for a selector to appear.
        
        Uses CDP to poll for element.
        """
        if self._page:
            try:
                await self._page.wait_for_selector(selector, timeout=timeout_ms)
                return True
            except Exception:
                return False
        
        # Fallback to CDP polling
        script = f"""
        new Promise((resolve) => {{
            const check = () => {{
                if (document.querySelector('{selector}')) {{
                    resolve(true);
                }} else {{
                    setTimeout(check, 100);
                }}
            }};
            check();
            setTimeout(() => resolve(false), {timeout_ms});
        }})
        """
        
        result = await self.inject_script(script)
        return result.get("result", False)
```

### `src/retry_manager.py`

```python
"""
Retry Manager.

Manages retry logic with backoff.
"""

from dataclasses import dataclass
from typing import Any, Callable, Optional, TypeVar
import asyncio
import structlog

logger = structlog.get_logger()

T = TypeVar("T")


@dataclass
class RetryConfig:
    """Retry configuration."""
    max_attempts: int = 3
    backoff_base_ms: int = 1000
    backoff_multiplier: float = 2.0
    max_backoff_ms: int = 30000


@dataclass
class RetryResult:
    """Result of retry operation."""
    success: bool
    result: Any = None
    attempts: int = 0
    errors: list = None
    
    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class RetryManager:
    """
    Manages retry logic with exponential backoff.
    
    Supports:
    - Configurable max attempts
    - Exponential backoff
    - Error collection
    - Custom retry conditions
    """
    
    def __init__(self, config: Optional[RetryConfig] = None):
        self._config = config or RetryConfig()
    
    async def execute(
        self,
        operation: Callable,
        *args,
        retry_condition: Optional[Callable[[Exception], bool]] = None,
        **kwargs,
    ) -> RetryResult:
        """
        Execute an operation with retry.
        
        Args:
            operation: Async function to execute
            retry_condition: Function that returns True if should retry
            *args, **kwargs: Arguments for the operation
        
        Returns:
            RetryResult with success status and result
        """
        errors = []
        
        for attempt in range(1, self._config.max_attempts + 1):
            try:
                result = await operation(*args, **kwargs)
                logger.info(f"Operation succeeded on attempt {attempt}")
                return RetryResult(
                    success=True,
                    result=result,
                    attempts=attempt,
                    errors=errors,
                )
                
            except Exception as e:
                errors.append({
                    "attempt": attempt,
                    "error": str(e),
                    "type": type(e).__name__,
                })
                
                logger.warning(f"Attempt {attempt} failed: {e}")
                
                # Check if should retry
                if retry_condition and not retry_condition(e):
                    logger.info("Retry condition not met, stopping")
                    break
                
                if attempt < self._config.max_attempts:
                    delay = self._calculate_backoff(attempt)
                    logger.info(f"Retrying in {delay}ms...")
                    await asyncio.sleep(delay / 1000)
        
        return RetryResult(
            success=False,
            attempts=len(errors),
            errors=errors,
        )
    
    def _calculate_backoff(self, attempt: int) -> int:
        """Calculate backoff delay."""
        delay = self._config.backoff_base_ms * (self._config.backoff_multiplier ** (attempt - 1))
        return min(int(delay), self._config.max_backoff_ms)
```

### `src/action_layer.py`

```python
"""
Action Layer.

Central component for applying fixes and actions.
"""

from typing import Any, Callable, Dict, List, Optional
import structlog

from .patch_applier import PatchApplier, Patch, PatchResult
from .runtime_injector import RuntimeInjector
from .retry_manager import RetryManager, RetryConfig, RetryResult

logger = structlog.get_logger()


class ActionLayer:
    """
    Action Layer - Execution and patching component.
    
    Coordinates:
    - File patching
    - Runtime injection
    - Retry management
    - Fix validation
    
    Usage:
        action = ActionLayer(cdp_session, page)
        result = await action.apply_selector_fix(original, fixed)
        await action.apply_code_patch(patch)
    """
    
    def __init__(
        self,
        cdp_session=None,
        page=None,
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize Action Layer.
        
        Args:
            cdp_session: CDP session for runtime injection
            page: Playwright page for validation
            config: Configuration options
        """
        self._config = config or {}
        
        # Initialize components
        self._patcher = PatchApplier(
            backup_dir=self._config.get("patching", {}).get("backup_dir", "./.fix-backups"),
            backup_enabled=self._config.get("patching", {}).get("backup_original", True),
            validate_syntax=self._config.get("patching", {}).get("validate_syntax", True),
        )
        
        self._injector = RuntimeInjector(cdp_session, page) if cdp_session else None
        
        self._retry = RetryManager(RetryConfig(
            max_attempts=self._config.get("retry", {}).get("max_attempts", 3),
            backoff_base_ms=self._config.get("retry", {}).get("backoff_base_ms", 1000),
            backoff_multiplier=self._config.get("retry", {}).get("backoff_multiplier", 2.0),
        ))
        
        self._page = page
    
    async def apply_selector_fix(
        self,
        original_selector: str,
        fixed_selector: str,
        validate: bool = True,
    ) -> Dict[str, Any]:
        """
        Apply a selector fix at runtime.
        
        Args:
            original_selector: Original failing selector
            fixed_selector: New selector to use
            validate: Whether to validate the fix works
        
        Returns:
            Result with success status
        """
        if not self._injector:
            return {"success": False, "error": "No CDP session available"}
        
        # Inject the fix
        injected = await self._injector.inject_selector_override(
            original_selector,
            fixed_selector,
        )
        
        if not injected:
            return {"success": False, "error": "Injection failed"}
        
        # Validate if requested
        if validate and self._page:
            found = await self._injector.wait_for_selector(
                fixed_selector,
                timeout_ms=self._config.get("injection", {}).get("timeout_ms", 5000),
            )
            if not found:
                return {
                    "success": False,
                    "error": f"Selector not found after fix: {fixed_selector}",
                }
        
        return {
            "success": True,
            "original": original_selector,
            "fixed": fixed_selector,
        }
    
    async def apply_code_patch(
        self,
        file_path: str,
        original_content: str,
        patched_content: str,
        description: str = "",
    ) -> PatchResult:
        """
        Apply a code patch to a file.
        
        Args:
            file_path: Path to the file
            original_content: Content to replace
            patched_content: New content
            description: Patch description
        
        Returns:
            PatchResult
        """
        patch = Patch(
            file_path=file_path,
            original_content=original_content,
            patched_content=patched_content,
            description=description,
        )
        
        return await self._patcher.apply(patch)
    
    async def execute_with_retry(
        self,
        operation: Callable,
        *args,
        **kwargs,
    ) -> RetryResult:
        """
        Execute an operation with retry logic.
        
        Args:
            operation: Async function to execute
            *args, **kwargs: Arguments
        
        Returns:
            RetryResult
        """
        return await self._retry.execute(operation, *args, **kwargs)
    
    async def validate_fix(
        self,
        validation_fn: Callable,
        *args,
        **kwargs,
    ) -> bool:
        """
        Validate a fix by running a validation function.
        
        Args:
            validation_fn: Async validation function
            *args, **kwargs: Arguments
        
        Returns:
            True if validation passes
        """
        try:
            result = await validation_fn(*args, **kwargs)
            return bool(result)
        except Exception as e:
            logger.error(f"Validation failed: {e}")
            return False
    
    async def rollback_last_patch(self) -> bool:
        """Rollback the last applied patch."""
        patches = self._patcher.get_applied_patches()
        if patches:
            return await self._patcher.rollback(patches[-1])
        return False
    
    def get_applied_patches(self) -> List[PatchResult]:
        """Get all applied patches."""
        return self._patcher.get_applied_patches()
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `config/action.yaml` created
- [ ] `src/patch_applier.py` with backup and validation
- [ ] `src/runtime_injector.py` with CDP injection
- [ ] `src/retry_manager.py` with exponential backoff
- [ ] `src/action_layer.py` integration
- [ ] Tests passing
- [ ] Can apply patches and inject fixes

---

## 🔍 VERIFICATION

```bash
cd action-layer
pip install -e .
pytest tests/ -v
python -c "from action_layer import ActionLayer; print('OK')"
```

---

**Next Task**: `task_12_test_runner.md`
