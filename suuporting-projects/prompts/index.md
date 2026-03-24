# Supporting Projects - Master Task Index

> **Purpose**: Master index for supporting projects that complement the AI Debugger workspace.
> 
> **Location**: `docs/suuporting-projects/prompts/`
> **Date**: January 4, 2026

---

## 🚀 START HERE - FOR COPILOT

**To start implementation, say one of:**
- `"Start with Sub-Task 1"` - Begin UI Library setup
- `"Continue from where we left off"` - Resume next uncompleted task
- `"Implement Sub-Task N"` - Work on specific sub-task

**Current Progress**: Check the checkboxes below. `[ ]` = not done, `[x]` = done

**Next Task**: Find the first `[ ]` checkbox in the MASTER COMPLETION CHECKLIST below.

---

## 🏗️ SUPPORTING PROJECTS OVERVIEW

These projects provide supporting infrastructure and example applications for testing the AI Debugger system:

```
suuporting-projects/
├── prompts/                              # All task prompts
│   ├── index.md                          # This file
│   ├── sub_task_001_suppoert_01_ui_lib.md
│   ├── sub_task_002_suppoert_02_ui_project.md
│   ├── sub_task_003_suppoert_03_api_server_project.md
│   └── sub_task_004_suppoert_04_kanban_project.md
├── ui-lib/                               # Sub-Task 1: React UI Component Library
├── entity-verification-app/              # Sub-Task 2: React UI Application
├── entity-verification-api/              # Sub-Task 3: Express.js API Server
└── rk-kanban-app/                        # Sub-Task 4: Kanban Board Application
```

---

## 📋 MASTER COMPLETION CHECKLIST

### Sub-Task 1: React UI Component Library
- [ ] **Sub-Task 1**: UI Component Library → `sub_task_001_suppoert_01_ui_lib.md`
  - [ ] 1.1: Initialize React project with TypeScript
  - [ ] 1.2: Create form components (Input, Select, Button, Checkbox, etc.)
  - [ ] 1.3: Create feedback components (Alert, Toast, Modal, HelpPopup)
  - [ ] 1.4: Create navigation components (Navbar, NavLink, Tabs, HamburgerMenu)
  - [ ] 1.5: Create layout components (Header, Footer, PageLayout, Containers)
  - [ ] 1.6: Create display components (Card, Heading, MarkupRenderer)
  - [ ] 1.7: Implement Redux store for UI fields
  - [ ] 1.8: Create custom CSS theme system
  - [ ] 1.9: Setup Storybook for documentation
  - [ ] Verification: All components render, theme switching works

### Sub-Task 2: Entity Verification UI Application
- [ ] **Sub-Task 2**: React UI Application → `sub_task_002_suppoert_02_ui_project.md`
  - [ ] 2.1: Initialize project with Webpack 5
  - [ ] 2.2: Setup Redux + Redux Saga for state management
  - [ ] 2.3: Integrate react-jsonschema-form (RJSF)
  - [ ] 2.4: Create schema-driven forms with AJV validation
  - [ ] 2.5: Implement multi-step workflow pages
  - [ ] 2.6: Create entity verification flow
  - [ ] 2.7: Create beneficial owner declaration
  - [ ] 2.8: Create document upload functionality
  - [ ] 2.9: Create e-signature flow
  - [ ] Verification: Full workflow navigates, forms validate

### Sub-Task 3: Entity Verification API Server
- [ ] **Sub-Task 3**: Express.js API Server → `sub_task_003_suppoert_03_api_server_project.md`
  - [ ] 3.1: Initialize Express.js project
  - [ ] 3.2: Setup LowDB for JSON-based storage
  - [ ] 3.3: Create authentication middleware (bcrypt, sessions)
  - [ ] 3.4: Implement task management APIs
  - [ ] 3.5: Implement file upload with Multer
  - [ ] 3.6: Create EJS templates for views
  - [ ] 3.7: Add AJV schema validation
  - [ ] 3.8: Implement e-signature endpoints
  - [ ] Verification: APIs respond correctly, data persists

### Sub-Task 4: Kanban Board Application
- [ ] **Sub-Task 4**: Kanban Application → `sub_task_004_suppoert_04_kanban_project.md`
  - [ ] 4.1: Initialize full-stack React + Express project
  - [ ] 4.2: Create React 19 frontend with Vite
  - [ ] 4.3: Implement KanbanBoard component with drag-and-drop
  - [ ] 4.4: Setup Zustand for state management
  - [ ] 4.5: Create Express 5.x backend with LowDB
  - [ ] 4.6: Implement CLI with configuration support
  - [ ] 4.7: Add Service Registry integration
  - [ ] 4.8: Create deployment configurations (Docker, Kubernetes, Systemd)
  - [ ] 4.9: Add tarball packaging scripts
  - [ ] Verification: Kanban board works, drag-drop functions, CLI starts server

---

## 📁 TASK FILE REFERENCE

| Sub-Task | File | Status | Est. Time | Description |
|----------|------|--------|-----------|-------------|
| 1 | `sub_task_001_suppoert_01_ui_lib.md` | 📝 Created | 4-5 hours | React UI Component Library |
| 2 | `sub_task_002_suppoert_02_ui_project.md` | 📝 Created | 6-8 hours | Entity Verification UI App |
| 3 | `sub_task_003_suppoert_03_api_server_project.md` | 📝 Created | 4-5 hours | Express.js API Server |
| 4 | `sub_task_004_suppoert_04_kanban_project.md` | 📝 Created | 4-5 hours | Kanban Board Application |

**Total Estimated Time**: ~18-23 hours for complete implementation

---

## 🔧 SHARED SCHEMA FILES

The following schema files are shared across projects:

| File | Description | Used By |
|------|-------------|---------|
| `person_definitions.json` | Person and entity data structures | Sub-Tasks 2, 3 |
| `person_definitions_bed.json` | Extended person definitions with ECN | Sub-Task 3 |
| `task_schema.json` | Task object structure | Sub-Tasks 2, 3, 4 |
| `task_list_api_schema.json` | Task list API response structure | Sub-Tasks 2, 3 |
| `form_object_schema.json` | Form submission structure | Sub-Tasks 2, 3 |
| `form_data_schema.json` | Form data validation schema | Sub-Tasks 2, 3 |
| `ui_schema.json` | UI layout configuration | Sub-Task 2 |
| `user_identity_schema.json` | User authentication data | Sub-Task 3 |

---

## 🔗 DEPENDENCY GRAPH

```
Sub-Task 1 (UI Library)
    │
    ▼
Sub-Task 2 (UI Application) ────► Sub-Task 3 (API Server)
                                       │
                                       ▼
                              Sub-Task 4 (Kanban App)
                              (Independent, but can integrate)
```

**Recommended Execution Order**: 1 → 2 & 3 (parallel) → 4

---

## 📚 ADDITIONAL DOCUMENTATION

| File | Description |
|------|-------------|
| `README.md` | Quick reference guide for prompts |
| `PROMPTS_SUMMARY.md` | Summary of all prompt files |
| `agent_implementation_guide.md` | Step-by-step AI agent guide |
| `suppoert_04_kanban_project_index.md` | Detailed Kanban project index |
| `sample code.md` | Sample code snippets |

---

## ✅ COMPLETION VERIFICATION

After each sub-task:
1. Run the project's test suite
2. Verify it can run independently
3. Verify it integrates with dependent projects
4. Update this index with ✅

---

## 🔗 RELATION TO MAIN AI DEBUGGER

These supporting projects serve as:
1. **Test Targets**: Applications for the AI Debugger to test against
2. **Integration Examples**: Show how MCP servers interact with real apps
3. **UI Components**: Reusable components for debugger dashboards
4. **Learning Resources**: Reference implementations for understanding patterns

---

**Next Step**: Start with `sub_task_001_suppoert_01_ui_lib.md`
