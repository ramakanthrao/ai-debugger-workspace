"""
Tests for the Sensory Layer.
"""

import pytest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

from src.cdp_listener import CDPListener, CDPEvent, CDPEventType
from src.event_aggregator import EventAggregator, EventWindow
from src.pattern_detector import PatternDetector, FailurePattern
from src.sensory_layer import SensoryLayer


# ============ CDPEvent Tests ============

class TestCDPEvent:
    """Tests for CDPEvent dataclass."""
    
    def test_event_creation(self):
        """Test creating a CDP event."""
        event = CDPEvent(
            type=CDPEventType.CONSOLE,
            data={"level": "error", "text": "Test error"},
            source="Console.messageAdded",
        )
        
        assert event.type == CDPEventType.CONSOLE
        assert event.data["level"] == "error"
        assert event.source == "Console.messageAdded"
        assert event.timestamp is not None
    
    def test_event_to_dict(self):
        """Test converting event to dictionary."""
        event = CDPEvent(
            type=CDPEventType.EXCEPTION,
            data={"message": "Error occurred"},
        )
        
        d = event.to_dict()
        assert d["type"] == "exception"
        assert d["data"]["message"] == "Error occurred"
        assert "timestamp" in d


class TestCDPEventType:
    """Tests for CDPEventType enum."""
    
    def test_event_types(self):
        """Test event type values."""
        assert CDPEventType.CONSOLE.value == "console"
        assert CDPEventType.EXCEPTION.value == "exception"
        assert CDPEventType.NETWORK_FAILED.value == "network_failed"
        assert CDPEventType.DEBUGGER_PAUSED.value == "debugger_paused"


# ============ CDPListener Tests ============

class TestCDPListener:
    """Tests for CDPListener."""
    
    @pytest.fixture
    def mock_session(self):
        """Create a mock CDP session."""
        session = MagicMock()
        session.send = AsyncMock()
        session.on = MagicMock()
        return session
    
    def test_listener_creation(self, mock_session):
        """Test creating CDP listener."""
        listener = CDPListener(mock_session)
        assert listener.enabled_domains == []
    
    @pytest.mark.asyncio
    async def test_enable_domain(self, mock_session):
        """Test enabling a CDP domain."""
        listener = CDPListener(mock_session)
        await listener.enable_domain("Runtime")
        
        mock_session.send.assert_called_with("Runtime.enable")
        assert "Runtime" in listener.enabled_domains
    
    def test_on_event_handler(self, mock_session):
        """Test registering event handler."""
        listener = CDPListener(mock_session)
        events = []
        
        listener.on_event(lambda e: events.append(e))
        
        # Emit an event
        event = CDPEvent(type=CDPEventType.CONSOLE, data={})
        listener.emit_event(event)
        
        assert len(events) == 1
        assert events[0].type == CDPEventType.CONSOLE
    
    @pytest.mark.asyncio
    async def test_setup_listeners(self, mock_session):
        """Test setting up CDP listeners."""
        listener = CDPListener(mock_session)
        await listener.setup_listeners()
        
        # Verify listeners were registered
        assert mock_session.on.call_count >= 4  # At least 4 event types


# ============ EventWindow Tests ============

class TestEventWindow:
    """Tests for EventWindow."""
    
    def test_window_creation(self):
        """Test creating an event window."""
        window = EventWindow(start_time=datetime.now(timezone.utc))
        assert window.event_count == 0
        assert window.end_time is None
    
    def test_add_event(self):
        """Test adding events to window."""
        window = EventWindow(start_time=datetime.now(timezone.utc))
        event = CDPEvent(type=CDPEventType.CONSOLE, data={})
        
        window.add(event)
        
        assert window.event_count == 1
    
    def test_close_window(self):
        """Test closing a window."""
        window = EventWindow(start_time=datetime.now(timezone.utc))
        window.close()
        
        assert window.end_time is not None
    
    def test_duration_ms(self):
        """Test window duration calculation."""
        window = EventWindow(start_time=datetime.now(timezone.utc))
        # Duration should be positive
        assert window.duration_ms >= 0


# ============ EventAggregator Tests ============

class TestEventAggregator:
    """Tests for EventAggregator."""
    
    def test_aggregator_creation(self):
        """Test creating an aggregator."""
        aggregator = EventAggregator()
        assert aggregator.event_count == 0
    
    def test_add_event(self):
        """Test adding events."""
        aggregator = EventAggregator()
        event = CDPEvent(type=CDPEventType.CONSOLE, data={})
        
        aggregator.add_event(event)
        
        assert aggregator.event_count == 1
    
    def test_start_window(self):
        """Test starting event window."""
        aggregator = EventAggregator()
        aggregator.start_window()
        
        # Add event
        event = CDPEvent(type=CDPEventType.CONSOLE, data={})
        aggregator.add_event(event)
        
        summary = aggregator.get_summary()
        assert summary["current_window_duration_ms"] >= 0
    
    def test_get_events_by_type(self):
        """Test filtering events by type."""
        aggregator = EventAggregator()
        
        aggregator.add_event(CDPEvent(type=CDPEventType.CONSOLE, data={}))
        aggregator.add_event(CDPEvent(type=CDPEventType.EXCEPTION, data={}))
        aggregator.add_event(CDPEvent(type=CDPEventType.CONSOLE, data={}))
        
        console_events = aggregator.get_events(event_type=CDPEventType.CONSOLE)
        assert len(console_events) == 2
    
    def test_get_exceptions(self):
        """Test getting exception events."""
        aggregator = EventAggregator()
        
        aggregator.add_event(CDPEvent(type=CDPEventType.EXCEPTION, data={"message": "Error"}))
        aggregator.add_event(CDPEvent(type=CDPEventType.CONSOLE, data={}))
        
        exceptions = aggregator.get_exceptions()
        assert len(exceptions) == 1
    
    def test_get_console_errors(self):
        """Test getting console error events."""
        aggregator = EventAggregator()
        
        aggregator.add_event(CDPEvent(type=CDPEventType.CONSOLE, data={"level": "error"}))
        aggregator.add_event(CDPEvent(type=CDPEventType.CONSOLE, data={"level": "info"}))
        
        errors = aggregator.get_console_errors()
        assert len(errors) == 1
    
    def test_get_network_failures(self):
        """Test getting network failure events."""
        aggregator = EventAggregator()
        
        aggregator.add_event(CDPEvent(type=CDPEventType.NETWORK_FAILED, data={"error": "Timeout"}))
        
        failures = aggregator.get_network_failures()
        assert len(failures) == 1
    
    def test_get_summary(self):
        """Test getting summary."""
        aggregator = EventAggregator()
        
        aggregator.add_event(CDPEvent(type=CDPEventType.CONSOLE, data={"level": "error"}))
        aggregator.add_event(CDPEvent(type=CDPEventType.EXCEPTION, data={}))
        
        summary = aggregator.get_summary()
        
        assert summary["total_events"] == 2
        assert summary["console_errors"] == 1
        assert summary["exceptions"] == 1
    
    def test_clear(self):
        """Test clearing events."""
        aggregator = EventAggregator()
        aggregator.add_event(CDPEvent(type=CDPEventType.CONSOLE, data={}))
        
        aggregator.clear()
        
        assert aggregator.event_count == 0


# ============ PatternDetector Tests ============

class TestPatternDetector:
    """Tests for PatternDetector."""
    
    def test_detector_creation(self):
        """Test creating a pattern detector."""
        detector = PatternDetector()
        assert detector is not None
    
    def test_detect_selector_failure(self):
        """Test detecting selector not found."""
        detector = PatternDetector()
        
        events = [
            CDPEvent(
                type=CDPEventType.EXCEPTION,
                data={"message": "waiting for selector: '.submit-btn' timed out"},
            )
        ]
        
        patterns = detector.detect(events)
        
        assert len(patterns) >= 1
        selector_patterns = [p for p in patterns if p.pattern_type == "selector_not_found"]
        assert len(selector_patterns) == 1
        assert ".submit-btn" in selector_patterns[0].metadata.get("selector", "")
    
    def test_detect_network_failures(self):
        """Test detecting network failures."""
        detector = PatternDetector()
        
        events = [
            CDPEvent(type=CDPEventType.NETWORK_FAILED, data={"error": "Connection refused"}),
            CDPEvent(type=CDPEventType.NETWORK_FAILED, data={"error": "Timeout"}),
            CDPEvent(type=CDPEventType.NETWORK_FAILED, data={"error": "DNS error"}),
        ]
        
        patterns = detector.detect(events)
        
        network_patterns = [p for p in patterns if p.pattern_type == "network_issues"]
        assert len(network_patterns) == 1
        assert network_patterns[0].metadata["failure_count"] == 3
    
    def test_detect_js_errors(self):
        """Test detecting JavaScript errors."""
        detector = PatternDetector()
        
        events = [
            CDPEvent(
                type=CDPEventType.EXCEPTION,
                data={
                    "message": "Cannot read property 'x' of undefined",
                    "exception": {"className": "TypeError"},
                },
            )
        ]
        
        patterns = detector.detect(events)
        
        js_patterns = [p for p in patterns if p.pattern_type == "js_error"]
        assert len(js_patterns) == 1
        assert js_patterns[0].metadata["error_class"] == "TypeError"
    
    def test_detect_timeout_errors(self):
        """Test detecting timeout errors."""
        detector = PatternDetector()
        
        events = [
            CDPEvent(
                type=CDPEventType.EXCEPTION,
                data={"message": "TimeoutError: timeout 30000ms exceeded"},
            )
        ]
        
        patterns = detector.detect(events)
        
        timeout_patterns = [p for p in patterns if p.pattern_type == "timeout"]
        assert len(timeout_patterns) == 1
    
    def test_extract_failed_selector(self):
        """Test extracting failed selector."""
        detector = PatternDetector()
        
        events = [
            CDPEvent(
                type=CDPEventType.EXCEPTION,
                data={"message": "waiting for selector: '#login-button'"},
            )
        ]
        
        selector = detector.extract_failed_selector(events)
        assert selector == "#login-button"
    
    def test_extract_failed_selector_none(self):
        """Test extracting selector when none found."""
        detector = PatternDetector()
        
        events = [
            CDPEvent(
                type=CDPEventType.CONSOLE,
                data={"text": "Some log message"},
            )
        ]
        
        selector = detector.extract_failed_selector(events)
        assert selector is None
    
    def test_get_pattern_summary(self):
        """Test getting pattern summary."""
        detector = PatternDetector()
        
        patterns = [
            FailurePattern(
                pattern_type="selector_not_found",
                description="Test",
                confidence=0.9,
                metadata={"selector": ".btn"},
            ),
            FailurePattern(
                pattern_type="js_error",
                description="Test",
                confidence=0.95,
            ),
        ]
        
        summary = detector.get_pattern_summary(patterns)
        
        assert summary["total_patterns"] == 2
        assert summary["high_confidence"] == 2
        assert ".btn" in summary["selectors"]


# ============ SensoryLayer Tests ============

class TestSensoryLayer:
    """Tests for SensoryLayer."""
    
    @pytest.fixture
    def mock_session(self):
        """Create a mock CDP session."""
        session = MagicMock()
        session.send = AsyncMock()
        session.on = MagicMock()
        return session
    
    def test_sensory_layer_creation(self, mock_session):
        """Test creating sensory layer."""
        sensory = SensoryLayer(mock_session)
        
        assert sensory.is_started is False
    
    @pytest.mark.asyncio
    async def test_start(self, mock_session):
        """Test starting sensory layer."""
        sensory = SensoryLayer(mock_session)
        await sensory.start()
        
        assert sensory.is_started is True
        assert len(sensory.cdp_listener.enabled_domains) >= 4
    
    @pytest.mark.asyncio
    async def test_stop(self, mock_session):
        """Test stopping sensory layer."""
        sensory = SensoryLayer(mock_session)
        await sensory.start()
        await sensory.stop()
        
        assert sensory.is_started is False
    
    def test_inject_event(self, mock_session):
        """Test injecting events for testing."""
        sensory = SensoryLayer(mock_session)
        
        event = CDPEvent(
            type=CDPEventType.EXCEPTION,
            data={"message": "Test error"},
        )
        sensory.inject_event(event)
        
        exceptions = sensory.get_exceptions()
        assert len(exceptions) == 1
    
    def test_detect_failures(self, mock_session):
        """Test detecting failures."""
        sensory = SensoryLayer(mock_session)
        
        sensory.inject_event(CDPEvent(
            type=CDPEventType.EXCEPTION,
            data={"message": "waiting for selector: '.test-btn'"},
        ))
        
        failures = sensory.detect_failures()
        
        assert len(failures) >= 1
    
    def test_get_failed_selector(self, mock_session):
        """Test getting failed selector."""
        sensory = SensoryLayer(mock_session)
        
        sensory.inject_event(CDPEvent(
            type=CDPEventType.EXCEPTION,
            data={"message": "waiting for selector: '.broken-selector'"},
        ))
        
        selector = sensory.get_failed_selector()
        assert selector == ".broken-selector"
    
    def test_on_failure_handler(self, mock_session):
        """Test failure handler callback."""
        sensory = SensoryLayer(mock_session)
        failures_received = []
        
        sensory.on_failure(lambda p: failures_received.append(p))
        
        # Inject an exception event
        sensory.inject_event(CDPEvent(
            type=CDPEventType.EXCEPTION,
            data={"message": "waiting for selector: '.test'"},
        ))
        
        assert len(failures_received) >= 1
    
    def test_get_summary(self, mock_session):
        """Test getting summary."""
        sensory = SensoryLayer(mock_session)
        
        sensory.inject_event(CDPEvent(type=CDPEventType.CONSOLE, data={"level": "error"}))
        sensory.inject_event(CDPEvent(type=CDPEventType.NETWORK_FAILED, data={}))
        
        summary = sensory.get_summary()
        
        assert summary["total_events"] == 2
        assert "patterns" in summary
    
    def test_get_recent_events(self, mock_session):
        """Test getting recent events."""
        sensory = SensoryLayer(mock_session)
        
        for i in range(15):
            sensory.inject_event(CDPEvent(
                type=CDPEventType.CONSOLE,
                data={"index": i},
            ))
        
        recent = sensory.get_recent_events(5)
        assert len(recent) == 5
    
    def test_clear(self, mock_session):
        """Test clearing events."""
        sensory = SensoryLayer(mock_session)
        
        sensory.inject_event(CDPEvent(type=CDPEventType.CONSOLE, data={}))
        sensory.clear()
        
        assert sensory.aggregator.event_count == 0
    
    def test_config_options(self, mock_session):
        """Test configuration options."""
        config = {
            "window_size_ms": 10000,
            "max_events": 500,
            "timeout_threshold_ms": 60000,
        }
        sensory = SensoryLayer(mock_session, config=config)
        
        assert sensory.aggregator._window_size_ms == 10000
        assert sensory.aggregator._max_events == 500
