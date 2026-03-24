"""
Event Aggregator.

Collects and organizes CDP events with time-based windowing.
"""

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import structlog

from .cdp_listener import CDPEvent, CDPEventType

logger = structlog.get_logger()


@dataclass
class EventWindow:
    """A time window of events."""
    
    start_time: datetime
    end_time: Optional[datetime] = None
    events: List[CDPEvent] = field(default_factory=list)
    
    def add(self, event: CDPEvent):
        """Add an event to this window."""
        self.events.append(event)
    
    def close(self):
        """Close this window."""
        self.end_time = datetime.now(timezone.utc)
    
    @property
    def duration_ms(self) -> float:
        """Get window duration in milliseconds."""
        if not self.end_time:
            end = datetime.now(timezone.utc)
        else:
            end = self.end_time
        return (end - self.start_time).total_seconds() * 1000
    
    @property
    def event_count(self) -> int:
        """Get number of events in window."""
        return len(self.events)


class EventAggregator:
    """
    Aggregates CDP events over time windows.
    
    Provides:
    - Event collection
    - Filtering by type
    - Time-based windowing
    - Summary statistics
    
    Usage:
        aggregator = EventAggregator()
        aggregator.start_window()
        aggregator.add_event(event)
        summary = aggregator.get_summary()
    """
    
    def __init__(
        self,
        window_size_ms: int = 5000,
        max_events: int = 1000,
    ):
        """
        Initialize event aggregator.
        
        Args:
            window_size_ms: Time window size in milliseconds
            max_events: Maximum events to retain
        """
        self._window_size_ms = window_size_ms
        self._max_events = max_events
        self._events: deque = deque(maxlen=max_events)
        self._current_window: Optional[EventWindow] = None
        self._windows: List[EventWindow] = []
    
    @property
    def event_count(self) -> int:
        """Get total event count."""
        return len(self._events)
    
    def start_window(self):
        """Start a new event window."""
        if self._current_window:
            self._current_window.close()
            self._windows.append(self._current_window)
        self._current_window = EventWindow(start_time=datetime.now(timezone.utc))
        logger.debug("Started new event window")
    
    def close_window(self):
        """Close the current event window."""
        if self._current_window:
            self._current_window.close()
            self._windows.append(self._current_window)
            self._current_window = None
            logger.debug("Closed event window")
    
    def add_event(self, event: CDPEvent):
        """Add an event to the aggregator."""
        self._events.append(event)
        if self._current_window:
            self._current_window.add(event)
    
    def get_events(
        self,
        event_type: Optional[CDPEventType] = None,
        since: Optional[datetime] = None,
        limit: int = 100,
    ) -> List[CDPEvent]:
        """
        Get events with optional filtering.
        
        Args:
            event_type: Filter by event type
            since: Filter events after this time
            limit: Maximum events to return
            
        Returns:
            List of matching events
        """
        events = list(self._events)
        
        if event_type:
            events = [e for e in events if e.type == event_type]
        
        if since:
            events = [
                e for e in events
                if datetime.fromisoformat(e.timestamp.replace('Z', '+00:00')) >= since
            ]
        
        return events[-limit:]
    
    def get_exceptions(self) -> List[CDPEvent]:
        """Get all exception events."""
        return self.get_events(event_type=CDPEventType.EXCEPTION)
    
    def get_console_errors(self) -> List[CDPEvent]:
        """Get console error events."""
        console_events = self.get_events(event_type=CDPEventType.CONSOLE)
        return [e for e in console_events if e.data.get("level") == "error"]
    
    def get_console_warnings(self) -> List[CDPEvent]:
        """Get console warning events."""
        console_events = self.get_events(event_type=CDPEventType.CONSOLE)
        return [e for e in console_events if e.data.get("level") == "warning"]
    
    def get_network_failures(self) -> List[CDPEvent]:
        """Get network failure events."""
        return self.get_events(event_type=CDPEventType.NETWORK_FAILED)
    
    def get_network_requests(self) -> List[CDPEvent]:
        """Get network request events."""
        return self.get_events(event_type=CDPEventType.NETWORK_REQUEST)
    
    def get_debugger_pauses(self) -> List[CDPEvent]:
        """Get debugger pause events."""
        return self.get_events(event_type=CDPEventType.DEBUGGER_PAUSED)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get aggregated summary."""
        events = list(self._events)
        
        by_type: Dict[str, int] = {}
        for event in events:
            event_type = event.type.value
            by_type[event_type] = by_type.get(event_type, 0) + 1
        
        return {
            "total_events": len(events),
            "by_type": by_type,
            "exceptions": len(self.get_exceptions()),
            "console_errors": len(self.get_console_errors()),
            "network_failures": len(self.get_network_failures()),
            "current_window_duration_ms": (
                self._current_window.duration_ms if self._current_window else 0
            ),
            "windows_count": len(self._windows),
        }
    
    def get_recent_events(self, count: int = 10) -> List[CDPEvent]:
        """Get most recent events."""
        events = list(self._events)
        return events[-count:]
    
    def clear(self):
        """Clear all events."""
        self._events.clear()
        self._current_window = None
        self._windows.clear()
        logger.debug("Cleared all events")
