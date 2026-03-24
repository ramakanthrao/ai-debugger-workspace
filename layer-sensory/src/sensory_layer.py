"""
Sensory Layer.

Main integration point for CDP event capture and failure detection.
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
        selector = sensory.get_failed_selector()
    """
    
    def __init__(
        self,
        cdp_session,
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize sensory layer.
        
        Args:
            cdp_session: Playwright CDP session or mock session
            config: Optional configuration dict with keys:
                - window_size_ms: Event window size (default: 5000)
                - max_events: Maximum events to retain (default: 1000)
                - timeout_threshold_ms: Timeout detection threshold (default: 30000)
        """
        config = config or {}
        
        self._cdp = CDPListener(cdp_session)
        self._aggregator = EventAggregator(
            window_size_ms=config.get("window_size_ms", 5000),
            max_events=config.get("max_events", 1000),
        )
        self._detector = PatternDetector(
            timeout_threshold_ms=config.get("timeout_threshold_ms", 30000),
        )
        self._failure_handlers: List[Callable[[FailurePattern], None]] = []
        self._started = False
    
    @property
    def is_started(self) -> bool:
        """Check if sensory layer is started."""
        return self._started
    
    @property
    def cdp_listener(self) -> CDPListener:
        """Access the CDP listener."""
        return self._cdp
    
    @property
    def aggregator(self) -> EventAggregator:
        """Access the event aggregator."""
        return self._aggregator
    
    @property
    def detector(self) -> PatternDetector:
        """Access the pattern detector."""
        return self._detector
    
    async def start(self, domains: Optional[List[str]] = None):
        """
        Start the sensory layer.
        
        Args:
            domains: CDP domains to enable (default: Runtime, Console, Network, Debugger)
        """
        if self._started:
            logger.warning("Sensory layer already started")
            return
        
        # Default domains
        if domains is None:
            domains = ["Runtime", "Console", "Network", "Debugger"]
        
        # Enable CDP domains
        for domain in domains:
            await self._cdp.enable_domain(domain)
        
        # Set up event routing
        self._cdp.on_event(self._handle_event)
        await self._cdp.setup_listeners()
        
        # Start event window
        self._aggregator.start_window()
        
        self._started = True
        logger.info("Sensory layer started", domains=domains)
    
    async def stop(self):
        """Stop the sensory layer."""
        if not self._started:
            return
        
        self._aggregator.close_window()
        self._started = False
        logger.info("Sensory layer stopped")
    
    def _handle_event(self, event: CDPEvent):
        """Handle incoming CDP event."""
        self._aggregator.add_event(event)
        
        # Check for immediate failure patterns on exceptions
        if event.type == CDPEventType.EXCEPTION:
            patterns = self._detector.detect([event])
            for pattern in patterns:
                self._emit_failure(pattern)
    
    def _emit_failure(self, pattern: FailurePattern):
        """Emit failure pattern to handlers."""
        logger.debug("Failure detected", pattern_type=pattern.pattern_type)
        for handler in self._failure_handlers:
            try:
                handler(pattern)
            except Exception as e:
                logger.error(f"Failure handler error: {e}")
    
    def on_failure(self, handler: Callable[[FailurePattern], None]):
        """
        Register failure handler.
        
        Args:
            handler: Callback function that receives FailurePattern
        """
        self._failure_handlers.append(handler)
    
    def detect_failures(self) -> List[FailurePattern]:
        """
        Detect failure patterns in captured events.
        
        Returns:
            List of detected failure patterns
        """
        events = self._aggregator.get_events()
        return self._detector.detect(events)
    
    def get_exceptions(self) -> List[CDPEvent]:
        """Get all captured exceptions."""
        return self._aggregator.get_exceptions()
    
    def get_console_errors(self) -> List[CDPEvent]:
        """Get console error events."""
        return self._aggregator.get_console_errors()
    
    def get_network_failures(self) -> List[CDPEvent]:
        """Get network failure events."""
        return self._aggregator.get_network_failures()
    
    def get_failed_selector(self) -> Optional[str]:
        """
        Extract failed selector from events.
        
        Returns:
            Failed selector string or None
        """
        events = self._aggregator.get_events()
        return self._detector.extract_failed_selector(events)
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get event summary.
        
        Returns:
            Summary dictionary with event counts and patterns
        """
        event_summary = self._aggregator.get_summary()
        patterns = self.detect_failures()
        pattern_summary = self._detector.get_pattern_summary(patterns)
        
        return {
            **event_summary,
            "patterns": pattern_summary,
        }
    
    def get_recent_events(self, count: int = 10) -> List[CDPEvent]:
        """
        Get most recent events.
        
        Args:
            count: Number of events to return
            
        Returns:
            List of recent events
        """
        return self._aggregator.get_recent_events(count)
    
    def clear(self):
        """Clear captured events."""
        self._aggregator.clear()
        logger.debug("Cleared sensory layer events")
    
    def inject_event(self, event: CDPEvent):
        """
        Inject an event for testing.
        
        Args:
            event: CDPEvent to inject
        """
        self._handle_event(event)
