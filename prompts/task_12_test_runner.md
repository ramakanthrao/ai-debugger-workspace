# Task 12: Test Runner with CDP Integration

> **Objective**: Create the Test Runner with CDP instrumentation and self-healing.
> **Dependencies**: Task 5 (browser), Task 9 (sensory), Task 11 (action)
> **Project Folder**: `test-runner/`
> **Estimated Time**: 60 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 5 (Browser CDP MCP) completed and verified
- [ ] Task 9 (Sensory Layer) completed and verified
- [ ] Task 11 (Action Layer) completed and verified
- [ ] `test-runner/` folder exists in workspace

### Sub-Tasks
- [ ] **12.1**: Create runner with CDP hooks (`runner.py`)
- [ ] **12.2**: Implement CDP setup (`cdp_setup.py`)
- [ ] **12.3**: Implement failure handler (`failure_handler.py`)
- [ ] **12.4**: Implement result reporter (`reporter.py`)
- [ ] **12.5**: Add WebSocket connection to AI Sidecar
- [ ] **12.6**: Add pause-on-failure capability

### Verification
- [ ] Can run Playwright tests with CDP enabled
- [ ] Console/network events captured during execution
- [ ] Failures captured with full context (DOM, screenshot, stack)
- [ ] WebSocket reporting to AI Sidecar works
- [ ] Pause-on-failure stops execution for inspection
- [ ] Unit tests pass

### Completion Checklist
- [ ] All runner components implemented
- [ ] CDP instrumentation working
- [ ] WebSocket client tested
- [ ] Tests written and passing
- [ ] README.md with usage examples

---

## 🎯 TASK DESCRIPTION

Create the Test Runner that:
1. Executes Playwright tests
2. Sets up CDP instrumentation
3. Captures failures with full context
4. Integrates with AI Sidecar for healing
5. Reports results with diagnostics

---

## 📁 PROJECT STRUCTURE

```
test-runner/
├── src/
│   └── test_runner/
│       ├── __init__.py
│       ├── runner.py
│       ├── cdp_setup.py
│       ├── failure_handler.py
│       └── reporter.py
├── tests/
│   ├── __init__.py
│   └── test_runner.py
├── config/
│   └── runner.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/runner.yaml`

```yaml
runner:
  browser:
    headless: false
    slow_mo: 100
    timeout_ms: 30000
  
  cdp:
    enabled: true
    capture_console: true
    capture_network: true
    pause_on_exception: true
  
  healing:
    enabled: true
    agent_url: "ws://localhost:8080"
    max_attempts: 3
  
  reporting:
    screenshots_on_failure: true
    save_trace: true
    output_dir: "./test-results"
```

### `src/cdp_setup.py`

```python
"""
CDP Setup.

Configures Chrome DevTools Protocol for test execution.
"""

from typing import Any, Callable, Dict, List, Optional
import structlog

logger = structlog.get_logger()


class CDPSetup:
    """
    Sets up CDP for test instrumentation.
    
    Enables:
    - Console capture
    - Exception monitoring
    - Network tracking
    - Debugger pausing
    """
    
    def __init__(self, page):
        """
        Initialize CDP setup.
        
        Args:
            page: Playwright page object
        """
        self._page = page
        self._cdp_session = None
        self._event_handlers: Dict[str, List[Callable]] = {}
    
    async def initialize(self) -> "CDPSetup":
        """
        Initialize CDP session.
        
        Returns:
            Self for chaining
        """
        context = self._page.context
        self._cdp_session = await context.new_cdp_session(self._page)
        logger.info("CDP session initialized")
        return self
    
    @property
    def session(self):
        """Get the CDP session."""
        return self._cdp_session
    
    async def enable_all(self):
        """Enable all CDP domains for monitoring."""
        await self.enable_runtime()
        await self.enable_console()
        await self.enable_network()
        await self.enable_debugger()
    
    async def enable_runtime(self):
        """Enable Runtime domain."""
        await self._cdp_session.send("Runtime.enable")
        logger.info("CDP Runtime domain enabled")
    
    async def enable_console(self):
        """Enable Console domain."""
        await self._cdp_session.send("Console.enable")
        logger.info("CDP Console domain enabled")
    
    async def enable_network(self):
        """Enable Network domain."""
        await self._cdp_session.send("Network.enable")
        logger.info("CDP Network domain enabled")
    
    async def enable_debugger(self):
        """Enable Debugger domain."""
        await self._cdp_session.send("Debugger.enable")
        logger.info("CDP Debugger domain enabled")
    
    async def set_pause_on_exception(self, state: str = "uncaught"):
        """
        Configure debugger to pause on exceptions.
        
        Args:
            state: "none", "uncaught", or "all"
        """
        await self._cdp_session.send("Debugger.setPauseOnExceptions", {
            "state": state,
        })
        logger.info(f"Debugger pause on exception: {state}")
    
    async def set_breakpoint(
        self,
        url: str,
        line_number: int,
        condition: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Set a breakpoint.
        
        Args:
            url: Script URL pattern
            line_number: Line number (0-based)
            condition: Optional condition expression
        
        Returns:
            Breakpoint info
        """
        params = {
            "lineNumber": line_number,
            "url": url,
        }
        if condition:
            params["condition"] = condition
        
        result = await self._cdp_session.send("Debugger.setBreakpointByUrl", params)
        return result
    
    def on(self, event: str, handler: Callable):
        """
        Register an event handler.
        
        Args:
            event: CDP event name
            handler: Handler function
        """
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        self._event_handlers[event].append(handler)
        self._cdp_session.on(event, handler)
    
    async def get_call_frames(self) -> List[Dict[str, Any]]:
        """Get current call frames (when paused)."""
        # This would be populated when debugger pauses
        return []
    
    async def evaluate(
        self,
        expression: str,
        return_by_value: bool = True,
    ) -> Any:
        """
        Evaluate an expression in page context.
        
        Args:
            expression: JavaScript expression
            return_by_value: Whether to serialize result
        
        Returns:
            Evaluation result
        """
        result = await self._cdp_session.send("Runtime.evaluate", {
            "expression": expression,
            "returnByValue": return_by_value,
        })
        return result.get("result", {}).get("value")
    
    async def get_dom_snapshot(self, selector: str = "body") -> str:
        """
        Get DOM snapshot around a selector.
        
        Args:
            selector: CSS selector for root element
        
        Returns:
            HTML string
        """
        html = await self.evaluate(f"""
            (() => {{
                const el = document.querySelector('{selector}');
                return el ? el.outerHTML : document.body.innerHTML;
            }})()
        """)
        return html
    
    async def close(self):
        """Close CDP session."""
        if self._cdp_session:
            await self._cdp_session.detach()
            logger.info("CDP session closed")
```

### `src/failure_handler.py`

```python
"""
Failure Handler.

Captures and processes test failures.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional
import structlog

logger = structlog.get_logger()


@dataclass
class FailureContext:
    """Context captured when a failure occurs."""
    error_message: str
    error_type: str
    stack_trace: Optional[str] = None
    console_logs: List[Dict[str, Any]] = field(default_factory=list)
    network_failures: List[Dict[str, Any]] = field(default_factory=list)
    dom_snapshot: Optional[str] = None
    screenshot_path: Optional[str] = None
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "error_message": self.error_message,
            "error_type": self.error_type,
            "stack_trace": self.stack_trace,
            "console_logs": self.console_logs,
            "network_failures": self.network_failures,
            "dom_snapshot": self.dom_snapshot[:1000] if self.dom_snapshot else None,
            "screenshot_path": self.screenshot_path,
            "timestamp": self.timestamp,
        }


class FailureHandler:
    """
    Handles test failures with full context capture.
    
    Captures:
    - Error details
    - Console logs
    - Network failures
    - DOM state
    - Screenshots
    """
    
    def __init__(
        self,
        cdp_setup,
        page,
        output_dir: str = "./test-results",
    ):
        """
        Initialize failure handler.
        
        Args:
            cdp_setup: CDPSetup instance
            page: Playwright page
            output_dir: Directory for artifacts
        """
        self._cdp = cdp_setup
        self._page = page
        self._output_dir = output_dir
        
        self._console_logs: List[Dict[str, Any]] = []
        self._network_failures: List[Dict[str, Any]] = []
        self._setup_listeners()
    
    def _setup_listeners(self):
        """Set up CDP event listeners."""
        if self._cdp and self._cdp.session:
            # Console messages
            self._cdp.on("Console.messageAdded", self._on_console)
            
            # Network failures
            self._cdp.on("Network.loadingFailed", self._on_network_failed)
    
    def _on_console(self, event: Dict[str, Any]):
        """Handle console message."""
        message = event.get("message", {})
        self._console_logs.append({
            "level": message.get("level"),
            "text": message.get("text"),
            "timestamp": datetime.utcnow().isoformat(),
        })
    
    def _on_network_failed(self, event: Dict[str, Any]):
        """Handle network failure."""
        self._network_failures.append({
            "request_id": event.get("requestId"),
            "error": event.get("errorText"),
            "timestamp": datetime.utcnow().isoformat(),
        })
    
    async def capture_failure(
        self,
        error: Exception,
        take_screenshot: bool = True,
        capture_dom: bool = True,
    ) -> FailureContext:
        """
        Capture full failure context.
        
        Args:
            error: The exception that occurred
            take_screenshot: Whether to capture screenshot
            capture_dom: Whether to capture DOM
        
        Returns:
            FailureContext with all captured data
        """
        context = FailureContext(
            error_message=str(error),
            error_type=type(error).__name__,
            stack_trace=self._extract_stack_trace(error),
            console_logs=self._console_logs.copy(),
            network_failures=self._network_failures.copy(),
        )
        
        # Capture screenshot
        if take_screenshot:
            try:
                import os
                os.makedirs(self._output_dir, exist_ok=True)
                
                screenshot_path = f"{self._output_dir}/failure_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.png"
                await self._page.screenshot(path=screenshot_path)
                context.screenshot_path = screenshot_path
                logger.info(f"Screenshot saved: {screenshot_path}")
            except Exception as e:
                logger.error(f"Failed to capture screenshot: {e}")
        
        # Capture DOM
        if capture_dom and self._cdp:
            try:
                context.dom_snapshot = await self._cdp.get_dom_snapshot()
            except Exception as e:
                logger.error(f"Failed to capture DOM: {e}")
        
        logger.info(f"Captured failure context: {context.error_type}")
        return context
    
    def _extract_stack_trace(self, error: Exception) -> str:
        """Extract stack trace from exception."""
        import traceback
        return "".join(traceback.format_exception(type(error), error, error.__traceback__))
    
    def clear_logs(self):
        """Clear captured logs."""
        self._console_logs.clear()
        self._network_failures.clear()
```

### `src/runner.py`

```python
"""
Test Runner.

Main test execution engine with CDP integration.
"""

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional
import asyncio
import structlog
from playwright.async_api import async_playwright, Page, Browser

from .cdp_setup import CDPSetup
from .failure_handler import FailureHandler, FailureContext

logger = structlog.get_logger()


@dataclass
class TestResult:
    """Result of a test execution."""
    test_name: str
    success: bool
    duration_ms: float
    failure_context: Optional[FailureContext] = None
    healed: bool = False
    healing_details: Optional[Dict[str, Any]] = None


class TestRunner:
    """
    Test Runner with CDP integration and self-healing.
    
    Usage:
        runner = TestRunner(config)
        await runner.start()
        result = await runner.run_test(test_fn)
        await runner.stop()
    """
    
    def __init__(
        self,
        config: Optional[Dict[str, Any]] = None,
        healing_callback: Optional[Callable] = None,
    ):
        """
        Initialize test runner.
        
        Args:
            config: Runner configuration
            healing_callback: Async callback for healing failures
        """
        self._config = config or {}
        self._healing_callback = healing_callback
        
        self._playwright = None
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None
        self._cdp: Optional[CDPSetup] = None
        self._failure_handler: Optional[FailureHandler] = None
    
    async def start(self):
        """Start the test runner."""
        browser_config = self._config.get("browser", {})
        
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=browser_config.get("headless", False),
            slow_mo=browser_config.get("slow_mo", 0),
        )
        
        context = await self._browser.new_context()
        self._page = await context.new_page()
        
        # Set default timeout
        self._page.set_default_timeout(browser_config.get("timeout_ms", 30000))
        
        # Setup CDP if enabled
        cdp_config = self._config.get("cdp", {})
        if cdp_config.get("enabled", True):
            self._cdp = await CDPSetup(self._page).initialize()
            await self._cdp.enable_all()
            
            if cdp_config.get("pause_on_exception", True):
                await self._cdp.set_pause_on_exception("uncaught")
        
        # Setup failure handler
        self._failure_handler = FailureHandler(
            self._cdp,
            self._page,
            output_dir=self._config.get("reporting", {}).get("output_dir", "./test-results"),
        )
        
        logger.info("Test runner started")
    
    async def stop(self):
        """Stop the test runner."""
        if self._cdp:
            await self._cdp.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()
        logger.info("Test runner stopped")
    
    @property
    def page(self) -> Optional[Page]:
        """Get the Playwright page."""
        return self._page
    
    @property
    def cdp(self) -> Optional[CDPSetup]:
        """Get the CDP setup."""
        return self._cdp
    
    async def run_test(
        self,
        test_fn: Callable,
        test_name: str = "unnamed_test",
    ) -> TestResult:
        """
        Run a test function.
        
        Args:
            test_fn: Async test function that takes (page, cdp)
            test_name: Name of the test
        
        Returns:
            TestResult
        """
        import time
        
        start_time = time.time()
        self._failure_handler.clear_logs()
        
        try:
            await test_fn(self._page, self._cdp)
            
            duration_ms = (time.time() - start_time) * 1000
            logger.info(f"Test passed: {test_name} ({duration_ms:.0f}ms)")
            
            return TestResult(
                test_name=test_name,
                success=True,
                duration_ms=duration_ms,
            )
            
        except Exception as error:
            duration_ms = (time.time() - start_time) * 1000
            logger.error(f"Test failed: {test_name} - {error}")
            
            # Capture failure context
            failure_context = await self._failure_handler.capture_failure(error)
            
            # Attempt healing if enabled
            healing_config = self._config.get("healing", {})
            if healing_config.get("enabled", True) and self._healing_callback:
                healing_result = await self._attempt_healing(
                    test_fn,
                    failure_context,
                    max_attempts=healing_config.get("max_attempts", 3),
                )
                
                if healing_result.get("success"):
                    return TestResult(
                        test_name=test_name,
                        success=True,
                        duration_ms=(time.time() - start_time) * 1000,
                        healed=True,
                        healing_details=healing_result,
                    )
            
            return TestResult(
                test_name=test_name,
                success=False,
                duration_ms=duration_ms,
                failure_context=failure_context,
            )
    
    async def _attempt_healing(
        self,
        test_fn: Callable,
        failure_context: FailureContext,
        max_attempts: int = 3,
    ) -> Dict[str, Any]:
        """
        Attempt to heal a failure.
        
        Args:
            test_fn: Original test function
            failure_context: Captured failure context
            max_attempts: Maximum healing attempts
        
        Returns:
            Healing result
        """
        for attempt in range(1, max_attempts + 1):
            logger.info(f"Healing attempt {attempt}/{max_attempts}")
            
            try:
                # Call healing callback
                healing_fix = await self._healing_callback(failure_context)
                
                if not healing_fix:
                    logger.info("No healing fix suggested")
                    break
                
                # Re-run test
                await test_fn(self._page, self._cdp)
                
                logger.info(f"Healing succeeded on attempt {attempt}")
                return {
                    "success": True,
                    "attempt": attempt,
                    "fix": healing_fix,
                }
                
            except Exception as e:
                logger.warning(f"Healing attempt {attempt} failed: {e}")
                # Update failure context for next attempt
                failure_context = await self._failure_handler.capture_failure(e)
        
        return {"success": False, "attempts": max_attempts}
    
    async def run_script(self, script: str) -> TestResult:
        """
        Run a Playwright script string.
        
        Args:
            script: JavaScript/TypeScript code as string
        
        Returns:
            TestResult
        """
        # Create test function from script
        async def script_test(page, cdp):
            # Execute script in page context
            await page.evaluate(script)
        
        return await self.run_test(script_test, test_name="script_test")
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` with playwright dependency
- [ ] `config/runner.yaml` created
- [ ] `src/cdp_setup.py` with all CDP domains
- [ ] `src/failure_handler.py` with context capture
- [ ] `src/runner.py` with test execution
- [ ] Self-healing integration
- [ ] Tests passing
- [ ] Can run tests with CDP

---

## 🔍 VERIFICATION

```bash
cd test-runner
pip install -e .
pip install playwright && playwright install chromium
pytest tests/ -v
python -c "from test_runner import TestRunner; print('OK')"
```

---

**Next Task**: `task_13_script_generator.md`
