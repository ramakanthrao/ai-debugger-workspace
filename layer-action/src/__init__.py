"""Action Layer package for AI Debugger.

The Action Layer provides execution and patching capabilities
for applying fixes and managing runtime injection.
"""

from .action_layer import ActionLayer, FixResult
from .patch_applier import PatchApplier, Patch, PatchResult
from .runtime_injector import RuntimeInjector, CDPSession, Page
from .retry_manager import RetryManager, RetryConfig, RetryResult, RetryError, is_transient_error

__version__ = "0.1.0"

__all__ = [
    # Main class
    "ActionLayer",
    "FixResult",
    # Patch applier
    "PatchApplier",
    "Patch",
    "PatchResult",
    # Runtime injector
    "RuntimeInjector",
    "CDPSession",
    "Page",
    # Retry manager
    "RetryManager",
    "RetryConfig",
    "RetryResult",
    "RetryError",
    "is_transient_error",
]
