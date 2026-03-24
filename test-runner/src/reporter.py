"""Result Reporter.

Reports test results with diagnostics to various outputs.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional
import asyncio
import json
import structlog

logger = structlog.get_logger(__name__)


class ReportFormat(Enum):
    """Report output format."""
    JSON = "json"
    HTML = "html"
    CONSOLE = "console"


@dataclass
class TestResult:
    """Result of a test execution."""
    test_name: str
    success: bool
    duration_ms: float
    failure_context: Optional[Dict[str, Any]] = None
    healed: bool = False
    healing_details: Optional[Dict[str, Any]] = None
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "test_name": self.test_name,
            "success": self.success,
            "duration_ms": self.duration_ms,
            "failure_context": self.failure_context,
            "healed": self.healed,
            "healing_details": self.healing_details,
            "timestamp": self.timestamp,
        }


@dataclass
class TestSuiteReport:
    """Report for a test suite run."""
    suite_name: str
    results: List[TestResult] = field(default_factory=list)
    start_time: Optional[str] = None
    end_time: Optional[str] = None
    
    @property
    def total_tests(self) -> int:
        """Total number of tests."""
        return len(self.results)
    
    @property
    def passed_tests(self) -> int:
        """Number of passed tests."""
        return sum(1 for r in self.results if r.success)
    
    @property
    def failed_tests(self) -> int:
        """Number of failed tests."""
        return sum(1 for r in self.results if not r.success)
    
    @property
    def healed_tests(self) -> int:
        """Number of healed tests."""
        return sum(1 for r in self.results if r.healed)
    
    @property
    def total_duration_ms(self) -> float:
        """Total duration in milliseconds."""
        return sum(r.duration_ms for r in self.results)
    
    @property
    def pass_rate(self) -> float:
        """Pass rate as percentage."""
        if self.total_tests == 0:
            return 0.0
        return (self.passed_tests / self.total_tests) * 100
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "suite_name": self.suite_name,
            "start_time": self.start_time,
            "end_time": self.end_time,
            "total_tests": self.total_tests,
            "passed_tests": self.passed_tests,
            "failed_tests": self.failed_tests,
            "healed_tests": self.healed_tests,
            "total_duration_ms": self.total_duration_ms,
            "pass_rate": self.pass_rate,
            "results": [r.to_dict() for r in self.results],
        }


class WebSocketClient:
    """WebSocket client for reporting to AI Sidecar.
    
    Example:
        ```python
        async with WebSocketClient("ws://localhost:8080") as client:
            await client.send_result(test_result)
        ```
    """
    
    def __init__(self, url: str) -> None:
        """Initialize WebSocket client.
        
        Args:
            url: WebSocket server URL
        """
        self._url = url
        self._websocket = None
        self._connected = False
        self._logger = structlog.get_logger(__name__)
    
    async def connect(self) -> bool:
        """Connect to WebSocket server.
        
        Returns:
            True if connected successfully
        """
        try:
            import websockets
            self._websocket = await websockets.connect(self._url)
            self._connected = True
            self._logger.info(f"Connected to WebSocket: {self._url}")
            return True
        except Exception as e:
            self._logger.error(f"Failed to connect to WebSocket: {e}")
            return False
    
    async def disconnect(self) -> None:
        """Disconnect from WebSocket server."""
        if self._websocket:
            try:
                await self._websocket.close()
                self._connected = False
                self._logger.info("WebSocket disconnected")
            except Exception as e:
                self._logger.error(f"Error disconnecting WebSocket: {e}")
    
    async def send(self, message: Dict[str, Any]) -> bool:
        """Send a message to the WebSocket server.
        
        Args:
            message: Message to send
            
        Returns:
            True if sent successfully
        """
        if not self._connected or not self._websocket:
            return False
        
        try:
            await self._websocket.send(json.dumps(message))
            return True
        except Exception as e:
            self._logger.error(f"Failed to send WebSocket message: {e}")
            return False
    
    async def send_result(self, result: TestResult) -> bool:
        """Send a test result to the server.
        
        Args:
            result: Test result to send
            
        Returns:
            True if sent successfully
        """
        message = {
            "type": "test_result",
            "data": result.to_dict(),
        }
        return await self.send(message)
    
    async def send_failure(self, failure_context: Dict[str, Any]) -> bool:
        """Send a failure context for healing.
        
        Args:
            failure_context: Failure context data
            
        Returns:
            True if sent successfully
        """
        message = {
            "type": "failure",
            "data": failure_context,
        }
        return await self.send(message)
    
    async def receive(self, timeout: float = 30.0) -> Optional[Dict[str, Any]]:
        """Receive a message from the server.
        
        Args:
            timeout: Timeout in seconds
            
        Returns:
            Received message or None
        """
        if not self._connected or not self._websocket:
            return None
        
        try:
            message = await asyncio.wait_for(
                self._websocket.recv(),
                timeout=timeout,
            )
            return json.loads(message)
        except asyncio.TimeoutError:
            return None
        except Exception as e:
            self._logger.error(f"Failed to receive WebSocket message: {e}")
            return None
    
    @property
    def is_connected(self) -> bool:
        """Check if connected."""
        return self._connected
    
    async def __aenter__(self) -> "WebSocketClient":
        """Async context manager entry."""
        await self.connect()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """Async context manager exit."""
        await self.disconnect()


class Reporter:
    """Reports test results to various outputs.
    
    Supports:
    - Console output
    - JSON files
    - HTML reports
    - WebSocket streaming
    
    Example:
        ```python
        reporter = Reporter(output_dir="./results")
        
        reporter.add_result(test_result)
        
        await reporter.save_report(ReportFormat.JSON)
        await reporter.save_report(ReportFormat.HTML)
        ```
    """
    
    def __init__(
        self,
        output_dir: str = "./test-results",
        suite_name: str = "Test Suite",
        websocket_url: Optional[str] = None,
    ) -> None:
        """Initialize reporter.
        
        Args:
            output_dir: Directory for report files
            suite_name: Name of the test suite
            websocket_url: Optional WebSocket URL for streaming
        """
        self._output_dir = Path(output_dir)
        self._suite_name = suite_name
        self._websocket_url = websocket_url
        
        self._report = TestSuiteReport(suite_name=suite_name)
        self._ws_client: Optional[WebSocketClient] = None
        self._logger = structlog.get_logger(__name__)
    
    def start_suite(self) -> None:
        """Mark the start of a test suite."""
        self._report.start_time = datetime.now(timezone.utc).isoformat()
        self._logger.info(f"Test suite started: {self._suite_name}")
    
    def end_suite(self) -> None:
        """Mark the end of a test suite."""
        self._report.end_time = datetime.now(timezone.utc).isoformat()
        self._logger.info(
            f"Test suite completed: {self._suite_name}",
            passed=self._report.passed_tests,
            failed=self._report.failed_tests,
            healed=self._report.healed_tests,
        )
    
    def add_result(self, result: TestResult) -> None:
        """Add a test result.
        
        Args:
            result: Test result to add
        """
        self._report.results.append(result)
        
        status = "PASSED" if result.success else "FAILED"
        if result.healed:
            status = "HEALED"
        
        self._logger.info(
            f"Test {status}: {result.test_name}",
            duration_ms=result.duration_ms,
        )
    
    async def connect_websocket(self) -> bool:
        """Connect to WebSocket server.
        
        Returns:
            True if connected successfully
        """
        if not self._websocket_url:
            return False
        
        self._ws_client = WebSocketClient(self._websocket_url)
        return await self._ws_client.connect()
    
    async def disconnect_websocket(self) -> None:
        """Disconnect from WebSocket server."""
        if self._ws_client:
            await self._ws_client.disconnect()
    
    async def stream_result(self, result: TestResult) -> bool:
        """Stream a result to WebSocket.
        
        Args:
            result: Test result to stream
            
        Returns:
            True if sent successfully
        """
        if self._ws_client and self._ws_client.is_connected:
            return await self._ws_client.send_result(result)
        return False
    
    async def save_report(self, format: ReportFormat = ReportFormat.JSON) -> str:
        """Save the report to a file.
        
        Args:
            format: Report format
            
        Returns:
            Path to saved report
        """
        self._output_dir.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        
        if format == ReportFormat.JSON:
            return await self._save_json(timestamp)
        elif format == ReportFormat.HTML:
            return await self._save_html(timestamp)
        else:
            self._print_console_report()
            return ""
    
    async def _save_json(self, timestamp: str) -> str:
        """Save JSON report.
        
        Args:
            timestamp: Timestamp for filename
            
        Returns:
            Path to saved file
        """
        path = self._output_dir / f"report_{timestamp}.json"
        
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self._report.to_dict(), f, indent=2)
        
        self._logger.info(f"JSON report saved: {path}")
        return str(path)
    
    async def _save_html(self, timestamp: str) -> str:
        """Save HTML report.
        
        Args:
            timestamp: Timestamp for filename
            
        Returns:
            Path to saved file
        """
        path = self._output_dir / f"report_{timestamp}.html"
        
        html = self._generate_html_report()
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        
        self._logger.info(f"HTML report saved: {path}")
        return str(path)
    
    def _generate_html_report(self) -> str:
        """Generate HTML report content.
        
        Returns:
            HTML string
        """
        results_html = ""
        for result in self._report.results:
            status_class = "passed" if result.success else "failed"
            if result.healed:
                status_class = "healed"
            
            results_html += f"""
            <tr class="{status_class}">
                <td>{result.test_name}</td>
                <td>{status_class.upper()}</td>
                <td>{result.duration_ms:.0f}ms</td>
            </tr>
            """
        
        return f"""
<!DOCTYPE html>
<html>
<head>
    <title>Test Report - {self._suite_name}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        h1 {{ color: #333; }}
        .summary {{ margin: 20px 0; padding: 15px; background: #f5f5f5; border-radius: 5px; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
        th {{ background: #333; color: white; }}
        .passed {{ background: #e8f5e9; }}
        .failed {{ background: #ffebee; }}
        .healed {{ background: #fff3e0; }}
    </style>
</head>
<body>
    <h1>Test Report: {self._suite_name}</h1>
    
    <div class="summary">
        <strong>Summary:</strong><br>
        Total: {self._report.total_tests} |
        Passed: {self._report.passed_tests} |
        Failed: {self._report.failed_tests} |
        Healed: {self._report.healed_tests} |
        Pass Rate: {self._report.pass_rate:.1f}%<br>
        Duration: {self._report.total_duration_ms:.0f}ms
    </div>
    
    <table>
        <thead>
            <tr>
                <th>Test Name</th>
                <th>Status</th>
                <th>Duration</th>
            </tr>
        </thead>
        <tbody>
            {results_html}
        </tbody>
    </table>
</body>
</html>
        """
    
    def _print_console_report(self) -> None:
        """Print report to console."""
        print("\n" + "=" * 60)
        print(f"Test Report: {self._suite_name}")
        print("=" * 60)
        print(f"Total: {self._report.total_tests}")
        print(f"Passed: {self._report.passed_tests}")
        print(f"Failed: {self._report.failed_tests}")
        print(f"Healed: {self._report.healed_tests}")
        print(f"Pass Rate: {self._report.pass_rate:.1f}%")
        print(f"Duration: {self._report.total_duration_ms:.0f}ms")
        print("-" * 60)
        
        for result in self._report.results:
            status = "✓" if result.success else "✗"
            if result.healed:
                status = "⚕"
            print(f"  {status} {result.test_name} ({result.duration_ms:.0f}ms)")
        
        print("=" * 60 + "\n")
    
    def get_report(self) -> TestSuiteReport:
        """Get the current report.
        
        Returns:
            Test suite report
        """
        return self._report
    
    def clear(self) -> None:
        """Clear all results."""
        self._report = TestSuiteReport(suite_name=self._suite_name)
