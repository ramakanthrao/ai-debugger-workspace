# Task 20: Debug-Aware Agent Implementation

> **Project**: `debug-aware-agent/`
> **Purpose**: Extended AI Sidecar Agent with multi-point breakpoint capabilities
> **Dependencies**: Task 15 (AI Sidecar Agent), Task 19 (Debugging Engine)
> **Estimated Time**: 50 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 15 (AI Sidecar Agent) completed
- [ ] Task 19 (Debugging Engine) completed
- [ ] `debug-aware-agent/` folder exists

### Sub-Tasks
- [ ] **20.1**: Extend AISidecarAgent with debugging capabilities
- [ ] **20.2**: Integrate BreakpointManager for multi-point analysis
- [ ] **20.3**: Integrate StackAnalyzer for root cause detection
- [ ] **20.4**: Implement debug workflow handlers

### Verification
- [ ] Agent can set breakpoints on failure
- [ ] Captures and compares call stacks
- [ ] Generates root cause analysis from stack comparison
- [ ] Produces enhanced fix recommendations

---

## 🎯 OBJECTIVE

Extend the AI Sidecar Agent with advanced debugging capabilities:
1. Automatic breakpoint setting around failure points
2. Multi-point stack capture for comparison
3. Execution path analysis for root cause identification
4. Enhanced fix generation using debugging insights

---

## 📁 FILE STRUCTURE

```
debug-aware-agent/
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── debug_aware_agent/
│       ├── __init__.py
│       ├── agent.py              # DebugAwareSidecarAgent
│       ├── debug_workflow.py     # Debug session workflow
│       └── analysis_enhancer.py  # Stack-enhanced analysis
└── tests/
    ├── __init__.py
    └── test_debug_agent.py
```

---

## 🔧 IMPLEMENTATION

### 20.1 Debug-Aware Sidecar Agent (src/debug_aware_agent/agent.py)

```python
"""
Debug-Aware Sidecar Agent.

Extends AISidecarAgent with multi-point breakpoint debugging
for enhanced root cause analysis.
"""

from typing import Any, Dict, List, Optional
import asyncio
import json
import logging

# Import from ai-sidecar-agent project
from ai_sidecar_agent import AISidecarAgent

# Import from debugging-engine project
from debugging_engine.breakpoint_manager import (
    BreakpointManager,
    ErrorPattern,
    CapturedStack
)
from debugging_engine.stack_analyzer import StackAnalyzer, StackAnalysisResult
from debugging_engine.cdp_client import CDPClient

logger = logging.getLogger(__name__)


class DebugAwareSidecarAgent(AISidecarAgent):
    """
    Extended AI Sidecar Agent with debugging capabilities.
    
    Adds:
    - Multi-point breakpoint setting
    - Call stack capture and comparison
    - Stack-based root cause analysis
    - Enhanced fix recommendations
    """
    
    def __init__(self):
        super().__init__()
        
        # Debug components (initialized when CDP session available)
        self.cdp_client: Optional[CDPClient] = None
        self.breakpoint_manager: Optional[BreakpointManager] = None
        self.stack_analyzer = StackAnalyzer()
        
        # Debug session state
        self.debug_sessions: Dict[str, Dict[str, Any]] = {}
        self.auto_debug = True  # Auto-enable debugging on failure
        
        logger.info("Debug-Aware Sidecar Agent initialized")
    
    async def attach_cdp_session(self, cdp_session):
        """Attach CDP session for debugging."""
        self.cdp_client = CDPClient(cdp_session)
        await self.cdp_client.enable()
        self.breakpoint_manager = BreakpointManager(self.cdp_client)
        
        # Set up pause handler
        cdp_session.on("Debugger.paused", self._on_debugger_paused)
        
        logger.info("CDP session attached for debugging")
    
    async def _on_debugger_paused(self, event: Dict[str, Any]):
        """Handle debugger pause event."""
        # Find which bug session this belongs to
        for bug_id, session in self.debug_sessions.items():
            if session.get("active"):
                await self.breakpoint_manager.capture_stack_at_pause(bug_id, event)
                break
        
        # Resume execution after capture
        await self.cdp_client.resume()
    
    async def _handle_failure_analysis(
        self, 
        client_id: str, 
        data: Dict[str, Any]
    ) -> Optional[Dict]:
        """
        Enhanced failure analysis with debugging.
        
        Extends parent method to add:
        1. Error pattern detection
        2. Multi-point breakpoint setting
        3. Stack capture and analysis
        4. Enhanced fix generation
        """
        bug_id = data.get("bugId", f"debug_{client_id}")
        logger.info(f"=== DEBUG-AWARE FAILURE ANALYSIS: {bug_id} ===")
        
        # Start debug session
        self.debug_sessions[bug_id] = {
            "active": True,
            "client_id": client_id,
            "data": data,
            "stacks": []
        }
        
        # Detect error pattern
        error_message = data.get("errorMessage", "")
        error_pattern = self._detect_error_pattern(error_message)
        
        # Extract critical line from stack trace
        critical_line = self._extract_critical_line(data.get("jsStackFrames", []))
        
        # Set multi-point breakpoints if CDP available
        stack_analysis = None
        if self.breakpoint_manager and critical_line:
            logger.info(f"Setting breakpoints around line {critical_line}")
            
            await self.breakpoint_manager.set_multi_point_breakpoints(
                error_pattern=error_pattern,
                critical_line=critical_line
            )
            
            # Request re-run to capture stacks
            # (In practice, this would trigger test re-execution)
            
            # Analyze captured stacks
            stacks = self.breakpoint_manager.get_captured_stacks(bug_id)
            if stacks:
                stack_analysis = self.stack_analyzer.compare_stacks(stacks)
                logger.info(f"Stack analysis: {stack_analysis.recommendations}")
        
        # Enhance context with stack analysis
        enhanced_data = {**data}
        if stack_analysis:
            enhanced_data["stack_analysis"] = {
                "depth_variation": stack_analysis.depth_variation,
                "function_analysis": stack_analysis.function_analysis,
                "async_detected": stack_analysis.async_detected,
                "recommendations": stack_analysis.recommendations
            }
        
        # Call parent failure analysis with enhanced context
        result = await super()._handle_failure_analysis(client_id, enhanced_data)
        
        # Clean up breakpoints
        if self.breakpoint_manager:
            await self.breakpoint_manager.clear_breakpoints()
        
        # End debug session
        self.debug_sessions[bug_id]["active"] = False
        
        # Enhance result with debug insights
        if result and stack_analysis:
            result["params"]["debug_insights"] = {
                "breakpoints_set": True,
                "stacks_captured": stack_analysis.stack_count,
                "recommendations": stack_analysis.recommendations,
                "anomalies": stack_analysis.anomalies
            }
        
        return result
    
    def _detect_error_pattern(self, error_message: str) -> ErrorPattern:
        """Detect error pattern from message."""
        error_lower = error_message.lower()
        
        if "selector" in error_lower or "element" in error_lower:
            return ErrorPattern.SELECTOR_NOT_FOUND
        elif "validation" in error_lower:
            return ErrorPattern.VALIDATION_ERROR
        elif "async" in error_lower or "promise" in error_lower:
            return ErrorPattern.ASYNC_ERROR
        elif "interactable" in error_lower or "click" in error_lower:
            return ErrorPattern.ELEMENT_NOT_INTERACTABLE
        elif "timeout" in error_lower:
            return ErrorPattern.TIMEOUT
        else:
            return ErrorPattern.SELECTOR_NOT_FOUND  # Default
    
    def _extract_critical_line(
        self, 
        stack_frames: List[Dict[str, Any]]
    ) -> Optional[int]:
        """Extract the most likely critical line from stack frames."""
        if not stack_frames:
            return None
        
        # Look for first non-library frame
        for frame in stack_frames:
            url = frame.get("url", "")
            # Skip node_modules, playwright internal, etc.
            if "node_modules" not in url and "playwright" not in url:
                return frame.get("lineNumber")
        
        # Fallback to first frame
        return stack_frames[0].get("lineNumber")
    
    async def start_debug_session(
        self,
        bug_id: str,
        critical_line: int,
        file_pattern: str = "*"
    ) -> Dict[str, Any]:
        """
        Manually start a debug session.
        
        Args:
            bug_id: Bug identifier
            critical_line: Line to set breakpoints around
            file_pattern: File pattern for breakpoints
        
        Returns:
            Session info
        """
        if not self.breakpoint_manager:
            return {"error": "No CDP session attached"}
        
        self.debug_sessions[bug_id] = {
            "active": True,
            "critical_line": critical_line,
            "file_pattern": file_pattern,
            "stacks": []
        }
        
        bp_ids = await self.breakpoint_manager.set_multi_point_breakpoints(
            error_pattern=ErrorPattern.SELECTOR_NOT_FOUND,
            critical_line=critical_line,
            file_pattern=file_pattern
        )
        
        return {
            "bug_id": bug_id,
            "breakpoints": len(bp_ids),
            "critical_line": critical_line,
            "status": "active"
        }
    
    async def end_debug_session(self, bug_id: str) -> Dict[str, Any]:
        """
        End a debug session and get analysis.
        
        Args:
            bug_id: Bug identifier
        
        Returns:
            Analysis results
        """
        if bug_id not in self.debug_sessions:
            return {"error": "Session not found"}
        
        # Get captured stacks
        stacks = self.breakpoint_manager.get_captured_stacks(bug_id)
        
        # Analyze
        analysis = self.stack_analyzer.compare_stacks(stacks)
        
        # Clean up
        await self.breakpoint_manager.clear_breakpoints()
        self.breakpoint_manager.clear_captured_stacks(bug_id)
        del self.debug_sessions[bug_id]
        
        return {
            "bug_id": bug_id,
            "stacks_captured": analysis.stack_count,
            "depth_variation": analysis.depth_variation,
            "function_analysis": analysis.function_analysis,
            "async_detected": analysis.async_detected,
            "anomalies": analysis.anomalies,
            "recommendations": analysis.recommendations
        }
    
    def get_debug_tools(self) -> List[Dict[str, Any]]:
        """Get additional debug tools for LLM."""
        return [
            {
                "name": "start_debug_session",
                "description": "Start a debug session with multi-point breakpoints",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "bug_id": {"type": "string"},
                        "critical_line": {"type": "integer"},
                        "file_pattern": {"type": "string"}
                    },
                    "required": ["bug_id", "critical_line"]
                }
            },
            {
                "name": "end_debug_session",
                "description": "End debug session and get stack analysis",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "bug_id": {"type": "string"}
                    },
                    "required": ["bug_id"]
                }
            },
            {
                "name": "analyze_stacks",
                "description": "Analyze captured call stacks for patterns",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "bug_id": {"type": "string"}
                    },
                    "required": ["bug_id"]
                }
            }
        ]


# Entry point
async def main():
    agent = DebugAwareSidecarAgent()
    await agent.start()

if __name__ == "__main__":
    asyncio.run(main())
```

### 20.2 Debug Workflow (src/debug_aware_agent/debug_workflow.py)

```python
"""Debug session workflow management."""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class DebugPhase(Enum):
    """Phases of a debug session."""
    INIT = "init"
    BREAKPOINTS_SET = "breakpoints_set"
    CAPTURING = "capturing"
    ANALYZING = "analyzing"
    COMPLETE = "complete"
    FAILED = "failed"


@dataclass
class DebugSession:
    """A debug session for a bug."""
    bug_id: str
    phase: DebugPhase = DebugPhase.INIT
    critical_line: Optional[int] = None
    file_pattern: str = "*"
    breakpoint_ids: List[str] = field(default_factory=list)
    captured_stacks: int = 0
    analysis_result: Optional[Dict[str, Any]] = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    error: Optional[str] = None


class DebugWorkflow:
    """
    Manages the debug workflow phases.
    
    Workflow:
    1. INIT: Session created
    2. BREAKPOINTS_SET: Multi-point breakpoints placed
    3. CAPTURING: Waiting for execution to hit breakpoints
    4. ANALYZING: Comparing captured stacks
    5. COMPLETE: Analysis done, recommendations ready
    """
    
    def __init__(self):
        self.sessions: Dict[str, DebugSession] = {}
    
    def create_session(
        self,
        bug_id: str,
        critical_line: int,
        file_pattern: str = "*"
    ) -> DebugSession:
        """Create a new debug session."""
        session = DebugSession(
            bug_id=bug_id,
            critical_line=critical_line,
            file_pattern=file_pattern
        )
        self.sessions[bug_id] = session
        logger.info(f"Created debug session: {bug_id}")
        return session
    
    def advance_phase(
        self,
        bug_id: str,
        breakpoint_ids: Optional[List[str]] = None,
        stacks_captured: Optional[int] = None,
        analysis: Optional[Dict[str, Any]] = None,
        error: Optional[str] = None
    ) -> DebugSession:
        """Advance session to next phase."""
        session = self.sessions.get(bug_id)
        if not session:
            raise ValueError(f"Session not found: {bug_id}")
        
        if error:
            session.phase = DebugPhase.FAILED
            session.error = error
            return session
        
        if session.phase == DebugPhase.INIT and breakpoint_ids:
            session.phase = DebugPhase.BREAKPOINTS_SET
            session.breakpoint_ids = breakpoint_ids
        
        elif session.phase == DebugPhase.BREAKPOINTS_SET:
            session.phase = DebugPhase.CAPTURING
        
        elif session.phase == DebugPhase.CAPTURING and stacks_captured:
            session.phase = DebugPhase.ANALYZING
            session.captured_stacks = stacks_captured
        
        elif session.phase == DebugPhase.ANALYZING and analysis:
            session.phase = DebugPhase.COMPLETE
            session.analysis_result = analysis
        
        logger.info(f"Session {bug_id} advanced to {session.phase.value}")
        return session
    
    def get_session(self, bug_id: str) -> Optional[DebugSession]:
        """Get a debug session."""
        return self.sessions.get(bug_id)
    
    def end_session(self, bug_id: str) -> Optional[DebugSession]:
        """End and remove a session."""
        return self.sessions.pop(bug_id, None)
    
    def get_active_sessions(self) -> List[DebugSession]:
        """Get all active sessions."""
        return [
            s for s in self.sessions.values()
            if s.phase not in [DebugPhase.COMPLETE, DebugPhase.FAILED]
        ]
```

### 20.3 Unit Tests (tests/test_debug_agent.py)

```python
"""Unit tests for Debug-Aware Agent."""
import pytest
from unittest.mock import AsyncMock, MagicMock

from debug_aware_agent.agent import DebugAwareSidecarAgent
from debug_aware_agent.debug_workflow import DebugWorkflow, DebugPhase


class TestDebugWorkflow:
    def test_create_session(self):
        workflow = DebugWorkflow()
        session = workflow.create_session("BUG-123", critical_line=47)
        
        assert session.bug_id == "BUG-123"
        assert session.critical_line == 47
        assert session.phase == DebugPhase.INIT
    
    def test_advance_phases(self):
        workflow = DebugWorkflow()
        session = workflow.create_session("BUG-123", critical_line=47)
        
        # Advance to BREAKPOINTS_SET
        session = workflow.advance_phase("BUG-123", breakpoint_ids=["bp1", "bp2"])
        assert session.phase == DebugPhase.BREAKPOINTS_SET
        
        # Advance to CAPTURING
        session = workflow.advance_phase("BUG-123")
        assert session.phase == DebugPhase.CAPTURING
        
        # Advance to ANALYZING
        session = workflow.advance_phase("BUG-123", stacks_captured=5)
        assert session.phase == DebugPhase.ANALYZING
        
        # Advance to COMPLETE
        session = workflow.advance_phase("BUG-123", analysis={"recommendations": []})
        assert session.phase == DebugPhase.COMPLETE
    
    def test_error_handling(self):
        workflow = DebugWorkflow()
        workflow.create_session("BUG-123", critical_line=47)
        
        session = workflow.advance_phase("BUG-123", error="CDP connection failed")
        assert session.phase == DebugPhase.FAILED
        assert session.error == "CDP connection failed"


class TestDebugAwareAgent:
    @pytest.fixture
    def agent(self):
        return DebugAwareSidecarAgent()
    
    def test_detect_error_pattern_selector(self, agent):
        from debugging_engine.breakpoint_manager import ErrorPattern
        
        pattern = agent._detect_error_pattern("No element matches selector '#btn'")
        assert pattern == ErrorPattern.SELECTOR_NOT_FOUND
    
    def test_detect_error_pattern_timeout(self, agent):
        from debugging_engine.breakpoint_manager import ErrorPattern
        
        pattern = agent._detect_error_pattern("Timeout 5000ms exceeded")
        assert pattern == ErrorPattern.TIMEOUT
    
    def test_extract_critical_line(self, agent):
        frames = [
            {"url": "node_modules/playwright/lib.js", "lineNumber": 100},
            {"url": "/app/src/Register.jsx", "lineNumber": 47},
            {"url": "/app/src/Form.jsx", "lineNumber": 23}
        ]
        
        line = agent._extract_critical_line(frames)
        assert line == 47  # Skips node_modules
```

---

## ✅ COMPLETION CHECKLIST

- [ ] All files created in `debug-aware-agent/`
- [ ] Extends AISidecarAgent correctly
- [ ] Integrates BreakpointManager for multi-point debugging
- [ ] Integrates StackAnalyzer for comparison
- [ ] Debug workflow phases work correctly
- [ ] Enhanced fix recommendations include debug insights
- [ ] Unit tests pass

---

## 🔗 INTEGRATION POINTS

**Extends:**
- Task 15 (AI Sidecar Agent) - Base agent class

**Uses:**
- Task 19 (Debugging Engine) - BreakpointManager, StackAnalyzer, CDPClient

**Used By:**
- Task 21 (Integration Hub) - Optional enhanced agent
