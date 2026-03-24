"""Test Runner.

Main test execution engine with CDP integration and self-healing.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Protocol
import asyncio
import time
import structlog

from .cdp_setup import CDPSetup
from .failure_handler import FailureHandler, FailureContext
from .reporter import Reporter, TestResult, ReportFormat

logger = structlog.get_logger(__name__)


class Page(Protocol):
    """Protocol for Playwright Page."""
    
    @property
    def context(self) -> Any:
        """Get the browser context."""
        ...
    
    def set_default_timeout(self, timeout: int) -> None:
        """Set default timeout."""
        ...
    
    async def screenshot(self, path: str = None, **kwargs) -> bytes:
        """Take a screenshot."""
        ...
    
    async def evaluate(self, expression: str) -> Any:
        """Evaluate JavaScript."""
        ...
    
    async def goto(self, url: str, **kwargs) -> Any:
        """Navigate to URL."""
        ...


class Browser(Protocol):
    """Protocol for Playwright Browser."""
    
    async def new_context(self, **kwargs) -> Any:
        """Create a new context."""
        ...
    
    async def close(self) -> None:
        """Close the browser."""
        ...


@dataclass
class RunnerConfig:
    """Configuration for test runner."""
    # Browser settings
    headless: bool = False
    slow_mo: int = 0
    timeout_ms: int = 30000
    
    # CDP settings
    cdp_enabled: bool = True
    capture_console: bool = True
    capture_network: bool = True
    pause_on_exception: bool = True
    
    # Healing settings
    healing_enabled: bool = True
    agent_url: str = "ws://localhost:8080"
    max_healing_attempts: int = 3
    
    # Reporting settings
    screenshots_on_failure: bool = True
    save_trace: bool = True
    output_dir: str = "./test-results"
    
    @classmethod
    def from_dict(cls, config: Dict[str, Any]) -> "RunnerConfig":
        """Create config from dictionary.
        
        Args:
            config: Configuration dictionary
            
        Returns:
            RunnerConfig instance
        """
        browser = config.get("browser", {})
        cdp = config.get("cdp", {})
        healing = config.get("healing", {})
        reporting = config.get("reporting", {})
        
        return cls(
            headless=browser.get("headless", False),
            slow_mo=browser.get("slow_mo", 0),
            timeout_ms=browser.get("timeout_ms", 30000),
            cdp_enabled=cdp.get("enabled", True),
            capture_console=cdp.get("capture_console", True),
            capture_network=cdp.get("capture_network", True),
            pause_on_exception=cdp.get("pause_on_exception", True),
            healing_enabled=healing.get("enabled", True),
            agent_url=healing.get("agent_url", "ws://localhost:8080"),
            max_healing_attempts=healing.get("max_attempts", 3),
            screenshots_on_failure=reporting.get("screenshots_on_failure", True),
            save_trace=reporting.get("save_trace", True),
            output_dir=reporting.get("output_dir", "./test-results"),
        )


@dataclass
class HealingResult:
    """Result of a healing attempt."""
    success: bool
    attempt: int = 0
    fix_applied: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class TestRunner:
    """Test Runner with CDP integration and self-healing.
    
    Features:
    - Executes Playwright tests
    - Sets up CDP instrumentation
    - Captures failures with full context
    - Integrates with AI Sidecar for healing
    - Reports results with diagnostics
    
    Usage:
        ```python
        runner = TestRunner(config)
        await runner.start()
        
        result = await runner.run_test(test_fn, "my_test")
        
        await runner.stop()
        ```
    """
    
    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        healing_callback: Optional[Callable[[FailureContext], Any]] = None,
    ) -> None:
        """Initialize test runner.
        
        Args:
            config: Runner configuration dictionary
            healing_callback: Async callback for healing failures
        """
        self._config = RunnerConfig.from_dict(config or {})
        self._healing_callback = healing_callback
        
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._context = None
        self._page: Optional[Page] = None
        self._cdp: Optional[CDPSetup] = None
        self._failure_handler: Optional[FailureHandler] = None
        self._reporter: Optional[Reporter] = None
        
        self._is_running = False
        self._paused = False
        self._pause_event = asyncio.Event()
        self._pause_event.set()  # Not paused initially
        
        self._logger = structlog.get_logger(__name__)
    
    async def start(self) -> None:
        """Start the test runner."""
        try:
            from playwright.async_api import async_playwright
            
            self._playwright = await async_playwright().start()
            self._browser = await self._playwright.chromium.launch(
                headless=self._config.headless,
                slow_mo=self._config.slow_mo,
            )
            
            self._context = await self._browser.new_context()
            self._page = await self._context.new_page()
            
            # Set default timeout
            self._page.set_default_timeout(self._config.timeout_ms)
            
            # Setup CDP if enabled
            if self._config.cdp_enabled:
                self._cdp = await CDPSetup(self._page).initialize()
                await self._cdp.enable_all()
                
                if self._config.pause_on_exception:
                    await self._cdp.set_pause_on_exception("uncaught")
            
            # Setup failure handler
            self._failure_handler = FailureHandler(
                self._cdp,
                self._page,
                output_dir=self._config.output_dir,
            )
            
            # Setup reporter
            self._reporter = Reporter(
                output_dir=self._config.output_dir,
                suite_name="Test Suite",
                websocket_url=self._config.agent_url if self._config.healing_enabled else None,
            )
            
            self._is_running = True
            self._logger.info("Test runner started")
            
        except ImportError:
            self._logger.warning("Playwright not installed, running in mock mode")
            self._is_running = True
    
    async def stop(self) -> None:
        """Stop the test runner."""
        if self._cdp:
            await self._cdp.close()
        
        if self._context:
            await self._context.close()
        
        if self._browser:
            await self._browser.close()
        
        if self._playwright:
            await self._playwright.stop()
        
        self._is_running = False
        self._logger.info("Test runner stopped")
    
    @property
    def page(self) -> Optional[Page]:
        """Get the Playwright page."""
        return self._page
    
    @property
    def cdp(self) -> Optional[CDPSetup]:
        """Get the CDP setup."""
        return self._cdp
    
    @property
    def is_running(self) -> bool:
        """Check if runner is active."""
        return self._is_running
    
    @property
    def reporter(self) -> Optional[Reporter]:
        """Get the reporter."""
        return self._reporter
    
    async def run_test(
        self,
        test_fn: Callable,
        test_name: str = "unnamed_test",
    ) -> TestResult:
        """Run a test function.
        
        Args:
            test_fn: Async test function that takes (page, cdp)
            test_name: Name of the test
            
        Returns:
            TestResult
        """
        if self._failure_handler:
            self._failure_handler.clear_logs()
        
        start_time = time.time()
        
        try:
            # Wait if paused
            await self._pause_event.wait()
            
            # Run the test
            await test_fn(self._page, self._cdp)
            
            duration_ms = (time.time() - start_time) * 1000
            self._logger.info(f"Test passed: {test_name} ({duration_ms:.0f}ms)")
            
            result = TestResult(
                test_name=test_name,
                success=True,
                duration_ms=duration_ms,
            )
            
            if self._reporter:
                self._reporter.add_result(result)
            
            return result
            
        except Exception as error:
            duration_ms = (time.time() - start_time) * 1000
            self._logger.error(f"Test failed: {test_name}", error=str(error))
            
            # Capture failure context
            failure_context = None
            if self._failure_handler:
                failure_context = await self._failure_handler.capture_failure(
                    error,
                    take_screenshot=self._config.screenshots_on_failure,
                )
            
            # Attempt healing if enabled
            if self._config.healing_enabled and self._healing_callback and failure_context:
                healing_result = await self._attempt_healing(
                    test_fn,
                    failure_context,
                )
                
                if healing_result.success:
                    total_duration = (time.time() - start_time) * 1000
                    result = TestResult(
                        test_name=test_name,
                        success=True,
                        duration_ms=total_duration,
                        healed=True,
                        healing_details={"fix": healing_result.fix_applied},
                    )
                    
                    if self._reporter:
                        self._reporter.add_result(result)
                    
                    return result
            
            result = TestResult(
                test_name=test_name,
                success=False,
                duration_ms=duration_ms,
                failure_context=failure_context.to_dict() if failure_context else None,
            )
            
            if self._reporter:
                self._reporter.add_result(result)
            
            return result
    
    async def run_tests(
        self,
        tests: List[tuple],
        stop_on_failure: bool = False,
    ) -> List[TestResult]:
        """Run multiple tests.
        
        Args:
            tests: List of (test_fn, test_name) tuples
            stop_on_failure: Whether to stop on first failure
            
        Returns:
            List of TestResults
        """
        if self._reporter:
            self._reporter.start_suite()
        
        results = []
        
        for test_fn, test_name in tests:
            result = await self.run_test(test_fn, test_name)
            results.append(result)
            
            if stop_on_failure and not result.success and not result.healed:
                break
        
        if self._reporter:
            self._reporter.end_suite()
        
        return results
    
    async def _attempt_healing(
        self,
        test_fn: Callable,
        failure_context: FailureContext,
    ) -> HealingResult:
        """Attempt to heal a failure.
        
        Args:
            test_fn: Original test function
            failure_context: Captured failure context
            
        Returns:
            HealingResult
        """
        for attempt in range(1, self._config.max_healing_attempts + 1):
            self._logger.info(f"Healing attempt {attempt}/{self._config.max_healing_attempts}")
            
            try:
                # Call healing callback
                healing_fix = await self._healing_callback(failure_context)
                
                if not healing_fix:
                    self._logger.info("No healing fix suggested")
                    break
                
                # Re-run test
                await test_fn(self._page, self._cdp)
                
                self._logger.info(f"Healing succeeded on attempt {attempt}")
                return HealingResult(
                    success=True,
                    attempt=attempt,
                    fix_applied=healing_fix,
                )
                
            except Exception as e:
                self._logger.warning(f"Healing attempt {attempt} failed: {e}")
                
                # Update failure context for next attempt
                if self._failure_handler:
                    failure_context = await self._failure_handler.capture_failure(e)
        
        return HealingResult(
            success=False,
            attempt=self._config.max_healing_attempts,
            error="Max healing attempts reached",
        )
    
    def pause(self) -> None:
        """Pause test execution."""
        self._paused = True
        self._pause_event.clear()
        self._logger.info("Test execution paused")
    
    def resume(self) -> None:
        """Resume test execution."""
        self._paused = False
        self._pause_event.set()
        self._logger.info("Test execution resumed")
    
    @property
    def is_paused(self) -> bool:
        """Check if execution is paused."""
        return self._paused
    
    async def run_script(self, script: str, test_name: str = "script_test") -> TestResult:
        """Run a JavaScript script as a test.
        
        Args:
            script: JavaScript code to execute
            test_name: Name for the test
            
        Returns:
            TestResult
        """
        async def script_test(page, cdp):
            if page:
                await page.evaluate(script)
        
        return await self.run_test(script_test, test_name)
    
    async def save_report(self, format: ReportFormat = ReportFormat.JSON) -> str:
        """Save the test report.
        
        Args:
            format: Report format
            
        Returns:
            Path to saved report
        """
        if self._reporter:
            return await self._reporter.save_report(format)
        return ""
    
    async def __aenter__(self) -> "TestRunner":
        """Async context manager entry."""
        await self.start()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.stop()
