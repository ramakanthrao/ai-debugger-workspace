"""Tests for test runner."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from src.runner import TestRunner, RunnerConfig, HealingResult, TestResult


class TestRunnerConfig:
    """Tests for RunnerConfig dataclass."""
    
    def test_defaults(self):
        """Test default config values."""
        config = RunnerConfig()
        
        assert config.headless is False
        assert config.slow_mo == 0
        assert config.timeout_ms == 30000
        assert config.cdp_enabled is True
        assert config.healing_enabled is True
        assert config.max_healing_attempts == 3
    
    def test_from_dict(self):
        """Test creating config from dict."""
        config_dict = {
            "browser": {
                "headless": True,
                "slow_mo": 100,
            },
            "cdp": {
                "enabled": False,
            },
            "healing": {
                "max_attempts": 5,
            },
        }
        
        config = RunnerConfig.from_dict(config_dict)
        
        assert config.headless is True
        assert config.slow_mo == 100
        assert config.cdp_enabled is False
        assert config.max_healing_attempts == 5
    
    def test_from_empty_dict(self):
        """Test creating config from empty dict."""
        config = RunnerConfig.from_dict({})
        
        assert config.headless is False
        assert config.cdp_enabled is True


class TestHealingResult:
    """Tests for HealingResult dataclass."""
    
    def test_success(self):
        """Test successful healing result."""
        result = HealingResult(
            success=True,
            attempt=2,
            fix_applied={"selector": "#new-btn"},
        )
        
        assert result.success is True
        assert result.attempt == 2
    
    def test_failure(self):
        """Test failed healing result."""
        result = HealingResult(
            success=False,
            attempt=3,
            error="Max attempts reached",
        )
        
        assert result.success is False
        assert result.error is not None


class TestTestRunner:
    """Tests for TestRunner class."""
    
    @pytest.fixture
    def runner(self):
        """Create test runner without Playwright."""
        return TestRunner(config={
            "browser": {"headless": True},
            "cdp": {"enabled": False},
            "healing": {"enabled": False},
        })
    
    def test_initialization(self, runner):
        """Test runner initialization."""
        assert runner._config.headless is True
        assert runner._config.cdp_enabled is False
        assert runner.is_running is False
    
    def test_config_from_dict(self):
        """Test config is parsed correctly."""
        runner = TestRunner(config={
            "browser": {"timeout_ms": 60000},
            "healing": {"agent_url": "ws://custom:9000"},
        })
        
        assert runner._config.timeout_ms == 60000
        assert runner._config.agent_url == "ws://custom:9000"
    
    @pytest.mark.asyncio
    async def test_start_without_playwright(self, runner):
        """Test start without Playwright installed."""
        # Should not raise, just warn
        await runner.start()
        assert runner.is_running is True
        await runner.stop()
    
    @pytest.mark.asyncio
    async def test_run_test_without_playwright(self, runner):
        """Test running test without Playwright."""
        await runner.start()
        
        async def simple_test(page, cdp):
            pass  # No-op test
        
        result = await runner.run_test(simple_test, "simple_test")
        
        assert result.success is True
        assert result.test_name == "simple_test"
        
        await runner.stop()
    
    @pytest.mark.asyncio
    async def test_run_test_failure(self, runner):
        """Test running failing test."""
        await runner.start()
        
        async def failing_test(page, cdp):
            raise ValueError("Test failed!")
        
        result = await runner.run_test(failing_test, "failing_test")
        
        assert result.success is False
        assert result.test_name == "failing_test"
        
        await runner.stop()
    
    @pytest.mark.asyncio
    async def test_run_tests_multiple(self, runner):
        """Test running multiple tests."""
        await runner.start()
        
        async def test1(page, cdp):
            pass
        
        async def test2(page, cdp):
            pass
        
        results = await runner.run_tests([
            (test1, "test1"),
            (test2, "test2"),
        ])
        
        assert len(results) == 2
        assert all(r.success for r in results)
        
        await runner.stop()
    
    @pytest.mark.asyncio
    async def test_run_tests_stop_on_failure(self, runner):
        """Test stopping on failure."""
        await runner.start()
        
        async def passing_test(page, cdp):
            pass
        
        async def failing_test(page, cdp):
            raise ValueError("Fail!")
        
        results = await runner.run_tests([
            (passing_test, "test1"),
            (failing_test, "test2"),
            (passing_test, "test3"),
        ], stop_on_failure=True)
        
        assert len(results) == 2  # Stopped after failure
        
        await runner.stop()
    
    def test_pause_resume(self, runner):
        """Test pause and resume."""
        assert runner.is_paused is False
        
        runner.pause()
        assert runner.is_paused is True
        
        runner.resume()
        assert runner.is_paused is False
    
    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test async context manager."""
        async with TestRunner(config={"cdp": {"enabled": False}}) as runner:
            assert runner.is_running is True
        
        assert runner.is_running is False


class TestTestRunnerWithHealing:
    """Tests for TestRunner with healing enabled."""
    
    @pytest.mark.asyncio
    async def test_healing_callback_called(self):
        """Test healing callback is called on failure."""
        healing_called = False
        
        async def healing_callback(context):
            nonlocal healing_called
            healing_called = True
            return None  # No fix
        
        runner = TestRunner(
            config={"cdp": {"enabled": False}},
            healing_callback=healing_callback,
        )
        
        await runner.start()
        
        async def failing_test(page, cdp):
            raise ValueError("Fail!")
        
        await runner.run_test(failing_test, "test")
        
        assert healing_called is True
        
        await runner.stop()
    
    @pytest.mark.asyncio
    async def test_healing_success(self):
        """Test successful healing."""
        attempts = 0
        
        async def healing_callback(context):
            return {"fix": "applied"}
        
        runner = TestRunner(
            config={
                "cdp": {"enabled": False},
                "healing": {"max_attempts": 3},
            },
            healing_callback=healing_callback,
        )
        
        await runner.start()
        
        async def sometimes_fails(page, cdp):
            nonlocal attempts
            attempts += 1
            if attempts < 2:
                raise ValueError("First attempt fails")
        
        result = await runner.run_test(sometimes_fails, "test")
        
        assert result.success is True
        assert result.healed is True
        
        await runner.stop()


class TestTestRunnerReporting:
    """Tests for TestRunner reporting."""
    
    @pytest.fixture
    def runner(self):
        """Create runner."""
        return TestRunner(config={
            "cdp": {"enabled": False},
            "healing": {"enabled": False},
        })
    
    @pytest.mark.asyncio
    async def test_reporter_created(self, runner):
        """Test reporter is created on start."""
        await runner.start()
        
        assert runner.reporter is not None
        
        await runner.stop()
    
    @pytest.mark.asyncio
    async def test_results_recorded(self, runner):
        """Test results are recorded in reporter."""
        await runner.start()
        
        async def test(page, cdp):
            pass
        
        await runner.run_test(test, "test1")
        await runner.run_test(test, "test2")
        
        report = runner.reporter.get_report()
        assert report.total_tests == 2
        
        await runner.stop()
