"""Tests for retry manager."""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock

from src.retry_manager import (
    RetryManager,
    RetryConfig,
    RetryResult,
    RetryError,
    is_transient_error,
)


class TestRetryConfig:
    """Tests for RetryConfig dataclass."""
    
    def test_defaults(self):
        """Test default config values."""
        config = RetryConfig()
        
        assert config.max_attempts == 3
        assert config.backoff_base_ms == 1000
        assert config.backoff_multiplier == 2.0
        assert config.max_backoff_ms == 30000
        assert config.jitter is False
    
    def test_custom_values(self):
        """Test custom config values."""
        config = RetryConfig(
            max_attempts=5,
            backoff_base_ms=500,
            backoff_multiplier=1.5,
            jitter=True,
        )
        
        assert config.max_attempts == 5
        assert config.backoff_base_ms == 500
        assert config.jitter is True


class TestRetryResult:
    """Tests for RetryResult dataclass."""
    
    def test_success_result(self):
        """Test successful result."""
        result = RetryResult(
            success=True,
            result="data",
            attempts=1,
        )
        
        assert result.success is True
        assert result.result == "data"
        assert result.last_error is None
    
    def test_failure_result(self):
        """Test failed result."""
        result = RetryResult(
            success=False,
            attempts=3,
            errors=[
                RetryError(1, "Error 1", "ValueError"),
                RetryError(2, "Error 2", "RuntimeError"),
            ],
        )
        
        assert result.success is False
        assert result.last_error == "Error 2"
    
    def test_empty_errors(self):
        """Test last_error with no errors."""
        result = RetryResult(success=True, attempts=1)
        assert result.last_error is None


class TestRetryManager:
    """Tests for RetryManager class."""
    
    @pytest.fixture
    def manager(self):
        """Create retry manager with fast backoff for testing."""
        return RetryManager(RetryConfig(
            max_attempts=3,
            backoff_base_ms=10,  # Fast for testing
            backoff_multiplier=2.0,
        ))
    
    @pytest.mark.asyncio
    async def test_execute_success_first_try(self, manager):
        """Test operation succeeds on first try."""
        operation = AsyncMock(return_value="result")
        
        result = await manager.execute(operation)
        
        assert result.success is True
        assert result.result == "result"
        assert result.attempts == 1
        assert len(result.errors) == 0
        operation.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_execute_success_after_retries(self, manager):
        """Test operation succeeds after retries."""
        call_count = 0
        
        async def flaky_operation():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise ValueError("Temporary failure")
            return "success"
        
        result = await manager.execute(flaky_operation)
        
        assert result.success is True
        assert result.result == "success"
        assert result.attempts == 3
        assert len(result.errors) == 2
    
    @pytest.mark.asyncio
    async def test_execute_all_retries_fail(self, manager):
        """Test all retries fail."""
        operation = AsyncMock(side_effect=ValueError("Always fails"))
        
        result = await manager.execute(operation)
        
        assert result.success is False
        assert result.result is None
        assert result.attempts == 3
        assert len(result.errors) == 3
        assert operation.call_count == 3
    
    @pytest.mark.asyncio
    async def test_execute_with_retry_condition(self, manager):
        """Test retry condition stops retries."""
        operation = AsyncMock(side_effect=ValueError("Not retryable"))
        
        # Only retry RuntimeError
        def should_retry(e):
            return isinstance(e, RuntimeError)
        
        result = await manager.execute(operation, retry_condition=should_retry)
        
        assert result.success is False
        assert result.attempts == 1  # Stopped after first try
    
    @pytest.mark.asyncio
    async def test_execute_with_args(self, manager):
        """Test operation with arguments."""
        async def operation(a, b, c=None):
            return f"{a}-{b}-{c}"
        
        result = await manager.execute(operation, "x", "y", c="z")
        
        assert result.success is True
        assert result.result == "x-y-z"
    
    @pytest.mark.asyncio
    async def test_execute_with_on_retry_callback(self, manager):
        """Test on_retry callback."""
        call_count = 0
        retry_info = []
        
        async def flaky_operation():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise ValueError("Fail once")
            return "ok"
        
        def on_retry(attempt, error):
            retry_info.append((attempt, str(error)))
        
        result = await manager.execute(flaky_operation, on_retry=on_retry)
        
        assert result.success is True
        assert len(retry_info) == 1
        assert retry_info[0][0] == 1
        assert "Fail once" in retry_info[0][1]
    
    @pytest.mark.asyncio
    async def test_execute_with_fallback(self, manager):
        """Test execute with fallback operation."""
        primary = AsyncMock(side_effect=ValueError("Primary fails"))
        fallback = AsyncMock(return_value="fallback result")
        
        result = await manager.execute_with_fallback(primary, fallback)
        
        assert result.success is True
        assert result.result == "fallback result"
        assert result.attempts == 4  # 3 primary + 1 fallback
    
    @pytest.mark.asyncio
    async def test_execute_with_fallback_both_fail(self, manager):
        """Test both primary and fallback fail."""
        primary = AsyncMock(side_effect=ValueError("Primary fails"))
        fallback = AsyncMock(side_effect=RuntimeError("Fallback fails"))
        
        result = await manager.execute_with_fallback(primary, fallback)
        
        assert result.success is False
        assert len(result.errors) == 4  # 3 primary + 1 fallback
    
    def test_calculate_backoff(self, manager):
        """Test backoff calculation."""
        # Attempt 1: 10 * 2^0 = 10ms
        assert manager._calculate_backoff(1) == 10
        
        # Attempt 2: 10 * 2^1 = 20ms
        assert manager._calculate_backoff(2) == 20
        
        # Attempt 3: 10 * 2^2 = 40ms
        assert manager._calculate_backoff(3) == 40
    
    def test_calculate_backoff_max_cap(self):
        """Test backoff is capped at max."""
        manager = RetryManager(RetryConfig(
            backoff_base_ms=10000,
            backoff_multiplier=10,
            max_backoff_ms=5000,
        ))
        
        # Would be 10000 * 10 = 100000, but capped at 5000
        assert manager._calculate_backoff(2) == 5000
    
    def test_with_config(self, manager):
        """Test creating new manager with modified config."""
        new_manager = manager.with_config(max_attempts=10)
        
        assert new_manager.config.max_attempts == 10
        assert new_manager.config.backoff_base_ms == 10  # Preserved
        
        # Original unchanged
        assert manager.config.max_attempts == 3
    
    @pytest.mark.asyncio
    async def test_total_time_tracked(self, manager):
        """Test that total time is tracked."""
        operation = AsyncMock(return_value="ok")
        
        result = await manager.execute(operation)
        
        assert result.total_time_ms >= 0


class TestIsTransientError:
    """Tests for is_transient_error function."""
    
    def test_timeout_error(self):
        """Test timeout error is transient."""
        # Create a custom TimeoutError
        class TimeoutError(Exception):
            pass
        
        error = TimeoutError("Timeout")
        # The function checks the type name
        assert is_transient_error(error)
    
    def test_connection_error_message(self):
        """Test connection error message is transient."""
        error = Exception("Connection refused by server")
        assert is_transient_error(error)
    
    def test_rate_limit_message(self):
        """Test rate limit message is transient."""
        error = Exception("Rate limit exceeded, try again later")
        assert is_transient_error(error)
    
    def test_non_transient_error(self):
        """Test non-transient error."""
        error = ValueError("Invalid argument")
        assert is_transient_error(error) is False
    
    def test_generic_error(self):
        """Test generic error is not transient."""
        error = Exception("Something went wrong")
        assert is_transient_error(error) is False
