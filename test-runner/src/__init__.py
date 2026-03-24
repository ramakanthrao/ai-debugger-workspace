"""Test Runner package for AI Debugger.

The Test Runner provides execution and instrumentation for
running tests with CDP integration and self-healing.
"""

from .runner import TestRunner, RunnerConfig, HealingResult
from .cdp_setup import CDPSetup
from .failure_handler import FailureHandler, FailureContext, ConsoleMessage, NetworkFailure
from .reporter import Reporter, TestResult, TestSuiteReport, WebSocketClient, ReportFormat

__version__ = "0.1.0"

__all__ = [
    # Main runner
    "TestRunner",
    "RunnerConfig",
    "HealingResult",
    # CDP setup
    "CDPSetup",
    # Failure handling
    "FailureHandler",
    "FailureContext",
    "ConsoleMessage",
    "NetworkFailure",
    # Reporting
    "Reporter",
    "TestResult",
    "TestSuiteReport",
    "WebSocketClient",
    "ReportFormat",
]
