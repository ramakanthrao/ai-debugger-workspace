# Task 9: Sensory Layer (CDP Integration)

> **Objective**: Create the Sensory Layer for capturing browser events via CDP.
> **Dependencies**: Task 5 (mcp-browser-server)
> **Project Folder**: `layer-sensory/`
> **Estimated Time**: 50 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 5 (Browser CDP MCP) completed and verified
- [ ] `layer-sensory/` folder exists in workspace
- [ ] Understand CDP event domains (Runtime, Console, Network, DOM, Debugger)

### Sub-Tasks
- [ ] **9.1**: Create sensor interface (`sensory_layer.py`)
- [ ] **9.2**: Implement CDP sensor (`cdp_listener.py`)
- [ ] **9.3**: Implement event aggregator (`event_aggregator.py`)
- [ ] **9.4**: Implement pattern detector (`pattern_detector.py`)
- [ ] **9.5**: Add configuration loading from YAML

### Verification
- [ ] Can collect sensory data from CDP events
- [ ] Console logs are captured with timestamps
- [ ] Network failures are detected
- [ ] Exception events are captured with stack traces
- [ ] Pattern detection identifies timeout/selector errors
- [ ] Unit tests pass

### Completion Checklist
- [ ] All source files created
- [ ] Tests written and passing
- [ ] README.md with usage examples
- [ ] Configuration documented in sensory.yaml

---

## 🎯 TASK DESCRIPTION

Create the Sensory Layer that:
1. Captures CDP events (console, exceptions, network, DOM)
2. Monitors runtime errors and stack traces
3. Aggregates events with timestamps
4. Provides real-time event streaming
5. Detects failure patterns

---

## 📁 PROJECT STRUCTURE

```
layer-sensory/
├── src/
│   └── layer_sensory/
│       ├── __init__.py
│       ├── sensory_layer.py
│       ├── cdp_listener.py
│       ├── event_aggregator.py
│       └── pattern_detector.py
├── tests/
│   ├── __init__.py
│   ├── test_sensory_layer.py
│   └── test_pattern_detector.py
├── config/
│   └── sensory.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/sensory.yaml`

```yaml
sensory:
  cdp:
    domains:
      - "Runtime"
      - "Console"
      - "Network"
      - "DOM"
      - "Debugger"
    
    events:
      console: true
      exceptions: true
      network_failures: true
      dom_mutations: true
  
  aggregation:
    window_size_ms: 5000
    max_events: 1000
  
  patterns:
    enabled: true
    timeout_threshold_ms: 30000
```

### `src/cdp_listener.py`

```python
"""
CDP Event Listener.

Listens to Chrome DevTools Protocol events.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
import asyncio
import structlog

logger = structlog.get_logger()


class CDPEventType(str, Enum):
    """CDP event types."""
    CONSOLE = "console"
    EXCEPTION = "exception"
    NETWORK_REQUEST = "network_request"
    NETWORK_RESPONSE = "network_response"
    NETWORK_FAILED = "network_failed"
    DOM_MUTATION = "dom_mutation"
    DEBUGGER_PAUSED = "debugger_paused"


@dataclass
class CDPEvent:
    """A captured CDP event."""
    type: CDPEventType
    data: Dict[str, Any]
    timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    source: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.type.value,
            "data": self.data,
            "timestamp": self.timestamp,
            "source": self.source,
        }


class CDPListener:
    """
    Listens to CDP events from browser.
    
    Wraps CDP session and emits structured events.
    """
    
    def __init__(self, cdp_session):
        """
        Initialize CDP listener.
        
        Args:
            cdp_session: Playwright CDP session
        """
        self._session = cdp_session
        self._handlers: List[Callable[[CDPEvent], None]] = []
        self._enabled_domains: List[str] = []
    
    async def enable_domain(self, domain: str):
        """Enable a CDP domain."""
        await self._session.send(f"{domain}.enable")
        self._enabled_domains.append(domain)
        logger.info(f"Enabled CDP domain: {domain}")
    
    def on_event(self, handler: Callable[[CDPEvent], None]):
        """Register event handler."""
        self._handlers.append(handler)
    
    def _emit(self, event: CDPEvent):
        """Emit event to all handlers."""
        for handler in self._handlers:
            try:
                handler(event)
            except Exception as e:
                logger.error(f"Handler error: {e}")
    
    async def setup_listeners(self):
        """Set up CDP event listeners."""
        
        # Console messages
        self._session.on("Console.messageAdded", lambda msg: self._emit(CDPEvent(
            type=CDPEventType.CONSOLE,
            data={
                "level": msg.get("message", {}).get("level"),
                "text": msg.get("message", {}).get("text"),
                "url": msg.get("message", {}).get("url"),
                "line": msg.get("message", {}).get("line"),
            },
            source="Console.messageAdded",
        )))
        
        # Runtime exceptions
        self._session.on("Runtime.exceptionThrown", lambda exc: self._emit(CDPEvent(
            type=CDPEventType.EXCEPTION,
            data={
                "message": exc.get("exceptionDetails", {}).get("text"),
                "exception": exc.get("exceptionDetails", {}).get("exception", {}),
                "stack_trace": self._extract_stack(exc),
                "line": exc.get("exceptionDetails", {}).get("lineNumber"),
                "column": exc.get("exceptionDetails", {}).get("columnNumber"),
                "url": exc.get("exceptionDetails", {}).get("url"),
            },
            source="Runtime.exceptionThrown",
        )))
        
        # Network failures
        self._session.on("Network.loadingFailed", lambda fail: self._emit(CDPEvent(
            type=CDPEventType.NETWORK_FAILED,
            data={
                "request_id": fail.get("requestId"),
                "error": fail.get("errorText"),
                "canceled": fail.get("canceled", False),
            },
            source="Network.loadingFailed",
        )))
        
        # Debugger paused
        self._session.on("Debugger.paused", lambda paused: self._emit(CDPEvent(
            type=CDPEventType.DEBUGGER_PAUSED,
            data={
                "reason": paused.get("reason"),
                "call_frames": self._extract_call_frames(paused),
            },
            source="Debugger.paused",
        )))
        
        logger.info("CDP listeners set up")
    
    def _extract_stack(self, exc: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract stack trace from exception."""
        details = exc.get("exceptionDetails", {})
        stack = details.get("stackTrace", {}).get("callFrames", [])
        return [
            {
                "function": frame.get("functionName", "<anonymous>"),
                "url": frame.get("url"),
                "line": frame.get("lineNumber"),
                "column": frame.get("columnNumber"),
            }
            for frame in stack
        ]
    
    def _extract_call_frames(self, paused: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract call frames from debugger pause."""
        frames = paused.get("callFrames", [])
        return [
            {
                "function": frame.get("functionName", "<anonymous>"),
                "url": frame.get("url"),
                "line": frame.get("location", {}).get("lineNumber"),
                "scope_chain": [s.get("type") for s in frame.get("scopeChain", [])],
            }
            for frame in frames[:10]  # Limit frames
        ]
```

### `src/event_aggregator.py`

```python
"""
Event Aggregator.

Collects and organizes CDP events.
"""

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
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
        self.events.append(event)
    
    def close(self):
        self.end_time = datetime.utcnow()
    
    @property
    def duration_ms(self) -> float:
        if not self.end_time:
            end = datetime.utcnow()
        else:
            end = self.end_time
        return (end - self.start_time).total_seconds() * 1000


class EventAggregator:
    """
    Aggregates CDP events over time windows.
    
    Provides:
    - Event collection
    - Filtering by type
    - Time-based windowing
    - Summary statistics
    """
    
    def __init__(
        self,
        window_size_ms: int = 5000,
        max_events: int = 1000,
    ):
        self._window_size_ms = window_size_ms
        self._max_events = max_events
        self._events: deque = deque(maxlen=max_events)
        self._current_window: Optional[EventWindow] = None
        self._windows: List[EventWindow] = []
    
    def start_window(self):
        """Start a new event window."""
        if self._current_window:
            self._current_window.close()
            self._windows.append(self._current_window)
        self._current_window = EventWindow(start_time=datetime.utcnow())
    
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
        """Get events with optional filtering."""
        events = list(self._events)
        
        if event_type:
            events = [e for e in events if e.type == event_type]
        
        if since:
            events = [
                e for e in events
                if datetime.fromisoformat(e.timestamp) >= since
            ]
        
        return events[-limit:]
    
    def get_exceptions(self) -> List[CDPEvent]:
        """Get all exception events."""
        return self.get_events(event_type=CDPEventType.EXCEPTION)
    
    def get_console_errors(self) -> List[CDPEvent]:
        """Get console error events."""
        console_events = self.get_events(event_type=CDPEventType.CONSOLE)
        return [e for e in console_events if e.data.get("level") == "error"]
    
    def get_network_failures(self) -> List[CDPEvent]:
        """Get network failure events."""
        return self.get_events(event_type=CDPEventType.NETWORK_FAILED)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get aggregated summary."""
        events = list(self._events)
        
        by_type = {}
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
        }
    
    def clear(self):
        """Clear all events."""
        self._events.clear()
        self._current_window = None
        self._windows.clear()
```

### `src/pattern_detector.py`

```python
"""
Pattern Detector.

Detects failure patterns in events.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import re
import structlog

from .cdp_listener import CDPEvent, CDPEventType

logger = structlog.get_logger()


@dataclass
class FailurePattern:
    """A detected failure pattern."""
    pattern_type: str
    description: str
    events: List[CDPEvent]
    confidence: float
    suggested_action: Optional[str] = None


class PatternDetector:
    """
    Detects common failure patterns in events.
    
    Patterns detected:
    - Selector not found (timeout waiting for selector)
    - Network failures
    - JavaScript errors
    - Assertion failures
    """
    
    SELECTOR_PATTERNS = [
        r"waiting for selector[:\s]+['\"]?([^'\"]+)['\"]?",
        r"selector[:\s]+['\"]?([^'\"]+)['\"]?\s+not found",
        r"locator[:\s]+['\"]?([^'\"]+)['\"]?\s+timed out",
    ]
    
    def detect(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect patterns in events."""
        patterns = []
        
        patterns.extend(self._detect_selector_failures(events))
        patterns.extend(self._detect_network_failures(events))
        patterns.extend(self._detect_js_errors(events))
        
        return patterns
    
    def _detect_selector_failures(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect selector-related failures."""
        patterns = []
        
        exceptions = [e for e in events if e.type == CDPEventType.EXCEPTION]
        
        for exc in exceptions:
            message = exc.data.get("message", "")
            
            for pattern in self.SELECTOR_PATTERNS:
                match = re.search(pattern, message, re.IGNORECASE)
                if match:
                    selector = match.group(1)
                    patterns.append(FailurePattern(
                        pattern_type="selector_not_found",
                        description=f"Selector not found: {selector}",
                        events=[exc],
                        confidence=0.9,
                        suggested_action="heal_selector",
                    ))
                    break
        
        return patterns
    
    def _detect_network_failures(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect network-related failures."""
        network_failures = [e for e in events if e.type == CDPEventType.NETWORK_FAILED]
        
        if len(network_failures) >= 3:
            return [FailurePattern(
                pattern_type="network_issues",
                description=f"Multiple network failures detected ({len(network_failures)})",
                events=network_failures,
                confidence=0.8,
                suggested_action="check_network",
            )]
        
        return []
    
    def _detect_js_errors(self, events: List[CDPEvent]) -> List[FailurePattern]:
        """Detect JavaScript errors."""
        patterns = []
        
        exceptions = [e for e in events if e.type == CDPEventType.EXCEPTION]
        
        for exc in exceptions:
            exception_data = exc.data.get("exception", {})
            class_name = exception_data.get("className", "")
            
            if class_name in ["TypeError", "ReferenceError", "SyntaxError"]:
                patterns.append(FailurePattern(
                    pattern_type="js_error",
                    description=f"{class_name}: {exc.data.get('message', '')}",
                    events=[exc],
                    confidence=0.95,
                    suggested_action="fix_js_error",
                ))
        
        return patterns
    
    def extract_failed_selector(self, events: List[CDPEvent]) -> Optional[str]:
        """Extract the failed selector from events."""
        for exc in events:
            if exc.type != CDPEventType.EXCEPTION:
                continue
            
            message = exc.data.get("message", "")
            
            for pattern in self.SELECTOR_PATTERNS:
                match = re.search(pattern, message, re.IGNORECASE)
                if match:
                    return match.group(1)
        
        return None
```

### `src/sensory_layer.py`

```python
"""
Sensory Layer.

Main integration point for CDP event capture.
"""

from typing import Any, Callable, Dict, List, Optional
import structlog

from .cdp_listener import CDPListener, CDPEvent, CDPEventType
from .event_aggregator import EventAggregator
from .pattern_detector import PatternDetector, FailurePattern

logger = structlog.get_logger()


class SensoryLayer:
    """
    Sensory Layer for browser event capture.
    
    Integrates:
    - CDP event listening
    - Event aggregation
    - Pattern detection
    
    Usage:
        sensory = SensoryLayer(cdp_session)
        await sensory.start()
        # ... run tests ...
        failures = sensory.detect_failures()
    """
    
    def __init__(
        self,
        cdp_session,
        config: Optional[Dict[str, Any]] = None,
    ):
        self._cdp = CDPListener(cdp_session)
        self._aggregator = EventAggregator(
            window_size_ms=config.get("window_size_ms", 5000) if config else 5000,
            max_events=config.get("max_events", 1000) if config else 1000,
        )
        self._detector = PatternDetector()
        self._failure_handlers: List[Callable[[FailurePattern], None]] = []
    
    async def start(self):
        """Start the sensory layer."""
        # Enable CDP domains
        await self._cdp.enable_domain("Runtime")
        await self._cdp.enable_domain("Console")
        await self._cdp.enable_domain("Network")
        await self._cdp.enable_domain("Debugger")
        
        # Set up event routing
        self._cdp.on_event(self._handle_event)
        await self._cdp.setup_listeners()
        
        # Start event window
        self._aggregator.start_window()
        
        logger.info("Sensory layer started")
    
    def _handle_event(self, event: CDPEvent):
        """Handle incoming CDP event."""
        self._aggregator.add_event(event)
        
        # Check for immediate failure patterns
        if event.type == CDPEventType.EXCEPTION:
            patterns = self._detector.detect([event])
            for pattern in patterns:
                self._emit_failure(pattern)
    
    def _emit_failure(self, pattern: FailurePattern):
        """Emit failure pattern to handlers."""
        for handler in self._failure_handlers:
            try:
                handler(pattern)
            except Exception as e:
                logger.error(f"Failure handler error: {e}")
    
    def on_failure(self, handler: Callable[[FailurePattern], None]):
        """Register failure handler."""
        self._failure_handlers.append(handler)
    
    def detect_failures(self) -> List[FailurePattern]:
        """Detect failure patterns in captured events."""
        events = self._aggregator.get_events()
        return self._detector.detect(events)
    
    def get_exceptions(self) -> List[CDPEvent]:
        """Get all captured exceptions."""
        return self._aggregator.get_exceptions()
    
    def get_console_errors(self) -> List[CDPEvent]:
        """Get console error events."""
        return self._aggregator.get_console_errors()
    
    def get_failed_selector(self) -> Optional[str]:
        """Extract failed selector from events."""
        events = self._aggregator.get_events()
        return self._detector.extract_failed_selector(events)
    
    def get_summary(self) -> Dict[str, Any]:
        """Get event summary."""
        return self._aggregator.get_summary()
    
    def clear(self):
        """Clear captured events."""
        self._aggregator.clear()
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `config/sensory.yaml` created
- [ ] `src/cdp_listener.py` with event types and listener
- [ ] `src/event_aggregator.py` with windowing
- [ ] `src/pattern_detector.py` with failure patterns
- [ ] `src/sensory_layer.py` integration
- [ ] Tests passing
- [ ] Can capture and detect events

---

## 🔍 VERIFICATION

```bash
cd sensory-layer
pip install -e .
pytest tests/ -v
python -c "from sensory_layer import SensoryLayer; print('OK')"
```

---

**Next Task**: `task_10_brain_layer.md`
