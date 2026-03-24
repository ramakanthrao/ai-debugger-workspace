"""
Layer Sensory package.

Provides CDP event capture and failure pattern detection for the AI Debugger.
"""

from .cdp_listener import CDPListener, CDPEvent, CDPEventType
from .event_aggregator import EventAggregator, EventWindow
from .pattern_detector import PatternDetector, FailurePattern
from .sensory_layer import SensoryLayer

__all__ = [
    # Main integration
    "SensoryLayer",
    # CDP Listener
    "CDPListener",
    "CDPEvent",
    "CDPEventType",
    # Event Aggregator
    "EventAggregator",
    "EventWindow",
    # Pattern Detector
    "PatternDetector",
    "FailurePattern",
]
