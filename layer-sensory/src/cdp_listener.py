"""
CDP Event Listener.

Listens to Chrome DevTools Protocol events and emits structured events.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional
from enum import Enum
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
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    source: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert event to dictionary."""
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
    
    Usage:
        listener = CDPListener(cdp_session)
        listener.on_event(my_handler)
        await listener.enable_domain("Runtime")
        await listener.setup_listeners()
    """
    
    def __init__(self, cdp_session):
        """
        Initialize CDP listener.
        
        Args:
            cdp_session: Playwright CDP session or mock session
        """
        self._session = cdp_session
        self._handlers: List[Callable[[CDPEvent], None]] = []
        self._enabled_domains: List[str] = []
    
    @property
    def enabled_domains(self) -> List[str]:
        """Get list of enabled CDP domains."""
        return list(self._enabled_domains)
    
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
    
    def emit_event(self, event: CDPEvent):
        """
        Publicly emit an event (for testing or external use).
        
        Args:
            event: CDPEvent to emit
        """
        self._emit(event)
    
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
        
        # Network requests
        self._session.on("Network.requestWillBeSent", lambda req: self._emit(CDPEvent(
            type=CDPEventType.NETWORK_REQUEST,
            data={
                "request_id": req.get("requestId"),
                "url": req.get("request", {}).get("url"),
                "method": req.get("request", {}).get("method"),
            },
            source="Network.requestWillBeSent",
        )))
        
        # Network responses
        self._session.on("Network.responseReceived", lambda res: self._emit(CDPEvent(
            type=CDPEventType.NETWORK_RESPONSE,
            data={
                "request_id": res.get("requestId"),
                "url": res.get("response", {}).get("url"),
                "status": res.get("response", {}).get("status"),
            },
            source="Network.responseReceived",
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
