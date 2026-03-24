"""Tests for reporter."""

import pytest
import tempfile
import json
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from src.reporter import (
    Reporter,
    TestResult,
    TestSuiteReport,
    WebSocketClient,
    ReportFormat,
)


class TestTestResult:
    """Tests for TestResult dataclass."""
    
    def test_to_dict(self):
        """Test conversion to dict."""
        result = TestResult(
            test_name="test_login",
            success=True,
            duration_ms=1500.0,
        )
        
        data = result.to_dict()
        
        assert data["test_name"] == "test_login"
        assert data["success"] is True
        assert data["duration_ms"] == 1500.0
    
    def test_healed_result(self):
        """Test healed result."""
        result = TestResult(
            test_name="test_login",
            success=True,
            duration_ms=2000.0,
            healed=True,
            healing_details={"fix": "selector_update"},
        )
        
        data = result.to_dict()
        
        assert data["healed"] is True
        assert data["healing_details"]["fix"] == "selector_update"


class TestTestSuiteReport:
    """Tests for TestSuiteReport dataclass."""
    
    @pytest.fixture
    def suite(self):
        """Create test suite with results."""
        suite = TestSuiteReport(suite_name="Login Tests")
        suite.results = [
            TestResult("test_1", True, 100.0),
            TestResult("test_2", True, 150.0),
            TestResult("test_3", False, 200.0),
            TestResult("test_4", True, 100.0, healed=True),
        ]
        return suite
    
    def test_total_tests(self, suite):
        """Test total count."""
        assert suite.total_tests == 4
    
    def test_passed_tests(self, suite):
        """Test passed count."""
        assert suite.passed_tests == 3
    
    def test_failed_tests(self, suite):
        """Test failed count."""
        assert suite.failed_tests == 1
    
    def test_healed_tests(self, suite):
        """Test healed count."""
        assert suite.healed_tests == 1
    
    def test_total_duration(self, suite):
        """Test total duration."""
        assert suite.total_duration_ms == 550.0
    
    def test_pass_rate(self, suite):
        """Test pass rate calculation."""
        assert suite.pass_rate == 75.0
    
    def test_pass_rate_empty(self):
        """Test pass rate with no tests."""
        suite = TestSuiteReport(suite_name="Empty")
        assert suite.pass_rate == 0.0
    
    def test_to_dict(self, suite):
        """Test conversion to dict."""
        data = suite.to_dict()
        
        assert data["suite_name"] == "Login Tests"
        assert data["total_tests"] == 4
        assert len(data["results"]) == 4


class TestReporter:
    """Tests for Reporter class."""
    
    @pytest.fixture
    def temp_dir(self):
        """Create temporary directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def reporter(self, temp_dir):
        """Create reporter."""
        return Reporter(output_dir=str(temp_dir), suite_name="Test Suite")
    
    def test_add_result(self, reporter):
        """Test adding result."""
        result = TestResult("test_1", True, 100.0)
        
        reporter.add_result(result)
        
        assert reporter.get_report().total_tests == 1
    
    def test_start_end_suite(self, reporter):
        """Test starting and ending suite."""
        reporter.start_suite()
        
        assert reporter.get_report().start_time is not None
        
        reporter.end_suite()
        
        assert reporter.get_report().end_time is not None
    
    @pytest.mark.asyncio
    async def test_save_json_report(self, reporter, temp_dir):
        """Test saving JSON report."""
        reporter.add_result(TestResult("test_1", True, 100.0))
        
        path = await reporter.save_report(ReportFormat.JSON)
        
        assert path.endswith(".json")
        assert Path(path).exists()
        
        with open(path) as f:
            data = json.load(f)
        
        assert data["suite_name"] == "Test Suite"
        assert data["total_tests"] == 1
    
    @pytest.mark.asyncio
    async def test_save_html_report(self, reporter, temp_dir):
        """Test saving HTML report."""
        reporter.add_result(TestResult("test_1", True, 100.0))
        reporter.add_result(TestResult("test_2", False, 150.0))
        
        path = await reporter.save_report(ReportFormat.HTML)
        
        assert path.endswith(".html")
        assert Path(path).exists()
        
        with open(path) as f:
            html = f.read()
        
        assert "Test Suite" in html
        assert "test_1" in html
        assert "test_2" in html
    
    @pytest.mark.asyncio
    async def test_console_report(self, reporter, capsys):
        """Test console report."""
        reporter.add_result(TestResult("test_1", True, 100.0))
        
        await reporter.save_report(ReportFormat.CONSOLE)
        
        captured = capsys.readouterr()
        assert "Test Suite" in captured.out
    
    def test_clear(self, reporter):
        """Test clearing results."""
        reporter.add_result(TestResult("test_1", True, 100.0))
        
        reporter.clear()
        
        assert reporter.get_report().total_tests == 0


class TestWebSocketClient:
    """Tests for WebSocketClient class."""
    
    @pytest.mark.asyncio
    async def test_connect_failure(self):
        """Test connection failure handling."""
        client = WebSocketClient("ws://invalid:9999")
        
        result = await client.connect()
        
        assert result is False
        assert client.is_connected is False
    
    @pytest.mark.asyncio
    async def test_send_not_connected(self):
        """Test sending when not connected."""
        client = WebSocketClient("ws://localhost:8080")
        
        result = await client.send({"test": "data"})
        
        assert result is False
    
    @pytest.mark.asyncio
    async def test_send_result_not_connected(self):
        """Test sending result when not connected."""
        client = WebSocketClient("ws://localhost:8080")
        result = TestResult("test", True, 100.0)
        
        sent = await client.send_result(result)
        
        assert sent is False
    
    @pytest.mark.asyncio
    async def test_receive_not_connected(self):
        """Test receiving when not connected."""
        client = WebSocketClient("ws://localhost:8080")
        
        result = await client.receive(timeout=0.1)
        
        assert result is None
    
    @pytest.mark.asyncio
    async def test_context_manager(self):
        """Test async context manager."""
        async with WebSocketClient("ws://invalid:9999") as client:
            assert client is not None


class TestReporterWebSocket:
    """Tests for Reporter WebSocket integration."""
    
    @pytest.fixture
    def reporter(self, tmp_path):
        """Create reporter with WebSocket URL."""
        return Reporter(
            output_dir=str(tmp_path),
            suite_name="Test Suite",
            websocket_url="ws://localhost:8080",
        )
    
    @pytest.mark.asyncio
    async def test_connect_websocket(self, reporter):
        """Test WebSocket connection attempt."""
        result = await reporter.connect_websocket()
        
        # Will fail to connect but shouldn't raise
        assert result is False
    
    @pytest.mark.asyncio
    async def test_stream_result_not_connected(self, reporter):
        """Test streaming result when not connected."""
        result = TestResult("test", True, 100.0)
        
        sent = await reporter.stream_result(result)
        
        assert sent is False
