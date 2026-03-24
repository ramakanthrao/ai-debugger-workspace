# Task 19: Debugging Engine Implementation

> **Project**: `debugging-engine/`
> **Purpose**: CDP client, multi-point breakpoints, and stack analysis
> **Dependencies**: Task 1 (Config), Task 5 (Browser CDP MCP)
> **Estimated Time**: 60 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 1 (Shared Config) completed
- [ ] Task 5 (Browser CDP MCP) completed
- [ ] `debugging-engine/` folder exists

### Sub-Tasks
- [ ] **19.1**: Implement CDP Client wrapper
- [ ] **19.2**: Implement BreakpointManager for multi-point analysis
- [ ] **19.3**: Implement StackAnalyzer for call stack comparison
- [ ] **19.4**: Create debugging coordinator

### Verification
- [ ] Can set breakpoints via CDP
- [ ] Captures call stacks at breakpoints
- [ ] Compares stacks to find variations
- [ ] Generates recommendations based on analysis

---

## 🎯 OBJECTIVE

Implement the debugging engine that enables:
1. Multi-point breakpoint setting around critical lines
2. Call stack capture at each breakpoint
3. Comparative analysis to identify execution path variations
4. Root cause recommendations

**Strategy Example (around line 47):**
- Line 45: Pre-handler
- Line 46: Validation start
- Line 47: Main handler (critical)
- Line 48: Post-validation
- Line 49: Response handling

---

## 📁 FILE STRUCTURE

```
debugging-engine/
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── debugging_engine/
│       ├── __init__.py
│       ├── cdp_client.py          # CDP wrapper
│       ├── breakpoint_manager.py  # Multi-point breakpoints
│       ├── stack_analyzer.py      # Stack comparison
│       └── coordinator.py         # Debug coordinator
└── tests/
    ├── __init__.py
    ├── test_breakpoint_manager.py
    └── test_stack_analyzer.py
```

---

## 🔧 IMPLEMENTATION

### 19.1 CDP Client (src/debugging_engine/cdp_client.py)

```python
"""CDP Client wrapper for debugging operations."""

from typing import Any, Dict, List, Optional, Callable
import asyncio
import logging

logger = logging.getLogger(__name__)


class CDPClient:
    """
    Chrome DevTools Protocol client wrapper.
    
    Provides high-level debugging operations:
    - Enable/disable debugger
    - Set/remove breakpoints
    - Pause/resume execution
    - Evaluate expressions
    """
    
    def __init__(self, cdp_session):
        self.cdp = cdp_session
        self.enabled = False
        self._event_handlers: Dict[str, List[Callable]] = {}
    
    async def enable(self):
        """Enable debugger domain."""
        if not self.enabled:
            await self.cdp.send("Debugger.enable")
            await self.cdp.send("Runtime.enable")
            self.enabled = True
            logger.info("Debugger enabled")
    
    async def disable(self):
        """Disable debugger domain."""
        if self.enabled:
            await self.cdp.send("Debugger.disable")
            self.enabled = False
            logger.info("Debugger disabled")
    
    async def set_breakpoint_by_url(
        self,
        url_regex: str,
        line_number: int,
        column_number: int = 0,
        condition: Optional[str] = None
    ) -> Optional[str]:
        """
        Set a breakpoint by URL pattern.
        
        Args:
            url_regex: Regex to match script URLs
            line_number: Line number (0-based)
            column_number: Column number (0-based)
            condition: Optional condition expression
        
        Returns:
            Breakpoint ID or None if failed
        """
        try:
            params = {
                "urlRegex": url_regex,
                "lineNumber": line_number,
                "columnNumber": column_number
            }
            if condition:
                params["condition"] = condition
            
            result = await self.cdp.send("Debugger.setBreakpointByUrl", params)
            bp_id = result.get("breakpointId")
            logger.debug(f"Set breakpoint: {bp_id} at {url_regex}:{line_number}")
            return bp_id
        except Exception as e:
            logger.error(f"Failed to set breakpoint: {e}")
            return None
    
    async def remove_breakpoint(self, breakpoint_id: str):
        """Remove a breakpoint."""
        try:
            await self.cdp.send("Debugger.removeBreakpoint", {
                "breakpointId": breakpoint_id
            })
            logger.debug(f"Removed breakpoint: {breakpoint_id}")
        except Exception as e:
            logger.error(f"Failed to remove breakpoint: {e}")
    
    async def resume(self):
        """Resume execution."""
        await self.cdp.send("Debugger.resume")
    
    async def step_over(self):
        """Step over current statement."""
        await self.cdp.send("Debugger.stepOver")
    
    async def step_into(self):
        """Step into function call."""
        await self.cdp.send("Debugger.stepInto")
    
    async def step_out(self):
        """Step out of current function."""
        await self.cdp.send("Debugger.stepOut")
    
    async def evaluate(
        self,
        expression: str,
        return_by_value: bool = True
    ) -> Any:
        """Evaluate expression in current context."""
        result = await self.cdp.send("Runtime.evaluate", {
            "expression": expression,
            "returnByValue": return_by_value
        })
        return result.get("result", {}).get("value")
    
    async def get_call_frames(self) -> List[Dict[str, Any]]:
        """Get current call frames when paused."""
        # This would be called from pause event handler
        return []
    
    def on(self, event: str, handler: Callable):
        """Register event handler."""
        if event not in self._event_handlers:
            self._event_handlers[event] = []
        self._event_handlers[event].append(handler)
    
    def off(self, event: str, handler: Callable):
        """Unregister event handler."""
        if event in self._event_handlers:
            self._event_handlers[event].remove(handler)
```

### 19.2 Breakpoint Manager (src/debugging_engine/breakpoint_manager.py)

```python
"""
Multi-Point Breakpoint Manager.

Sets multiple breakpoints around a critical line (e.g., line 47)
to capture and compare call stacks for root cause analysis.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import logging

from .cdp_client import CDPClient

logger = logging.getLogger(__name__)


class ErrorPattern(Enum):
    """Error patterns that trigger specific breakpoint strategies."""
    SELECTOR_NOT_FOUND = "selector-not-found"
    VALIDATION_ERROR = "validation-error"
    ASYNC_ERROR = "async-error"
    ELEMENT_NOT_INTERACTABLE = "element-not-interactable"
    TIMEOUT = "timeout"


@dataclass
class BreakpointLocation:
    """A breakpoint location."""
    file: str
    line: int
    column: int = 0
    condition: Optional[str] = None


@dataclass
class CapturedStack:
    """Call stack captured at a breakpoint."""
    location: BreakpointLocation
    frames: List[Dict[str, Any]]
    timestamp: float
    depth: int
    variables: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BreakpointStrategy:
    """Strategy for setting breakpoints based on error type."""
    files: List[str]
    line_offsets: List[int]  # Offsets from critical line


class BreakpointManager:
    """
    Manages multi-point breakpoints for comparative analysis.
    
    Capabilities:
    - Set 5 breakpoints around critical line
    - Capture call stacks at each point
    - Compare stacks to identify execution path variations
    - Generate contextual fix recommendations
    """
    
    # Default: 5 breakpoints around critical line (-2, -1, 0, +1, +2)
    DEFAULT_OFFSETS = [-2, -1, 0, 1, 2]
    
    def __init__(self, cdp_client: CDPClient):
        self.cdp = cdp_client
        self.strategies = self._initialize_strategies()
        self.captured_stacks: Dict[str, List[CapturedStack]] = {}
        self.breakpoint_ids: List[str] = []
        self._pause_callback = None
    
    def _initialize_strategies(self) -> Dict[ErrorPattern, BreakpointStrategy]:
        """Initialize breakpoint strategies for each error type."""
        return {
            ErrorPattern.SELECTOR_NOT_FOUND: BreakpointStrategy(
                files=["Register.jsx", "Login.jsx", "Form.jsx"],
                line_offsets=self.DEFAULT_OFFSETS
            ),
            ErrorPattern.VALIDATION_ERROR: BreakpointStrategy(
                files=["Register.jsx", "Validator.js"],
                line_offsets=self.DEFAULT_OFFSETS
            ),
            ErrorPattern.ASYNC_ERROR: BreakpointStrategy(
                files=["api.js", "Register.jsx"],
                line_offsets=self.DEFAULT_OFFSETS
            ),
            ErrorPattern.ELEMENT_NOT_INTERACTABLE: BreakpointStrategy(
                files=["Form.jsx", "Button.jsx"],
                line_offsets=self.DEFAULT_OFFSETS
            ),
            ErrorPattern.TIMEOUT: BreakpointStrategy(
                files=["*.jsx", "*.js"],
                line_offsets=self.DEFAULT_OFFSETS
            )
        }
    
    async def set_multi_point_breakpoints(
        self, 
        error_pattern: ErrorPattern,
        critical_line: int,
        file_pattern: Optional[str] = None
    ) -> List[str]:
        """
        Set multiple breakpoints around the critical line.
        
        Args:
            error_pattern: Type of error to target
            critical_line: The main line of interest (1-based)
            file_pattern: Optional specific file pattern
        
        Returns:
            List of breakpoint IDs
        """
        strategy = self.strategies.get(error_pattern)
        if not strategy:
            logger.warning(f"No strategy for {error_pattern}, using defaults")
            strategy = BreakpointStrategy(
                files=["*"],
                line_offsets=self.DEFAULT_OFFSETS
            )
        
        # Calculate actual lines from critical point
        lines = [critical_line + offset for offset in strategy.line_offsets]
        
        # Filter valid lines (>= 1)
        lines = [l for l in lines if l >= 1]
        
        files = [file_pattern] if file_pattern else strategy.files
        
        logger.info(f"Setting {len(lines)} breakpoints around line {critical_line}")
        
        for file in files:
            for line in lines:
                bp_id = await self.cdp.set_breakpoint_by_url(
                    url_regex=f".*{file}.*",
                    line_number=line - 1  # CDP uses 0-based lines
                )
                if bp_id:
                    self.breakpoint_ids.append(bp_id)
                    logger.debug(f"  • {file}:{line} → {bp_id}")
        
        return self.breakpoint_ids
    
    async def capture_stack_at_pause(
        self, 
        bug_id: str, 
        pause_event: Dict[str, Any]
    ) -> CapturedStack:
        """
        Capture call stack when breakpoint is hit.
        
        Args:
            bug_id: Bug ID for tracking
            pause_event: CDP Debugger.paused event
        
        Returns:
            CapturedStack with frames and metadata
        """
        call_frames = pause_event.get("callFrames", [])
        
        # Get first frame for location
        first_frame = call_frames[0] if call_frames else {}
        location = BreakpointLocation(
            file=first_frame.get("url", "unknown"),
            line=first_frame.get("location", {}).get("lineNumber", 0) + 1
        )
        
        # Parse all frames
        frames = [
            {
                "function": f.get("functionName", "<anonymous>"),
                "url": f.get("url", ""),
                "line": f.get("location", {}).get("lineNumber", 0) + 1,
                "column": f.get("location", {}).get("columnNumber", 0),
                "scope_types": [s.get("type") for s in f.get("scopeChain", [])]
            }
            for f in call_frames[:20]  # Capture up to 20 frames
        ]
        
        captured = CapturedStack(
            location=location,
            frames=frames,
            timestamp=asyncio.get_event_loop().time(),
            depth=len(frames)
        )
        
        # Store for comparison
        if bug_id not in self.captured_stacks:
            self.captured_stacks[bug_id] = []
        self.captured_stacks[bug_id].append(captured)
        
        logger.info(f"Captured stack at {location.file}:{location.line} (depth: {len(frames)})")
        
        return captured
    
    def get_captured_stacks(self, bug_id: str) -> List[CapturedStack]:
        """Get all captured stacks for a bug."""
        return self.captured_stacks.get(bug_id, [])
    
    async def clear_breakpoints(self):
        """Remove all set breakpoints."""
        for bp_id in self.breakpoint_ids:
            await self.cdp.remove_breakpoint(bp_id)
        self.breakpoint_ids.clear()
        logger.info("Cleared all breakpoints")
    
    def clear_captured_stacks(self, bug_id: Optional[str] = None):
        """Clear captured stacks."""
        if bug_id:
            self.captured_stacks.pop(bug_id, None)
        else:
            self.captured_stacks.clear()
```

### 19.3 Stack Analyzer (src/debugging_engine/stack_analyzer.py)

```python
"""Stack Analyzer for comparing captured call stacks."""

from typing import Any, Dict, List, Set, Tuple
from dataclasses import dataclass
import logging

from .breakpoint_manager import CapturedStack

logger = logging.getLogger(__name__)


@dataclass
class StackAnalysisResult:
    """Result of stack comparison analysis."""
    stack_count: int
    depth_variation: Dict[str, Any]
    function_analysis: Dict[str, Any]
    async_detected: bool
    anomalies: List[str]
    recommendations: List[str]


class StackAnalyzer:
    """
    Analyzes and compares captured call stacks.
    
    Identifies:
    - Depth variations
    - Function changes between breakpoints
    - Async patterns
    - Execution path anomalies
    """
    
    def compare_stacks(self, stacks: List[CapturedStack]) -> StackAnalysisResult:
        """
        Compare captured call stacks to identify patterns.
        
        Args:
            stacks: List of captured stacks from breakpoints
        
        Returns:
            StackAnalysisResult with analysis and recommendations
        """
        if len(stacks) < 2:
            return StackAnalysisResult(
                stack_count=len(stacks),
                depth_variation={"error": "Need at least 2 stacks"},
                function_analysis={},
                async_detected=False,
                anomalies=[],
                recommendations=["Capture more breakpoint data"]
            )
        
        # Analyze depth variations
        depth_analysis = self._analyze_depth(stacks)
        
        # Analyze function changes
        function_analysis = self._analyze_functions(stacks)
        
        # Detect async patterns
        async_detected = self._detect_async_patterns(stacks)
        
        # Find anomalies
        anomalies = self._find_anomalies(stacks, depth_analysis, function_analysis)
        
        # Generate recommendations
        recommendations = self._generate_recommendations(
            stacks, depth_analysis, function_analysis, async_detected, anomalies
        )
        
        return StackAnalysisResult(
            stack_count=len(stacks),
            depth_variation=depth_analysis,
            function_analysis=function_analysis,
            async_detected=async_detected,
            anomalies=anomalies,
            recommendations=recommendations
        )
    
    def _analyze_depth(self, stacks: List[CapturedStack]) -> Dict[str, Any]:
        """Analyze stack depth variations."""
        depths = [s.depth for s in stacks]
        lines = [s.location.line for s in stacks]
        
        max_idx = depths.index(max(depths))
        min_idx = depths.index(min(depths))
        
        # Determine pattern
        if depths == sorted(depths):
            pattern = "increasing"
        elif depths == sorted(depths, reverse=True):
            pattern = "decreasing"
        elif max(depths) == depths[len(depths) // 2]:
            pattern = "peak_at_critical"
        else:
            pattern = "varying"
        
        return {
            "depths": depths,
            "lines": lines,
            "max_depth": max(depths),
            "max_depth_line": stacks[max_idx].location.line,
            "min_depth": min(depths),
            "min_depth_line": stacks[min_idx].location.line,
            "variation": max(depths) - min(depths),
            "pattern": pattern
        }
    
    def _analyze_functions(self, stacks: List[CapturedStack]) -> Dict[str, Any]:
        """Analyze function presence across stacks."""
        function_sets: List[Set[str]] = [
            set(f["function"] for f in s.frames)
            for s in stacks
        ]
        
        # Find common functions (appear in all stacks)
        common = set.intersection(*function_sets) if function_sets else set()
        
        # Find functions unique to each breakpoint
        unique_per_bp = [
            fs - common for fs in function_sets
        ]
        
        # Find functions that appear/disappear
        all_functions = set.union(*function_sets) if function_sets else set()
        transient = all_functions - common
        
        return {
            "common_count": len(common),
            "common_functions": list(common),
            "unique_per_breakpoint": [list(u) for u in unique_per_bp],
            "transient_functions": list(transient),
            "total_unique": len(all_functions)
        }
    
    def _detect_async_patterns(self, stacks: List[CapturedStack]) -> bool:
        """Detect async/await patterns in stacks."""
        async_indicators = ["async", "await", "promise", "then", "callback"]
        
        for stack in stacks:
            for frame in stack.frames:
                func_name = frame.get("function", "").lower()
                if any(ind in func_name for ind in async_indicators):
                    return True
        
        return False
    
    def _find_anomalies(
        self,
        stacks: List[CapturedStack],
        depth_analysis: Dict[str, Any],
        function_analysis: Dict[str, Any]
    ) -> List[str]:
        """Find anomalies in the stack data."""
        anomalies = []
        
        # Large depth variation
        if depth_analysis["variation"] > 5:
            anomalies.append(
                f"Large depth variation ({depth_analysis['variation']} frames)"
            )
        
        # Sudden depth drop
        depths = depth_analysis["depths"]
        for i in range(1, len(depths)):
            if depths[i] < depths[i-1] - 3:
                anomalies.append(
                    f"Sudden depth drop at line {stacks[i].location.line}"
                )
        
        # Missing expected functions
        if len(function_analysis.get("transient_functions", [])) > 5:
            anomalies.append(
                "Many transient functions - possible execution path divergence"
            )
        
        return anomalies
    
    def _generate_recommendations(
        self,
        stacks: List[CapturedStack],
        depth_analysis: Dict[str, Any],
        function_analysis: Dict[str, Any],
        async_detected: bool,
        anomalies: List[str]
    ) -> List[str]:
        """Generate fix recommendations based on analysis."""
        recommendations = []
        
        # Depth-based recommendations
        if depth_analysis["variation"] > 3:
            recommendations.append(
                "Stack depth varies significantly - check for recursive calls or deeply nested handlers"
            )
        
        # Pattern-based recommendations
        if depth_analysis["pattern"] == "peak_at_critical":
            recommendations.append(
                "Maximum call depth at critical line - this is likely where the issue originates"
            )
        
        # Async recommendations
        if async_detected:
            recommendations.append(
                "Async operations detected - consider adding explicit waits or await statements"
            )
            recommendations.append(
                "Check for unhandled promise rejections"
            )
        
        # Transient function recommendations
        transient = function_analysis.get("transient_functions", [])
        if transient:
            recommendations.append(
                f"Functions appearing intermittently: {', '.join(transient[:3])} - may indicate race condition"
            )
        
        # Anomaly-based recommendations
        for anomaly in anomalies:
            if "depth drop" in anomaly:
                recommendations.append(
                    "Sudden stack depth change may indicate early return or exception"
                )
        
        if not recommendations:
            recommendations.append(
                "No obvious issues detected - consider adding more breakpoints"
            )
        
        return recommendations
    
    def get_critical_frame(self, stacks: List[CapturedStack]) -> Dict[str, Any]:
        """
        Identify the most critical frame (likely root cause).
        
        Returns the frame at the point of maximum depth.
        """
        if not stacks:
            return {}
        
        # Find stack with max depth
        max_stack = max(stacks, key=lambda s: s.depth)
        
        if not max_stack.frames:
            return {}
        
        # Return the innermost frame (most recent call)
        return {
            "frame": max_stack.frames[0],
            "location": {
                "file": max_stack.location.file,
                "line": max_stack.location.line
            },
            "depth": max_stack.depth
        }
```

---

## ✅ COMPLETION CHECKLIST

- [ ] All files created in `debugging-engine/`
- [ ] CDPClient wrapper works with CDP session
- [ ] BreakpointManager can set multi-point breakpoints
- [ ] StackAnalyzer compares stacks and finds patterns
- [ ] Generates actionable recommendations
- [ ] Unit tests pass

---

## 🔗 INTEGRATION POINTS

**Used By:**
- Task 20 (Debug-Aware Agent) - Multi-point debugging
- Task 15 (AI Sidecar Agent) - Stack capture

**Uses:**
- Task 5 (Browser CDP MCP) - CDP session access
