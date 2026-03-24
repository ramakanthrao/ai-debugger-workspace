# Task 14: Workflow Orchestrator (9-Phase Pipeline)

> **Objective**: Create the Workflow Orchestrator that manages the 9-phase debugging pipeline.
> **Dependencies**: All previous tasks (MCP servers, layers, runner, generator)
> **Project Folder**: `workflow-orchestrator/`
> **Estimated Time**: 60 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Tasks 1-13 completed and verified
- [ ] `workflow-orchestrator/` folder exists in workspace
- [ ] Understand 9-phase workflow from original prompt

### Sub-Tasks
- [ ] **14.1**: Create workflow orchestrator (`orchestrator.py`)
- [ ] **14.2**: Implement base phase class (`phases/base_phase.py`)
- [ ] **14.3**: Implement all 9 phases (`phases/phases.py`)
  - [ ] fetch_bug (JIRA)
  - [ ] generate_script (Script Generator)
  - [ ] execute_test (Test Runner)
  - [ ] capture_failure (Sensory)
  - [ ] analyze_error (Brain)
  - [ ] generate_fix (Brain)
  - [ ] apply_fix (Action)
  - [ ] validate_fix (Test Runner)
  - [ ] record_knowledge (Memory)
- [ ] **14.4**: Implement state machine (`state_machine.py`)
- [ ] **14.5**: Implement MCP coordinator (`coordinator.py`)
- [ ] **14.6**: Add retry loops and error handling

### Verification
- [ ] All 9 phases execute in correct order
- [ ] Phase transitions work correctly
- [ ] Retry loops handle transient failures
- [ ] Workflow context passed between phases
- [ ] Healing cycles iterate correctly (max 3)
- [ ] Unit tests pass

### Completion Checklist
- [ ] All phases implemented
- [ ] State machine working
- [ ] MCP coordination tested
- [ ] Tests written and passing
- [ ] README.md with workflow diagram

---

## 🎯 TASK DESCRIPTION

Create the Workflow Orchestrator that:
1. Manages the 9-phase debugging workflow
2. Coordinates MCP servers and layers
3. Tracks phase transitions
4. Handles errors and retries
5. Provides workflow status and reporting

---

## 📁 PROJECT STRUCTURE

```
workflow-orchestrator/
├── src/
│   └── workflow_orchestrator/
│       ├── __init__.py
│       ├── orchestrator.py
│       ├── phases/
│       │   ├── __init__.py
│       │   ├── base_phase.py
│       │   └── phases.py
│       ├── state_machine.py
│       └── coordinator.py
├── tests/
│   ├── __init__.py
│   ├── test_orchestrator.py
│   └── test_phases.py
├── config/
│   └── workflow.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/workflow.yaml`

```yaml
workflow:
  phases:
    - name: "fetch_bug"
      timeout_sec: 30
      retry: 2
    - name: "generate_script"
      timeout_sec: 60
      retry: 1
    - name: "execute_test"
      timeout_sec: 120
      retry: 0
    - name: "capture_failure"
      timeout_sec: 30
      retry: 0
    - name: "analyze_error"
      timeout_sec: 60
      retry: 2
    - name: "generate_fix"
      timeout_sec: 60
      retry: 2
    - name: "apply_fix"
      timeout_sec: 30
      retry: 1
    - name: "validate_fix"
      timeout_sec: 120
      retry: 1
    - name: "record_knowledge"
      timeout_sec: 30
      retry: 2
  
  behavior:
    stop_on_failure: false
    max_healing_cycles: 3
    report_each_phase: true
```

### `src/phases/base_phase.py`

```python
"""
Base Phase.

Abstract base class for workflow phases.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional
import structlog

logger = structlog.get_logger()


class PhaseStatus(str, Enum):
    """Phase execution status."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class PhaseResult:
    """Result of phase execution."""
    phase_name: str
    status: PhaseStatus
    output: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    duration_ms: float = 0
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "phase": self.phase_name,
            "status": self.status.value,
            "output": self.output,
            "error": self.error,
            "duration_ms": self.duration_ms,
        }


@dataclass
class WorkflowContext:
    """Context passed between phases."""
    bug_id: str
    bug_data: Dict[str, Any] = field(default_factory=dict)
    generated_script: Optional[str] = None
    script_path: Optional[str] = None
    test_result: Optional[Dict[str, Any]] = None
    failure_context: Optional[Dict[str, Any]] = None
    error_analysis: Optional[Dict[str, Any]] = None
    fix_suggestion: Optional[Dict[str, Any]] = None
    fix_applied: bool = False
    validation_result: Optional[Dict[str, Any]] = None
    healing_cycles: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "bug_id": self.bug_id,
            "has_script": self.generated_script is not None,
            "has_failure": self.failure_context is not None,
            "has_fix": self.fix_suggestion is not None,
            "fix_applied": self.fix_applied,
            "healing_cycles": self.healing_cycles,
        }


class BasePhase(ABC):
    """
    Abstract base class for workflow phases.
    
    Each phase:
    1. Receives context from previous phase
    2. Executes its logic
    3. Updates context for next phase
    4. Returns result
    """
    
    def __init__(
        self,
        name: str,
        timeout_sec: int = 60,
        retry_count: int = 0,
    ):
        self.name = name
        self.timeout_sec = timeout_sec
        self.retry_count = retry_count
    
    @abstractmethod
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        """
        Execute the phase.
        
        Args:
            context: Workflow context
        
        Returns:
            PhaseResult
        """
        pass
    
    async def run(self, context: WorkflowContext) -> PhaseResult:
        """
        Run the phase with timing and error handling.
        
        Args:
            context: Workflow context
        
        Returns:
            PhaseResult
        """
        import time
        import asyncio
        
        started_at = datetime.utcnow()
        start_time = time.time()
        
        try:
            # Execute with timeout
            result = await asyncio.wait_for(
                self.execute(context),
                timeout=self.timeout_sec,
            )
            
            result.duration_ms = (time.time() - start_time) * 1000
            result.started_at = started_at.isoformat()
            result.completed_at = datetime.utcnow().isoformat()
            
            logger.info(
                f"Phase {self.name} completed",
                status=result.status.value,
                duration_ms=result.duration_ms,
            )
            
            return result
            
        except asyncio.TimeoutError:
            logger.error(f"Phase {self.name} timed out")
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.FAILED,
                error=f"Timeout after {self.timeout_sec}s",
                duration_ms=(time.time() - start_time) * 1000,
            )
            
        except Exception as e:
            logger.error(f"Phase {self.name} failed: {e}")
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.FAILED,
                error=str(e),
                duration_ms=(time.time() - start_time) * 1000,
            )
```

### `src/phases/phases.py`

```python
"""
Workflow Phases.

Implementation of all 9 workflow phases.
"""

from typing import Any, Dict, Optional
import structlog

from .base_phase import BasePhase, PhaseResult, PhaseStatus, WorkflowContext

logger = structlog.get_logger()


class FetchBugPhase(BasePhase):
    """Phase 1: Fetch bug details from JIRA."""
    
    def __init__(self, jira_client, **kwargs):
        super().__init__(name="fetch_bug", **kwargs)
        self._jira = jira_client
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        result = await self._jira.call_tool("jira_get_issue", {
            "issue_key": context.bug_id,
        })
        
        context.bug_data = result
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED,
            output={"bug_data": result},
        )


class GenerateScriptPhase(BasePhase):
    """Phase 2: Generate Playwright script from bug."""
    
    def __init__(self, script_generator, **kwargs):
        super().__init__(name="generate_script", **kwargs)
        self._generator = script_generator
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        script = await self._generator.generate_from_json(context.bug_data)
        script_path = await self._generator.save_script(script, context.bug_id)
        
        context.generated_script = script
        context.script_path = script_path
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED,
            output={"script_path": script_path},
        )


class ExecuteTestPhase(BasePhase):
    """Phase 3: Execute the generated test."""
    
    def __init__(self, test_runner, **kwargs):
        super().__init__(name="execute_test", **kwargs)
        self._runner = test_runner
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        result = await self._runner.run_script(context.generated_script)
        
        context.test_result = {
            "success": result.success,
            "duration_ms": result.duration_ms,
            "healed": result.healed,
        }
        
        if result.failure_context:
            context.failure_context = result.failure_context.to_dict()
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED if result.success else PhaseStatus.FAILED,
            output=context.test_result,
        )


class CaptureFailurePhase(BasePhase):
    """Phase 4: Capture failure context (if test failed)."""
    
    def __init__(self, sensory_layer, **kwargs):
        super().__init__(name="capture_failure", **kwargs)
        self._sensory = sensory_layer
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        if context.test_result and context.test_result.get("success"):
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.SKIPPED,
                output={"reason": "Test passed, no failure to capture"},
            )
        
        # Get detailed failure info
        summary = self._sensory.get_summary()
        failed_selector = self._sensory.get_failed_selector()
        
        context.failure_context = context.failure_context or {}
        context.failure_context.update({
            "event_summary": summary,
            "failed_selector": failed_selector,
        })
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED,
            output=context.failure_context,
        )


class AnalyzeErrorPhase(BasePhase):
    """Phase 5: Analyze the error with AI."""
    
    def __init__(self, brain_layer, **kwargs):
        super().__init__(name="analyze_error", **kwargs)
        self._brain = brain_layer
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        if not context.failure_context:
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.SKIPPED,
                output={"reason": "No failure context to analyze"},
            )
        
        analysis = await self._brain.analyze_failure(
            error_info=context.failure_context.get("error_message", ""),
            console_logs=str(context.failure_context.get("console_logs", [])),
            stack_trace=context.failure_context.get("stack_trace"),
            dom_context=context.failure_context.get("dom_snapshot"),
        )
        
        context.error_analysis = analysis.to_dict()
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED,
            output=context.error_analysis,
        )


class GenerateFixPhase(BasePhase):
    """Phase 6: Generate fix suggestion."""
    
    def __init__(self, brain_layer, **kwargs):
        super().__init__(name="generate_fix", **kwargs)
        self._brain = brain_layer
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        if not context.error_analysis:
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.SKIPPED,
                output={"reason": "No error analysis available"},
            )
        
        # Check if it's a selector issue
        if context.error_analysis.get("error_type") == "selector_not_found":
            failed_selector = context.failure_context.get("failed_selector")
            if failed_selector:
                alternatives = await self._brain.heal_selector(
                    failed_selector=failed_selector,
                    error_message=context.failure_context.get("error_message", ""),
                    dom_snippet=context.failure_context.get("dom_snapshot", ""),
                )
                
                if alternatives:
                    context.fix_suggestion = {
                        "type": "selector",
                        "original": failed_selector,
                        "fixed": alternatives[0].selector,
                        "alternatives": [a.to_dict() for a in alternatives[:3]],
                    }
        
        # Otherwise generate code fix
        if not context.fix_suggestion:
            from brain_layer.analyzers.error_analyzer import ErrorAnalysis
            analysis = ErrorAnalysis(**context.error_analysis)
            fix_result = await self._brain.generate_fix(
                analysis=analysis,
                original_code=context.generated_script or "",
            )
            
            context.fix_suggestion = {
                "type": "code",
                "fixed_code": fix_result.fixed_code,
                "explanation": fix_result.explanation,
            }
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED,
            output=context.fix_suggestion,
        )


class ApplyFixPhase(BasePhase):
    """Phase 7: Apply the fix."""
    
    def __init__(self, action_layer, **kwargs):
        super().__init__(name="apply_fix", **kwargs)
        self._action = action_layer
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        if not context.fix_suggestion:
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.SKIPPED,
                output={"reason": "No fix suggestion to apply"},
            )
        
        fix_type = context.fix_suggestion.get("type")
        
        if fix_type == "selector":
            result = await self._action.apply_selector_fix(
                original_selector=context.fix_suggestion["original"],
                fixed_selector=context.fix_suggestion["fixed"],
            )
            context.fix_applied = result.get("success", False)
            
        elif fix_type == "code" and context.script_path:
            result = await self._action.apply_code_patch(
                file_path=context.script_path,
                original_content=context.generated_script,
                patched_content=context.fix_suggestion["fixed_code"],
            )
            context.fix_applied = result.success
            if result.success:
                context.generated_script = context.fix_suggestion["fixed_code"]
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED if context.fix_applied else PhaseStatus.FAILED,
            output={"applied": context.fix_applied},
        )


class ValidateFixPhase(BasePhase):
    """Phase 8: Validate the fix by re-running test."""
    
    def __init__(self, test_runner, **kwargs):
        super().__init__(name="validate_fix", **kwargs)
        self._runner = test_runner
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        if not context.fix_applied:
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.SKIPPED,
                output={"reason": "No fix was applied"},
            )
        
        result = await self._runner.run_script(context.generated_script)
        
        context.validation_result = {
            "success": result.success,
            "duration_ms": result.duration_ms,
        }
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED if result.success else PhaseStatus.FAILED,
            output=context.validation_result,
        )


class RecordKnowledgePhase(BasePhase):
    """Phase 9: Record successful fix to knowledge base."""
    
    def __init__(self, knowledge_client, **kwargs):
        super().__init__(name="record_knowledge", **kwargs)
        self._knowledge = knowledge_client
    
    async def execute(self, context: WorkflowContext) -> PhaseResult:
        if not context.validation_result or not context.validation_result.get("success"):
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.SKIPPED,
                output={"reason": "Fix validation did not succeed"},
            )
        
        if not context.fix_suggestion:
            return PhaseResult(
                phase_name=self.name,
                status=PhaseStatus.SKIPPED,
                output={"reason": "No fix to record"},
            )
        
        # Record the fix
        result = await self._knowledge.call_tool("kb_record_fix", {
            "error_signature": context.failure_context.get("error_message", ""),
            "original_selector": context.fix_suggestion.get("original"),
            "fixed_selector": context.fix_suggestion.get("fixed"),
            "fix_type": context.fix_suggestion.get("type", "unknown"),
            "fix_content": context.fix_suggestion,
            "context": {
                "bug_id": context.bug_id,
                "healing_cycles": context.healing_cycles,
            },
        })
        
        return PhaseResult(
            phase_name=self.name,
            status=PhaseStatus.COMPLETED,
            output={"fix_id": result.get("fix_id")},
        )
```

### `src/orchestrator.py`

```python
"""
Workflow Orchestrator.

Main orchestrator for the 9-phase debugging pipeline.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional
import structlog

from .phases.base_phase import BasePhase, PhaseResult, PhaseStatus, WorkflowContext

logger = structlog.get_logger()


@dataclass
class WorkflowResult:
    """Result of workflow execution."""
    bug_id: str
    success: bool
    phases: List[PhaseResult]
    total_duration_ms: float
    healing_cycles: int
    started_at: str
    completed_at: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "bug_id": self.bug_id,
            "success": self.success,
            "phases": [p.to_dict() for p in self.phases],
            "total_duration_ms": self.total_duration_ms,
            "healing_cycles": self.healing_cycles,
        }


class WorkflowOrchestrator:
    """
    Orchestrates the 9-phase debugging workflow.
    
    Phases:
    1. fetch_bug - Get bug from JIRA
    2. generate_script - Create Playwright test
    3. execute_test - Run the test
    4. capture_failure - Capture failure context
    5. analyze_error - AI analysis
    6. generate_fix - Create fix suggestion
    7. apply_fix - Apply the fix
    8. validate_fix - Re-run test
    9. record_knowledge - Save to knowledge base
    
    Usage:
        orchestrator = WorkflowOrchestrator(phases, config)
        result = await orchestrator.run("BUG-123")
    """
    
    def __init__(
        self,
        phases: List[BasePhase],
        config: Optional[Dict[str, Any]] = None,
        on_phase_complete: Optional[Callable] = None,
    ):
        """
        Initialize orchestrator.
        
        Args:
            phases: List of phase instances
            config: Configuration options
            on_phase_complete: Callback after each phase
        """
        self._phases = phases
        self._config = config or {}
        self._on_phase_complete = on_phase_complete
        
        self._behavior = self._config.get("behavior", {})
        self._max_healing_cycles = self._behavior.get("max_healing_cycles", 3)
    
    async def run(self, bug_id: str) -> WorkflowResult:
        """
        Run the full workflow.
        
        Args:
            bug_id: Bug identifier (JIRA key)
        
        Returns:
            WorkflowResult
        """
        import time
        
        started_at = datetime.utcnow()
        start_time = time.time()
        
        context = WorkflowContext(bug_id=bug_id)
        phase_results: List[PhaseResult] = []
        
        logger.info(f"Starting workflow for {bug_id}")
        
        # Run phases
        for phase in self._phases:
            result = await self._run_phase(phase, context)
            phase_results.append(result)
            
            # Callback
            if self._on_phase_complete:
                await self._on_phase_complete(phase.name, result)
            
            # Check if we should stop
            if result.status == PhaseStatus.FAILED:
                if self._behavior.get("stop_on_failure", False):
                    logger.info(f"Stopping workflow due to failure in {phase.name}")
                    break
                
                # Check if we should retry healing
                if phase.name == "validate_fix" and context.healing_cycles < self._max_healing_cycles:
                    context.healing_cycles += 1
                    logger.info(f"Starting healing cycle {context.healing_cycles}")
                    
                    # Reset context for re-analysis
                    context.error_analysis = None
                    context.fix_suggestion = None
                    context.fix_applied = False
                    
                    # Re-run from analyze phase
                    heal_phases = [p for p in self._phases if p.name in [
                        "analyze_error", "generate_fix", "apply_fix", "validate_fix"
                    ]]
                    for heal_phase in heal_phases:
                        heal_result = await self._run_phase(heal_phase, context)
                        phase_results.append(heal_result)
                        if heal_result.status == PhaseStatus.COMPLETED and heal_phase.name == "validate_fix":
                            break
        
        # Determine overall success
        success = all(
            r.status in [PhaseStatus.COMPLETED, PhaseStatus.SKIPPED]
            for r in phase_results
        )
        
        # Check if test ultimately passed
        if context.validation_result:
            success = context.validation_result.get("success", False)
        elif context.test_result:
            success = context.test_result.get("success", False)
        
        total_duration = (time.time() - start_time) * 1000
        completed_at = datetime.utcnow()
        
        logger.info(
            f"Workflow completed for {bug_id}",
            success=success,
            duration_ms=total_duration,
            healing_cycles=context.healing_cycles,
        )
        
        return WorkflowResult(
            bug_id=bug_id,
            success=success,
            phases=phase_results,
            total_duration_ms=total_duration,
            healing_cycles=context.healing_cycles,
            started_at=started_at.isoformat(),
            completed_at=completed_at.isoformat(),
        )
    
    async def _run_phase(
        self,
        phase: BasePhase,
        context: WorkflowContext,
    ) -> PhaseResult:
        """
        Run a single phase with retry.
        
        Args:
            phase: Phase to run
            context: Workflow context
        
        Returns:
            PhaseResult
        """
        last_result = None
        
        for attempt in range(phase.retry_count + 1):
            if attempt > 0:
                logger.info(f"Retrying phase {phase.name} (attempt {attempt + 1})")
            
            result = await phase.run(context)
            last_result = result
            
            if result.status != PhaseStatus.FAILED:
                break
        
        return last_result
    
    def get_phase(self, name: str) -> Optional[BasePhase]:
        """Get a phase by name."""
        for phase in self._phases:
            if phase.name == name:
                return phase
        return None
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `config/workflow.yaml` created
- [ ] `src/phases/base_phase.py` with abstract phase
- [ ] `src/phases/phases.py` with all 9 phases
- [ ] `src/orchestrator.py` with main orchestrator
- [ ] Tests passing
- [ ] Can run full workflow

---

## 🔍 VERIFICATION

```bash
cd workflow-orchestrator
pip install -e .
pytest tests/ -v
python -c "from workflow_orchestrator import WorkflowOrchestrator; print('OK')"
```

---

**Next Task**: `task_15_ai_sidecar_agent.md` (FINAL - Most Critical)
