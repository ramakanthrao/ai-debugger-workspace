# Task 0: Workspace Structure Setup

> **Objective**: Create the multi-project workspace structure with all project folders, dummy files, and copy prompts.
> **Dependencies**: None (this is the first task)
> **Estimated Time**: 15 minutes

---

## 📋 PRE-TASK CHECKLIST

- [ ] Choose workspace location
- [ ] Ensure Python 3.11+ installed
- [ ] Ensure Git installed
- [ ] Have prompts folder ready to copy

---

## 🎯 TASK DESCRIPTION

Create a multi-project workspace where each MCP server and agent is a separate, independent project. This ensures:
- No code interdependency issues
- Each project can be developed/tested independently
- Clean separation of concerns
- Each project has its own prompts subfolder

---

## 📁 WORKSPACE STRUCTURE TO CREATE

```
ai-debugger-workspace/
├── .github/
│   └── copilot-instructions.md       # Copilot instructions for automation
├── .vscode/
│   └── settings.json                 # VS Code settings
├── ai-debugger.code-workspace        # VS Code workspace file
├── prompts/                          # Master prompts (copy from docs)
│   ├── index.md
│   ├── task_0_workspace_setup.md
│   ├── task_1_shared_config.md
│   └── ... (all task files)
│
├── shared-config/                    # Project 1
│   ├── prompts/                      # Project-specific prompts
│   ├── src/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   └── config_loader.py
│   ├── tests/
│   ├── pyproject.toml
│   ├── .env.example
│   ├── config.yaml.example
│   └── README.md
│
├── mcp-base-server/                  # Project 2
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── base_server.py
│   │   └── protocol.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── mcp-jira-server/                  # Project 3
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   └── jira_client.py
│   ├── tests/
│   ├── pyproject.toml
│   ├── .env.example
│   └── README.md
│
├── mcp-git-server/                   # Project 4
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   └── git_client.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── mcp-browser-server/               # Project 5
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   ├── cdp_client.py
│   │   └── playwright_wrapper.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── mcp-filesystem-server/            # Project 6
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   └── fs_operations.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── mcp-llm-server/                   # Project 7
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   ├── providers/
│   │   │   ├── __init__.py
│   │   │   ├── base_provider.py
│   │   │   ├── openai_provider.py
│   │   │   ├── anthropic_provider.py
│   │   │   └── lm_studio_provider.py
│   │   └── streaming.py
│   ├── tests/
│   ├── pyproject.toml
│   ├── .env.example
│   └── README.md
│
├── mcp-knowledge-server/             # Project 8
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── server.py
│   │   ├── storage.py
│   │   └── fix_manager.py
│   ├── data/
│   │   └── fixes.json
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── layer-sensory/                    # Project 9
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── sensory_layer.py
│   │   ├── sensors/
│   │   │   ├── __init__.py
│   │   │   ├── base_sensor.py
│   │   │   ├── cdp_sensor.py
│   │   │   └── jira_sensor.py
│   │   └── aggregator.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── layer-brain/                      # Project 10
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── brain_layer.py
│   │   ├── analyzers/
│   │   │   ├── __init__.py
│   │   │   ├── failure_analyzer.py
│   │   │   └── root_cause_detector.py
│   │   └── fix_generator.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── layer-action/                     # Project 11
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── action_layer.py
│   │   ├── actions/
│   │   │   ├── __init__.py
│   │   │   ├── playwright_actions.py
│   │   │   ├── patch_actions.py
│   │   │   └── git_actions.py
│   │   └── executor.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── layer-reflex/                     # Project 12
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── reflex_layer.py
│   │   ├── rules/
│   │   │   ├── __init__.py
│   │   │   └── rule_engine.py
│   │   └── responses.py
│   ├── config/
│   │   └── reflex_rules.yaml
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── layer-memory/                     # Project 13
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── memory_layer.py
│   │   ├── stores/
│   │   │   ├── __init__.py
│   │   │   ├── fix_store.py
│   │   │   └── selector_store.py
│   │   └── import_export.py
│   ├── data/
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── healing-engine/                   # Project 14
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── healing_engine.py
│   │   ├── healers/
│   │   │   ├── __init__.py
│   │   │   ├── selector_healer.py
│   │   │   └── wait_healer.py
│   │   └── patch_generator.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── debugging-engine/                 # Project 15
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── debugging_engine.py
│   │   ├── cdp/
│   │   │   ├── __init__.py
│   │   │   └── cdp_client.py
│   │   ├── breakpoint_manager.py
│   │   └── stack_analyzer.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── script-generator/                 # Project 16
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── script_generator.py
│   │   ├── parsers/
│   │   │   ├── __init__.py
│   │   │   ├── jira_parser.py
│   │   │   └── step_parser.py
│   │   └── playwright_builder.py
│   ├── templates/
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── test-runner/                      # Project 17
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── test_runner.py
│   │   ├── cdp_hooks.py
│   │   └── reporter.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── workflow-orchestrator/            # Project 18
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── orchestrator.py
│   │   ├── phases/
│   │   │   ├── __init__.py
│   │   │   ├── phase_1_reception.py
│   │   │   ├── phase_2_extraction.py
│   │   │   ├── phase_3_reproduction.py
│   │   │   ├── phase_4_decision.py
│   │   │   ├── phase_5_analysis.py
│   │   │   ├── phase_6_debugging.py
│   │   │   ├── phase_7_root_cause.py
│   │   │   ├── phase_8_fix.py
│   │   │   └── phase_9_finalization.py
│   │   └── state_machine.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── ai-sidecar-agent/                 # Project 19 (CRITICAL)
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── sidecar_agent.py
│   │   ├── websocket_server.py
│   │   ├── cognitive_loop.py
│   │   ├── tool_definitions.py
│   │   └── llm_integration.py
│   ├── tests/
│   ├── pyproject.toml
│   ├── .env.example
│   └── README.md
│
├── debug-aware-agent/                # Project 20 (extends 19)
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── debug_agent.py
│   │   ├── multi_point_breakpoints.py
│   │   └── stack_comparison.py
│   ├── tests/
│   ├── pyproject.toml
│   └── README.md
│
├── integration-hub/                  # Project 21
│   ├── prompts/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── hub.py
│   │   ├── mcp_connector.py
│   │   └── main.py
│   ├── tests/
│   ├── pyproject.toml
│   ├── docker-compose.yml
│   ├── Dockerfile
│   └── README.md
│
└── README.md                         # Workspace README
```

---

## 🛠️ IMPLEMENTATION STEPS

### Step 1: Create Workspace Root
```bash
mkdir ai-debugger-workspace
cd ai-debugger-workspace
mkdir -p .github
mkdir -p .vscode
```

### Step 2: Create All Project Directories
```bash
# Create all project folders
mkdir -p prompts
mkdir -p shared-config/{prompts,src,tests}
mkdir -p mcp-base-server/{prompts,src,tests}
mkdir -p mcp-jira-server/{prompts,src,tests}
mkdir -p mcp-git-server/{prompts,src,tests}
mkdir -p mcp-browser-server/{prompts,src,tests}
mkdir -p mcp-filesystem-server/{prompts,src,tests}
mkdir -p mcp-llm-server/{prompts,src/providers,tests}
mkdir -p mcp-knowledge-server/{prompts,src,data,tests}
mkdir -p layer-sensory/{prompts,src/sensors,tests}
mkdir -p layer-brain/{prompts,src/analyzers,tests}
mkdir -p layer-action/{prompts,src/actions,tests}
mkdir -p layer-reflex/{prompts,src/rules,config,tests}
mkdir -p layer-memory/{prompts,src/stores,data,tests}
mkdir -p healing-engine/{prompts,src/healers,tests}
mkdir -p debugging-engine/{prompts,src/cdp,tests}
mkdir -p script-generator/{prompts,src/parsers,templates,tests}
mkdir -p test-runner/{prompts,src,tests}
mkdir -p workflow-orchestrator/{prompts,src/phases,tests}
mkdir -p ai-sidecar-agent/{prompts,src,tests}
mkdir -p debug-aware-agent/{prompts,src,tests}
mkdir -p integration-hub/{prompts,src,tests}
```

### Step 3: Create Dummy __init__.py Files
```bash
# Create __init__.py in all src directories
find . -type d -name "src" -exec touch {}/__init__.py \;
find . -type d -name "tests" -exec touch {}/__init__.py \;
find . -type d -name "providers" -exec touch {}/__init__.py \;
find . -type d -name "sensors" -exec touch {}/__init__.py \;
find . -type d -name "analyzers" -exec touch {}/__init__.py \;
find . -type d -name "actions" -exec touch {}/__init__.py \;
find . -type d -name "rules" -exec touch {}/__init__.py \;
find . -type d -name "stores" -exec touch {}/__init__.py \;
find . -type d -name "healers" -exec touch {}/__init__.py \;
find . -type d -name "cdp" -exec touch {}/__init__.py \;
find . -type d -name "parsers" -exec touch {}/__init__.py \;
find . -type d -name "phases" -exec touch {}/__init__.py \;
```

### Step 4: Create Standard pyproject.toml Template
Each project gets a pyproject.toml with this structure:

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "PROJECT_NAME"
version = "0.1.0"
description = "PROJECT_DESCRIPTION"
requires-python = ">=3.11"
dependencies = [
    "pydantic>=2.5.0",
    "pydantic-settings>=2.0.0",
    "python-dotenv>=1.0.0",
    "structlog>=23.2.0",
    "pyyaml>=6.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
    "black>=23.0.0",
    "ruff>=0.1.0",
]

[tool.setuptools.packages.find]
where = ["."]
include = ["src*"]
```

### Step 5: Copy Prompts
```bash
# Copy master prompts from docs folder
cp -r /path/to/docs/prompts/* ./prompts/

# Copy relevant prompts to each project
cp prompts/task_1_shared_config.md shared-config/prompts/
cp prompts/task_2_mcp_base_server.md mcp-base-server/prompts/
# ... repeat for all projects
```

### Step 6: Create Workspace README
```markdown
# AI Debugger Workspace

Multi-project workspace for AI debugging agent system.

## Projects

| Project | Description | Status |
|---------|-------------|--------|
| shared-config | Shared configuration | ⬜ |
| mcp-base-server | Base MCP server | ⬜ |
| mcp-jira-server | JIRA integration | ⬜ |
| ... | ... | ... |

## Getting Started

1. Install dependencies for each project
2. Configure .env files
3. Run tests

## Architecture

See `prompts/index.md` for full task breakdown.
```

### Step 7: Create VS Code Workspace File

Create `ai-debugger.code-workspace` in the workspace root:

```json
{
  "folders": [
    { "name": "📋 Prompts", "path": "prompts" },
    { "name": "⚙️ Shared Config", "path": "shared-config" },
    { "name": "🔌 MCP Base Server", "path": "mcp-base-server" },
    { "name": "🎫 MCP JIRA Server", "path": "mcp-jira-server" },
    { "name": "📂 MCP Git Server", "path": "mcp-git-server" },
    { "name": "🌐 MCP Browser Server", "path": "mcp-browser-server" },
    { "name": "📁 MCP Filesystem Server", "path": "mcp-filesystem-server" },
    { "name": "🤖 MCP LLM Server", "path": "mcp-llm-server" },
    { "name": "📚 MCP Knowledge Server", "path": "mcp-knowledge-server" },
    { "name": "👁️ Layer Sensory", "path": "layer-sensory" },
    { "name": "🧠 Layer Brain", "path": "layer-brain" },
    { "name": "🦾 Layer Action", "path": "layer-action" },
    { "name": "⚡ Layer Reflex", "path": "layer-reflex" },
    { "name": "💾 Layer Memory", "path": "layer-memory" },
    { "name": "🩹 Healing Engine", "path": "healing-engine" },
    { "name": "🔍 Debugging Engine", "path": "debugging-engine" },
    { "name": "📝 Script Generator", "path": "script-generator" },
    { "name": "🏃 Test Runner", "path": "test-runner" },
    { "name": "🎭 Workflow Orchestrator", "path": "workflow-orchestrator" },
    { "name": "🤖 AI Sidecar Agent", "path": "ai-sidecar-agent" },
    { "name": "🐛 Debug-Aware Agent", "path": "debug-aware-agent" },
    { "name": "🔗 Integration Hub", "path": "integration-hub" }
  ],
  "settings": {
    "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
    "python.analysis.typeCheckingMode": "basic",
    "editor.formatOnSave": true,
    "editor.codeActionsOnSave": {
      "source.organizeImports": "explicit"
    },
    "files.exclude": {
      "**/__pycache__": true,
      "**/*.pyc": true,
      "**/.pytest_cache": true
    },
    "github.copilot.chat.codeGeneration.instructions": [
      { "file": ".github/copilot-instructions.md" }
    ]
  },
  "extensions": {
    "recommendations": [
      "ms-python.python",
      "ms-python.vscode-pylance",
      "github.copilot",
      "github.copilot-chat",
      "ms-python.black-formatter",
      "charliermarsh.ruff"
    ]
  },
  "launch": {
    "version": "0.2.0",
    "configurations": [
      {
        "name": "Python: AI Sidecar Agent",
        "type": "debugpy",
        "request": "launch",
        "module": "ai_sidecar_agent.src.sidecar_agent",
        "cwd": "${workspaceFolder}/ai-sidecar-agent"
      },
      {
        "name": "Python: Test Runner",
        "type": "debugpy",
        "request": "launch",
        "module": "test_runner.src.test_runner",
        "cwd": "${workspaceFolder}/test-runner"
      }
    ]
  }
}
```

### Step 8: Create GitHub Copilot Instructions

Create `.github/copilot-instructions.md`:

```markdown
# GitHub Copilot Instructions for AI Debugger Workspace

## 📍 Project Context

This is a multi-project workspace for building an **AI Debugging Agent System** in Python.

**Prompt Location**: `prompts/`
**Master Index**: `prompts/index.md`

## 🎯 How to Use This Workspace

### Starting a New Session

1. **Always read the master index first**: `prompts/index.md`
2. **Check the MASTER COMPLETION CHECKLIST** to see which tasks are done
3. **Work on the NEXT uncompleted task** in order (Task 0 → Task 22)

### Task Execution Protocol

When asked to "continue" or "work on the next task":

1. Read `prompts/index.md` to find the next uncompleted task
2. Read the specific task file (e.g., `prompts/task_1_shared_config.md`)
3. Follow the task's checklist exactly
4. Create all files in the specified project folder
5. Mark the task complete in index.md when done

### Current Task Files

| Task | Prompt File | Project Folder |
|------|-------------|----------------|
| 0 | `task_0_workspace_setup.md` | Root workspace |
| 1 | `task_1_shared_config.md` | `shared-config/` |
| 2 | `task_2_mcp_base_server.md` | `mcp-base-server/` |
| 3 | `task_3_mcp_jira_server.md` | `mcp-jira-server/` |
| 4 | `task_4_mcp_git_server.md` | `mcp-git-server/` |
| 5 | `task_5_mcp_browser_server.md` | `mcp-browser-server/` |
| 6 | `task_6_mcp_filesystem_server.md` | `mcp-filesystem-server/` |
| 7 | `task_7_mcp_llm_server.md` | `mcp-llm-server/` |
| 8 | `task_8_mcp_knowledge_server.md` | `mcp-knowledge-server/` |
| 9 | `task_9_sensory_layer.md` | `layer-sensory/` |
| 10 | `task_10_brain_layer.md` | `layer-brain/` |
| 11 | `task_11_action_layer.md` | `layer-action/` |
| 12 | `task_12_test_runner.md` | `test-runner/` |
| 13 | `task_13_script_generator.md` | `script-generator/` |
| 14 | `task_14_workflow_orchestrator.md` | `workflow-orchestrator/` |
| 15 | `task_15_ai_sidecar_agent.md` | `ai-sidecar-agent/` |
| 16 | `task_16_reflex_layer.md` | `layer-reflex/` |
| 17 | `task_17_memory_layer.md` | `layer-memory/` |
| 18 | `task_18_healing_engine.md` | `healing-engine/` |
| 19 | `task_19_debugging_engine.md` | `debugging-engine/` |
| 20 | `task_20_debug_aware_agent.md` | `debug-aware-agent/` |
| 21 | `task_21_integration_hub.md` | `integration-hub/` |
| 22 | `task_22_testing_deployment.md` | Workspace-wide |

## 🔄 Workflow Commands

When user says:
- **"start"** or **"begin"** → Read index.md, start with Task 0
- **"continue"** → Find next uncompleted task, execute it
- **"implement task N"** → Read task_N_*.md, implement it
- **"verify task N"** → Run verification steps from task checklist
- **"status"** → Show completion status from index.md

## ✅ After Completing Each Task

1. Run the verification steps listed in the task
2. Update index.md: Change `- [ ]` to `- [x]` for completed items
3. Commit with message: `feat(task-N): Complete [task name]`

## 🚨 Important Rules

1. **Never skip tasks** - dependencies matter
2. **Always check pre-implementation checklist** before starting
3. **Create all files** listed in PROJECT STRUCTURE
4. **Follow folder naming** exactly (hyphen-case for folders)
5. **Use Python 3.11+** syntax and type hints
6. **Each project must be independently runnable**
```

### Step 9: Create VS Code Settings

Create `.vscode/settings.json`:

```json
{
  "python.defaultInterpreterPath": "${workspaceFolder}/.venv/bin/python",
  "python.analysis.typeCheckingMode": "basic",
  "editor.formatOnSave": true,
  "[python]": {
    "editor.defaultFormatter": "ms-python.black-formatter"
  },
  "files.associations": {
    "*.md": "markdown"
  },
  "github.copilot.chat.codeGeneration.instructions": [
    { "file": ".github/copilot-instructions.md" }
  ]
}
```

### Step 10: Create Project-Specific Copilot Instructions

Each project folder should have its own `.github/copilot-instructions.md` with project-specific context. Use this template:

```markdown
# Project: [PROJECT_NAME]

## Task Reference
- **Task File**: `../prompts/task_N_[name].md`
- **Task Number**: N

## Project Purpose
[Brief description from task file]

## Dependencies
- Depends on: [list dependencies]

## Key Files to Implement
- `src/[file1].py` - [description]
- `src/[file2].py` - [description]

## How to Work on This Project

1. Read the task prompt: `prompts/task_N_[name].md`
2. Follow the TASK CHECKLIST in the prompt
3. Implement files listed in PROJECT STRUCTURE
4. Run verification steps
5. Update master `prompts/index.md` when complete

## Testing
```bash
cd [project-folder]
pip install -e ".[dev]"
pytest
```
```

Create these for each project during setup:
```bash
# Create .github folders in each project
for dir in shared-config mcp-base-server mcp-jira-server mcp-git-server mcp-browser-server mcp-filesystem-server mcp-llm-server mcp-knowledge-server layer-sensory layer-brain layer-action layer-reflex layer-memory healing-engine debugging-engine script-generator test-runner workflow-orchestrator ai-sidecar-agent debug-aware-agent integration-hub; do
  mkdir -p "$dir/.github"
  echo "# Project: $dir" > "$dir/.github/copilot-instructions.md"
  echo "" >> "$dir/.github/copilot-instructions.md"
  echo "See \`prompts/\` folder for task instructions." >> "$dir/.github/copilot-instructions.md"
done
```

---

## ✅ COMPLETION CHECKLIST

- [ ] Workspace root created
- [ ] `.github/` folder created with `copilot-instructions.md`
- [ ] `.vscode/` folder created with `settings.json`
- [ ] `ai-debugger.code-workspace` file created
- [ ] All 21 project folders created
- [ ] All subdirectories created (src, tests, prompts, etc.)
- [ ] All __init__.py files created
- [ ] All pyproject.toml files created
- [ ] All projects have `.github/copilot-instructions.md`
- [ ] Prompts copied to workspace/prompts
- [ ] Relevant prompts copied to each project's prompts folder
- [ ] Workspace README created
- [ ] Each project has a README.md placeholder
- [ ] Git initialized with initial commit
- [ ] Workspace opened in VS Code via `.code-workspace` file

---

## 🔍 VERIFICATION STEPS

```bash
# Verify directory structure
find ai-debugger-workspace -type d | head -50

# Verify __init__.py files (should be ~30+)
find ai-debugger-workspace -name "__init__.py" | wc -l

# Verify prompts copied
ls -la ai-debugger-workspace/prompts/

# Verify each project has pyproject.toml (should be 21)
find ai-debugger-workspace -name "pyproject.toml" | wc -l

# Verify Copilot instructions exist (workspace level)
cat ai-debugger-workspace/.github/copilot-instructions.md

# Verify project-level copilot instructions (should be 21)
find ai-debugger-workspace -path "*/.github/copilot-instructions.md" | wc -l

# Verify VS Code workspace file exists
cat ai-debugger-workspace/ai-debugger.code-workspace

# Open workspace in VS Code
code ai-debugger-workspace/ai-debugger.code-workspace
```

---

## 🚀 QUICK START AFTER SETUP

Once setup is complete, open the workspace in VS Code:

```bash
code ai-debugger-workspace/ai-debugger.code-workspace
```

Then tell Copilot:
- **"Start with Task 1"** - Begin implementing shared-config
- **"Continue"** - Work on the next uncompleted task
- **"Show status"** - See what's done and what's next

---

## 📣 COMPLETION NOTIFICATION

When this task is complete:
1. Run verification steps above
2. Commit the structure to git:
   ```bash
   cd ai-debugger-workspace
   git init
   git add .
   git commit -m "chore: initialize workspace structure"
   ```
3. Update `prompts/index.md` - mark Task 0 as complete ✅
4. Proceed to Task 1: Shared Configuration

---

**Next Task**: `task_1_shared_config.md`
