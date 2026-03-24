"""Retry Manager.

Manages retry logic with exponential backoff.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass, field
from typing import Any, Callable, List, Optional, TypeVar
import structlog

logger = structlog.get_logger(__name__)

T = TypeVar("T")


@dataclass
class RetryConfig:
    """Configuration for retry behavior.
    
    Attributes:
        max_attempts: Maximum number of retry attempts
        backoff_base_ms: Base delay in milliseconds
        backoff_multiplier: Multiplier for exponential backoff
        max_backoff_ms: Maximum backoff delay
        jitter: Whether to add random jitter to delays
    """
    max_attempts: int = 3
    backoff_base_ms: int = 1000
    backoff_multiplier: float = 2.0
    max_backoff_ms: int = 30000
    jitter: bool = False


@dataclass
class RetryError:
    """Information about a retry error.
    
    Attributes:
        attempt: Attempt number when error occurred
        error: Error message
        error_type: Type name of the exception
    """
    attempt: int
    error: str
    error_type: str


@dataclass
class RetryResult:
    """Result of a retry operation.
    
    Attributes:
        success: Whether the operation succeeded
        result: Result value if successful
        attempts: Number of attempts made
        errors: List of errors from failed attempts
        total_time_ms: Total time spent in milliseconds
    """
    success: bool
    result: Any = None
    attempts: int = 0
    errors: List[RetryError] = field(default_factory=list)
    total_time_ms: float = 0.0
    
    @property
    def last_error(self) -> Optional[str]:
        """Get the last error message.
        
        Returns:
            Last error message or None
        """
        if self.errors:
            return self.errors[-1].error
        return None


class RetryManager:
    """Manages retry logic with exponential backoff.
    
    Supports:
    - Configurable max attempts
    - Exponential backoff with optional jitter
    - Custom retry conditions
    - Error collection and tracking
    
    Example:
        ```python
        retry = RetryManager(RetryConfig(max_attempts=5))
        
        async def flaky_operation():
            # May fail sometimes
            return await make_request()
        
        result = await retry.execute(flaky_operation)
        if result.success:
            print(f"Succeeded after {result.attempts} attempts")
        else:
            print(f"Failed: {result.last_error}")
        ```
    """
    
    def __init__(self, config: Optional[RetryConfig] = None) -> None:
        """Initialize RetryManager.
        
        Args:
            config: Retry configuration
        """
        self._config = config or RetryConfig()
        self._logger = structlog.get_logger(__name__)
    
    async def execute(
        self,
        operation: Callable[..., Any],
        *args: Any,
        retry_condition: Optional[Callable[[Exception], bool]] = None,
        on_retry: Optional[Callable[[int, Exception], None]] = None,
        **kwargs: Any,
    ) -> RetryResult:
        """Execute an operation with retry.
        
        Args:
            operation: Async function to execute
            *args: Positional arguments for operation
            retry_condition: Function that returns True if should retry
            on_retry: Callback called before each retry
            **kwargs: Keyword arguments for operation
            
        Returns:
            RetryResult with success status and result
        """
        errors: List[RetryError] = []
        start_time = asyncio.get_event_loop().time()
        
        for attempt in range(1, self._config.max_attempts + 1):
            try:
                result = await operation(*args, **kwargs)
                
                elapsed = (asyncio.get_event_loop().time() - start_time) * 1000
                
                self._logger.info(
                    "Operation succeeded",
                    attempt=attempt,
                    elapsed_ms=elapsed,
                )
                
                return RetryResult(
                    success=True,
                    result=result,
                    attempts=attempt,
                    errors=errors,
                    total_time_ms=elapsed,
                )
                
            except Exception as e:
                error = RetryError(
                    attempt=attempt,
                    error=str(e),
                    error_type=type(e).__name__,
                )
                errors.append(error)
                
                self._logger.warning(
                    "Attempt failed",
                    attempt=attempt,
                    error=str(e),
                    error_type=type(e).__name__,
                )
                
                # Check if should retry
                if retry_condition and not retry_condition(e):
                    self._logger.info("Retry condition not met, stopping")
                    break
                
                # If not last attempt, wait and retry
                if attempt < self._config.max_attempts:
                    delay = self._calculate_backoff(attempt)
                    
                    # Call retry callback if provided
                    if on_retry:
                        try:
                            on_retry(attempt, e)
                        except Exception:
                            pass
                    
                    self._logger.info(f"Retrying in {delay}ms...")
                    await asyncio.sleep(delay / 1000)
        
        elapsed = (asyncio.get_event_loop().time() - start_time) * 1000
        
        return RetryResult(
            success=False,
            attempts=len(errors),
            errors=errors,
            total_time_ms=elapsed,
        )
    
    async def execute_with_fallback(
        self,
        operation: Callable[..., Any],
        fallback: Callable[..., Any],
        *args: Any,
        **kwargs: Any,
    ) -> RetryResult:
        """Execute with retry, falling back to another operation if all retries fail.
        
        Args:
            operation: Primary async function to execute
            fallback: Fallback async function
            *args: Arguments for both operations
            **kwargs: Keyword arguments for both operations
            
        Returns:
            RetryResult from primary or fallback
        """
        result = await self.execute(operation, *args, **kwargs)
        
        if result.success:
            return result
        
        self._logger.info("Primary operation failed, trying fallback")
        
        try:
            fallback_result = await fallback(*args, **kwargs)
            return RetryResult(
                success=True,
                result=fallback_result,
                attempts=result.attempts + 1,
                errors=result.errors,
                total_time_ms=result.total_time_ms,
            )
        except Exception as e:
            result.errors.append(RetryError(
                attempt=result.attempts + 1,
                error=str(e),
                error_type=type(e).__name__,
            ))
            return result
    
    def _calculate_backoff(self, attempt: int) -> int:
        """Calculate backoff delay for an attempt.
        
        Args:
            attempt: Current attempt number
            
        Returns:
            Delay in milliseconds
        """
        delay = self._config.backoff_base_ms * (
            self._config.backoff_multiplier ** (attempt - 1)
        )
        
        # Apply max cap
        delay = min(delay, self._config.max_backoff_ms)
        
        # Add jitter if enabled
        if self._config.jitter:
            import random
            jitter = random.uniform(0.8, 1.2)
            delay = delay * jitter
        
        return int(delay)
    
    @property
    def config(self) -> RetryConfig:
        """Get current retry configuration.
        
        Returns:
            RetryConfig instance
        """
        return self._config
    
    def with_config(self, **kwargs: Any) -> "RetryManager":
        """Create a new RetryManager with modified config.
        
        Args:
            **kwargs: Config overrides
            
        Returns:
            New RetryManager instance
        """
        current = {
            "max_attempts": self._config.max_attempts,
            "backoff_base_ms": self._config.backoff_base_ms,
            "backoff_multiplier": self._config.backoff_multiplier,
            "max_backoff_ms": self._config.max_backoff_ms,
            "jitter": self._config.jitter,
        }
        current.update(kwargs)
        return RetryManager(RetryConfig(**current))


def is_transient_error(error: Exception) -> bool:
    """Check if an error is transient and worth retrying.
    
    Args:
        error: The exception to check
        
    Returns:
        True if the error is transient
    """
    transient_types = (
        "TimeoutError",
        "ConnectionError",
        "ConnectionRefusedError",
        "ConnectionResetError",
        "BrokenPipeError",
    )
    
    error_type = type(error).__name__
    
    # Check type name
    if error_type in transient_types:
        return True
    
    # Check error message for common transient patterns
    error_msg = str(error).lower()
    transient_patterns = [
        "timeout",
        "connection refused",
        "connection reset",
        "temporarily unavailable",
        "try again",
        "rate limit",
        "too many requests",
    ]
    
    return any(pattern in error_msg for pattern in transient_patterns)
