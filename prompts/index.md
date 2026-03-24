# AI Debugger Implementation - Master Task Index

> **Purpose**: Master index for all implementation tasks. Each task is self-contained and produces independently executable code.
> 
> **Architecture**: Multi-project workspace with configurable, pluggable modules
> **Date**: January 1, 2026

---

## 🚀 START HERE - FOR COPILOT

**To start implementation, say one of:**
- `"Start with Task 0"` - Begin workspace setup
- `"Continue from where we left off"` - Resume next uncompleted task
- `"Implement Task N"` - Work on specific task

**Current Progress**: Check the checkboxes below. `[ ]` = not done, `[x]` = done

**Next Task**: Find the first `[ ]` checkbox in the MASTER COMPLETION CHECKLIST below.

---

## 🏗️ WORKSPACE ARCHITECTURE

```
ai-debugger-workspace/
├── prompts/                          # All task prompts (copy from docs)
├── shared-config/                    # Task 1: Shared configuration
├── mcp-base-server/                  # Task 2: Base MCP server
├── mcp-jira-server/                  # Task 3: JIRA MCP server
├── mcp-git-server/                   # Task 4: Git MCP server
├── mcp-browser-server/               # Task 5: Browser/CDP MCP server
├── mcp-filesystem-server/            # Task 6: Filesystem MCP server
├── mcp-llm-server/                   # Task 7: LLM MCP server
├── mcp-knowledge-server/             # Task 8: Knowledge base MCP server
├── mcp-cicd-server/                  # Task 23: CI/CD MCP server (Jenkins, GitHub Actions)
├── layer-sensory/                    # Task 9: Sensory layer (CDP events)
├── layer-brain/                      # Task 10: Brain layer (LLM reasoning)
├── layer-action/                     # Task 11: Action layer (execution)
├── test-runner/                      # Task 12: Test runner with CDP
├── script-generator/                 # Task 13: Playwright script generator
├── workflow-orchestrator/            # Task 14: 9-phase workflow
├── ai-sidecar-agent/                 # Task 15: Main AI agent (CRITICAL)
├── layer-reflex/                     # Task 16: Reflex layer (fast responses)
├── layer-memory/                     # Task 17: Memory layer (persistence)
├── healing-engine/                   # Task 18: Selector healing & patches
├── debugging-engine/                 # Task 19: CDP breakpoints & stack analysis
├── debug-aware-agent/                # Task 20: Debug-aware agent extension
├── integration-hub/                  # Task 21: Final integration
└── tests/                            # Task 22: Workspace-wide tests & deployment
```

> **Note**: Folder names use hyphen-case. Task file references use underscores.

---

## 📋 MASTER COMPLETION CHECKLIST

### Phase 0: Foundation
- [x] **Task 0**: Workspace Structure Setup
  - [x] 0.1: Create workspace with all project folders
  - [x] 0.2: Copy prompts to workspace
  - [x] 0.3: Create dummy files in each project
  - [x] Verification: All folders exist, prompts copied

### Phase 1: Shared Configuration
- [ ] **Task 1**: Shared Configuration Project
  - [ ] 1.1: Create settings.py with Pydantic
  - [ ] 1.2: Create .env.example template
  - [ ] 1.3: Create config loader utility
  - [ ] Verification: Config loads from .env, YAML override works

### Phase 2: MCP Servers (Independent Projects)
- [ ] **Task 2**: Base MCP Server
  - [ ] 2.1: Create abstract base class
  - [ ] 2.2: Implement tool registration
  - [ ] 2.3: Add JSON-RPC handler
  - [ ] Verification: Base server instantiable, tool registration works

- [ ] **Task 3**: JIRA MCP Server
  - [ ] 3.1: Implement JIRA client
  - [ ] 3.2: Add issue CRUD tools
  - [ ] 3.3: Add search/query tools
  - [ ] Verification: Can fetch/update JIRA issues

- [ ] **Task 4**: Git MCP Server
  - [ ] 4.1: Implement Git client
  - [ ] 4.2: Add clone/pull/push tools
  - [ ] 4.3: Add diff/blame tools
  - [ ] Verification: Can clone repo, read files

- [ ] **Task 5**: Browser CDP MCP Server
  - [ ] 5.1: Implement CDP client
  - [ ] 5.2: Add DOM inspection tools
  - [ ] 5.3: Add console/network monitoring
  - [ ] 5.4: Add screenshot/debugger tools
  - [ ] Verification: Can launch browser, capture CDP events

- [ ] **Task 6**: Filesystem MCP Server
  - [ ] 6.1: Implement file read/write tools
  - [ ] 6.2: Add directory operations
  - [ ] 6.3: Add search/glob tools
  - [ ] Verification: Can read/write files

- [ ] **Task 7**: LLM MCP Server
  - [ ] 7.1: Implement LLM client interface
  - [ ] 7.2: Add provider abstraction (OpenAI, Anthropic, LM Studio)
  - [ ] 7.3: Add streaming support
  - [ ] Verification: Can call LLM, receive response

- [ ] **Task 8**: Knowledge Base MCP Server
  - [ ] 8.1: Implement fix storage
  - [ ] 8.2: Add suggest_fix tool
  - [ ] 8.3: Add record_fix tool
  - [ ] 8.4: Add success rate tracking
  - [ ] Verification: Can store/retrieve fixes

### Phase 3: Cognitive Layers (Independent Projects)
- [ ] **Task 9**: Sensory Layer → `task_9_sensory_layer.md`
  - [ ] 9.1: Create sensor interface
  - [ ] 9.2: Implement CDP sensor
  - [ ] 9.3: Implement JIRA sensor
  - [ ] 9.4: Create sensory aggregator
  - [ ] Verification: Can collect sensory data

- [ ] **Task 10**: Brain Layer → `task_10_brain_layer.md`
  - [ ] 10.1: Create analysis interface
  - [ ] 10.2: Implement failure analyzer
  - [ ] 10.3: Implement root cause detector
  - [ ] 10.4: Implement fix generator
  - [ ] Verification: Can analyze failure, suggest fix

- [ ] **Task 11**: Action Layer → `task_11_action_layer.md`
  - [ ] 11.1: Create action interface
  - [ ] 11.2: Implement Playwright actions
  - [ ] 11.3: Implement patch applicator
  - [ ] 11.4: Implement Git actions
  - [ ] Verification: Can execute actions

- [ ] **Task 16**: Reflex Layer → `task_16_reflex_layer.md`
  - [ ] 16.1: Create reflex rule engine
  - [ ] 16.2: Implement immediate responses
  - [ ] 16.3: Add rule loading from config
  - [ ] 16.4: Create rule priority system
  - [ ] Verification: Reflexes trigger on patterns (<10ms)

- [ ] **Task 17**: Memory Layer → `task_17_memory_layer.md`
  - [ ] 17.1: Implement fix storage (FixRecord, SelectorMapping)
  - [ ] 17.2: Implement suggest_fix/record_fix methods
  - [ ] 17.3: Add persistence (JSON with backup)
  - [ ] 17.4: Add import/export
  - [ ] Verification: Persists across sessions

### Phase 4: Healing & Debugging Engines
- [ ] **Task 18**: Healing Engine → `task_18_healing_engine.md`
  - [ ] 18.1: Implement SelectorHealingEngine (priority: data-testid>aria>id>placeholder>name>class)
  - [ ] 18.2: Implement WaitStrategies
  - [ ] 18.3: Implement PatchGenerator
  - [ ] 18.4: Create healing coordinator
  - [ ] Verification: Can heal broken selectors with priority ranking

- [ ] **Task 19**: Debugging Engine → `task_19_debugging_engine.md`
  - [ ] 19.1: Implement CDPClient wrapper
  - [ ] 19.2: Implement BreakpointManager (multi-point: before/after/around critical line)
  - [ ] 19.3: Implement StackAnalyzer (call stack comparison)
  - [ ] 19.4: Add variable inspection
  - [ ] Verification: Can set breakpoints, capture stacks, compare states

### Phase 5: Script Generation & Test Runner
- [ ] **Task 12**: Test Runner → `task_12_test_runner.md`
  - [ ] 12.1: Implement runner with CDP hooks
  - [ ] 12.2: Implement pause-on-failure
  - [ ] 12.3: Implement WebSocket reporting
  - [ ] 12.4: Add failure context capture
  - [ ] Verification: Can run tests, report failures with full context

- [ ] **Task 13**: Script Generator → `task_13_script_generator.md`
  - [ ] 13.1: Implement JIRA→Steps parser
  - [ ] 13.2: Implement LLM step analyzer
  - [ ] 13.3: Implement Playwright generator
  - [ ] 13.4: Add script validation
  - [ ] Verification: Can generate Playwright from bug

### Phase 6: Orchestration
- [ ] **Task 14**: Workflow Orchestrator → `task_14_workflow_orchestrator.md`
  - [ ] 14.1: Implement 9-phase workflow
  - [ ] 14.2: Implement phase transitions
  - [ ] 14.3: Implement retry loops
  - [ ] 14.4: Add workflow context management
  - [ ] Verification: Can orchestrate full workflow

### Phase 7: AI Agents (CRITICAL)
- [ ] **Task 15**: AI Sidecar Agent → `task_15_ai_sidecar_agent.md`
  - [ ] 15.1: Implement WebSocket server
  - [ ] 15.2: Implement cognitive loop (Sense→Think→Act→Reflect)
  - [ ] 15.3: Implement tool definitions for LLM
  - [ ] 15.4: Implement LLM integration
  - [ ] 15.5: Implement fix application
  - [ ] 15.6: Implement MCP coordinator
  - [ ] Verification: Agent runs, heals failures

- [ ] **Task 20**: Debug-Aware Agent → `task_20_debug_aware_agent.md`
  - [ ] 20.1: Extend AISidecarAgent
  - [ ] 20.2: Add multi-point breakpoint debugging
  - [ ] 20.3: Add stack comparison
  - [ ] 20.4: Add variable inspection integration
  - [ ] Verification: Can debug with breakpoints

### Phase 8: Integration & Testing
- [ ] **Task 21**: Integration Hub → `task_21_integration_hub.md`
  - [ ] 21.1: Create MCPHub (connect all MCP servers)
  - [ ] 21.2: Create LayerStack (wire all layers)
  - [ ] 21.3: Create CLI entry point
  - [ ] 21.4: Add health monitoring
  - [ ] Verification: Full system runs end-to-end

- [ ] **Task 22**: Testing & Deployment → `task_22_testing_deployment.md`
  - [ ] 22.1: Unit tests for each project (conftest.py, fixtures)
  - [ ] 22.2: Integration tests (end-to-end workflow)
  - [ ] 22.3: Docker configuration (Dockerfile, docker-compose.yml)
  - [ ] 22.4: CI/CD configuration (GitHub Actions)
  - [ ] 22.5: Documentation (README, ARCHITECTURE, API)
  - [ ] Verification: All tests pass, Docker runs

### Phase 9: CI/CD Integration
- [ ] **Task 23**: CI/CD MCP Server → `task_23_mcp_cicd_server.md`
  - [ ] 23.1: Implement provider abstraction (Jenkins, GitHub Actions, GitLab CI)
  - [ ] 23.2: Create build/deployment tools (trigger, status, logs, cancel)
  - [ ] 23.3: Implement Pub-Sub messaging (Redis)
  - [ ] 23.4: Add JIRA integration with evidence upload
  - [ ] 23.5: Implement bug intelligence engine
  - [ ] 23.6: Add Git MCP integration for coordinated triggers
  - [ ] Verification: Can trigger builds, receive notifications, update JIRA

---

## 📦 SUPPORTING PROJECTS (SEPARATE INDEX)

> **Location**: `docs/suuporting-projects/prompts/index.md`
> 
> These projects provide test targets and example applications for the AI Debugger system.

| Sub-Task | File | Description | Est. Time |
|----------|------|-------------|-----------|
| 1 | `sub_task_001_suppoert_01_ui_lib.md` | React UI Component Library | 4-5 hours |
| 2 | `sub_task_002_suppoert_02_ui_project.md` | Entity Verification UI App | 6-8 hours |
| 3 | `sub_task_003_suppoert_03_api_server_project.md` | Express.js API Server | 4-5 hours |
| 4 | `sub_task_004_suppoert_04_kanban_project.md` | Kanban Board Application | 4-5 hours |

**Purpose of Supporting Projects:**
- **Test Targets**: Applications for the AI Debugger to test against
- **Integration Examples**: Show how MCP servers interact with real apps
- **UI Components**: Reusable components for debugger dashboards
- **Learning Resources**: Reference implementations for understanding patterns

👉 **See full details**: `docs/suuporting-projects/prompts/index.md`

---

## 📁 TASK FILE REFERENCE (CREATED)

| Task | File | Status | Est. Time | Dependencies |
|------|------|--------|-----------|--------------|
| 0 | `task_0_workspace_setup.md` | ✅ Created | 20 min | None |
| 1 | `task_1_shared_config.md` | ✅ Created | 30 min | Task 0 |
| 2 | `task_2_mcp_base_server.md` | ✅ Created | 45 min | Task 1 |
| 3 | `task_3_mcp_jira_server.md` | ✅ Created | 40 min | Task 2 |
| 4 | `task_4_mcp_git_server.md` | ✅ Created | 40 min | Task 2 |
| 5 | `task_5_mcp_browser_server.md` | ✅ Created | 60 min | Task 2 |
| 6 | `task_6_mcp_filesystem_server.md` | ✅ Created | 30 min | Task 2 |
| 7 | `task_7_mcp_llm_server.md` | ✅ Created | 45 min | Task 2 |
| 8 | `task_8_mcp_knowledge_server.md` | ✅ Created | 40 min | Task 2 |
| 9 | `task_9_sensory_layer.md` | ✅ Created | 50 min | Task 5 |
| 10 | `task_10_brain_layer.md` | ✅ Created | 50 min | Tasks 7, 8 |
| 11 | `task_11_action_layer.md` | ✅ Created | 40 min | Tasks 5, 6 |
| 12 | `task_12_test_runner.md` | ✅ Created | 60 min | Tasks 5, 9, 11 |
| 13 | `task_13_script_generator.md` | ✅ Created | 45 min | Tasks 3, 7 |
| 14 | `task_14_workflow_orchestrator.md` | ✅ Created | 60 min | Tasks 9-13 |
| 15 | `task_15_ai_sidecar_agent.md` | ✅ Created | 90 min | Tasks 9-14 |
| 16 | `task_16_reflex_layer.md` | ✅ Created | 40 min | Tasks 1, 8 |
| 17 | `task_17_memory_layer.md` | ✅ Created | 45 min | Task 1 |
| 18 | `task_18_healing_engine.md` | ✅ Created | 60 min | Tasks 1, 5, 17 |
| 19 | `task_19_debugging_engine.md` | ✅ Created | 60 min | Tasks 1, 5 |
| 20 | `task_20_debug_aware_agent.md` | ✅ Created | 50 min | Tasks 15, 19 |
| 21 | `task_21_integration_hub.md` | ✅ Created | 60 min | ALL previous |
| 22 | `task_22_testing_deployment.md` | ✅ Created | 90 min | ALL previous |
| 23 | `task_23_mcp_cicd_server.md` | ✅ Created | 75 min | Tasks 2, 3, 4 |

**Total Estimated Time**: ~17-19 hours for complete implementation

---

## 🔧 CONFIGURATION PRINCIPLES

All projects follow these configuration principles:

1. **Environment Variables**: `.env` file in each project
2. **YAML Override**: `config.yaml` for complex settings
3. **Pydantic Settings**: Type-safe configuration loading
4. **Dynamic Injection**: No hard-coded values
5. **Pluggable Architecture**: Interface-based design

### Standard Configuration Interface

```python
# Every project uses this pattern
from shared_config import get_config

config = get_config()  # Loads from .env, YAML, or defaults
```

---

## 🚀 EXECUTION ORDER (COMPLETE)

```
Phase 0: Workspace Setup (Task 0)
    └── Create folders, copy prompts, dummy files

Phase 1: Foundation (Task 1)
    └── Shared Configuration Project

Phase 2: MCP Servers (Tasks 2-8) - Can run in parallel after Task 2
    ├── Task 2: Base MCP Server (required first)
    └── Tasks 3-8: JIRA, Git, Browser, Filesystem, LLM, Knowledge

Phase 3: Cognitive Layers (Tasks 9-11, 16-17)
    ├── Task 9: Sensory Layer (CDP events)
    ├── Task 10: Brain Layer (LLM reasoning)
    ├── Task 11: Action Layer (patching & execution)
    ├── Task 16: Reflex Layer (fast pattern responses)
    └── Task 17: Memory Layer (persistence & learning)

Phase 4: Engines (Tasks 18-19)
    ├── Task 18: Healing Engine (selector healing, wait strategies)
    └── Task 19: Debugging Engine (breakpoints, stack analysis)

Phase 5: Execution Components (Tasks 12-13)
    ├── Task 12: Test Runner with CDP
    └── Task 13: Script Generator (JIRA → Playwright)

Phase 6: Orchestration (Task 14)
    └── Workflow Orchestrator (9-phase pipeline)

Phase 7: AI Agents (Tasks 15, 20)
    ├── Task 15: AI Sidecar Agent (core agent)
    └── Task 20: Debug-Aware Agent (enhanced with breakpoints)

Phase 8: Integration (Task 21)
    └── Integration Hub (wire all components)

Phase 9: Testing & Deployment (Task 22)
    └── Unit tests, integration tests, Docker, CI/CD
        ⚠️ Do NOT start until all previous tasks complete!

Phase 10: CI/CD Integration (Task 23) - OPTIONAL
    └── CI/CD MCP Server (Jenkins, GitHub Actions, GitLab CI)
        ├── Pub-Sub messaging for build notifications
        ├── JIRA evidence upload (screenshots, reports)
        └── Bug intelligence (closed, deferred detection)
```

---

## 📊 DEPENDENCY GRAPH

```
Task 0 (Workspace)
    │
    ▼
Task 1 (Config) ──────────────────────────────────────────────────┐
    │                                                              │
    ▼                                                              │
Task 2 (Base MCP) ─────────────────────────────────────┐          │
    │                                                   │          │
    ├──► Task 3 (JIRA) ──────────────────────────────┐ │          │
    ├──► Task 4 (Git)                                │ │          │
    ├──► Task 5 (Browser) ────┬───────────────────┐  │ │          │
    ├──► Task 6 (Filesystem) ─┤                   │  │ │          │
    ├──► Task 7 (LLM) ────────┼───────────────┐   │  │ │          │
    └──► Task 8 (Knowledge) ──┼───────────────┼───┤  │ │          │
                              │               │   │  │ │          │
                              ▼               ▼   ▼  │ │          │
                         Task 9          Task 10  │  │ │          │
                        (Sensory)        (Brain)  │  │ │          │
                              │               │   │  │ │          │
                              └───────┬───────┘   │  │ │          │
                                      │           │  │ │          │
                              Task 11 (Action) ◄──┘  │ │          │
                                      │              │ │          │
    ┌─────────────────────────────────┴──────────────┤ │          │
    │                                                │ │          │
    ▼                                                ▼ │          │
Task 12                                        Task 13│          │
(Runner)                                      (Script)│          │
    │                                                │ │          │
    └─────────────────┬──────────────────────────────┘ │          │
                      │                                │          │
                      ▼                                │          │
                Task 14 (Orchestrator)                 │          │
                      │                                │          │
                      ▼                                │          │
    ┌─────────► Task 15 (AI Sidecar Agent) ◄───────────┘          │
    │                 │                                            │
    │                 │      ┌─────────────────────────────────────┘
    │                 │      │
    │                 │      ▼
    │                 │  Task 16 (Reflex) ◄── Task 8 (Knowledge)
    │                 │      │
    │                 │      ▼
    │                 │  Task 17 (Memory)
    │                 │      │
    │                 │      ├───────────────────────┐
    │                 │      │                       │
    │                 │      ▼                       ▼
    │                 │  Task 18 (Healing)     Task 19 (Debugging)
    │                 │      │                       │
    │                 │      └───────────┬───────────┘
    │                 │                  │
    │                 └──────────────────┼──────────────┐
    │                                    │              │
    │                                    ▼              │
    │                            Task 20 (Debug-Aware) ◄┘
    │                                    │
    │                                    ▼
    └─────────────────────────► Task 21 (Integration Hub)
                                         │
                                         ▼
                                 Task 22 (Testing & Deployment)
                                         │
                                         ▼
                                 Task 23 (CI/CD MCP) ── OPTIONAL
                                   ├── Jenkins/GitHub Actions/GitLab
                                   ├── Pub-Sub notifications
                                   └── JIRA evidence + Bug intelligence
                                        FINAL
```

**Critical Path**: 0→1→2→5→9→11→12→14→15→20→21→22
**Optional Extension**: 22→23 (CI/CD Integration)

---

## ✅ COMPLETION VERIFICATION

After each task:
1. Run the project's test suite
2. Verify it can run independently
3. Verify configuration loads correctly
4. Update this index with ✅

---

**Next Step**: Start with `task_0_workspace_setup.md`
