# Supporting Projects - Build Instructions

This workspace contains AI prompts and supporting files for building three interconnected projects. Follow the prompts in the `prompts/` folder to generate complete, production-ready applications.

---

## Projects Overview

### 1. React UI Component Library (`suppoert_01_ui_lib.md`)
A reusable React component library with dark theme support.

**Key Features:**
- Form components (Input, Select, Checkbox, Radio, DatePicker)
- Layout components (Card, Modal, Tabs, Accordion)
- Data display (Table, Badge, Alert, Toast)
- Navigation (Navbar, Sidebar, Breadcrumb)
- Dark theme with CSS variables
- TypeScript support

**To Build:**
1. Read `prompts/suppoert_01_ui_lib.md` (10 parts)
2. Create a new folder: `packages/ui-lib/`
3. Follow each part sequentially to generate components
4. Run `npm install && npm run build`

---

### 2. React UI Project (`suppoert_02_ui_project.md`)
A React application for Entity/Business Verification workflow using the UI library.

**Key Features:**
- Multi-step registration wizard (13 steps)
- React JSON Schema Form (RJSF) integration
- AJV validation with custom formats
- File upload with drag-and-drop
- E-signature capture
- Task management dashboard

**To Build:**
1. Read `prompts/suppoert_02_ui_project.md` (13 parts + Parts 2B-2E)
2. Create a new folder: `apps/entity-verification-ui/`
3. Use schemas from `prompts/` folder:
   - `task_schema.json`
   - `form_data_schema.json`
   - `form_object_schema.json`
   - `ui_schema.json`
   - `user_identity_schema.json`
4. Follow each part to build the complete application
5. Run `npm install && npm run dev`

---

### 3. Express.js API Server (`suppoert_03_api_server_project.md`)
A REST API server with EJS templates for the Entity Verification workflow.

**Key Features:**
- Token-based authentication (UUID)
- LowDB JSON database
- AJV request validation
- File upload handling (Multer)
- EJS server-side views
- Health check & API documentation endpoints
- Service registry integration
- Postman collection for testing
- 10 sample users with prefill data

**To Build:**
1. Read `prompts/suppoert_03_api_server_project.md` (14 parts)
2. Create a new folder: `apps/entity-verification-api/`
3. Follow each part sequentially
4. Run `npm install && npm start`

---

## Supporting Files in `prompts/` Folder

| File | Purpose |
|------|---------|
| `suppoert_01_ui_lib.md` | AI prompt for React UI Library (10 parts) |
| `suppoert_02_ui_project.md` | AI prompt for React UI Project (13+ parts) |
| `suppoert_03_api_server_project.md` | AI prompt for Express.js API Server (14 parts) |
| `server.mjs` | REST API Service Registry Server (standalone) |
| `rest-api-client-adapter.mjs` | Generic REST API client adapter |
| `client-adapter.mjs` | WebSocket client adapter |
| `task_schema.json` | JSON Schema for task objects |
| `form_data_schema.json` | JSON Schema for form data |
| `form_object_schema.json` | JSON Schema for form structure |
| `ui_schema.json` | UI Schema for RJSF rendering |
| `user_identity_schema.json` | JSON Schema for user identity |
| `person_definitions.json` | Person type definitions |
| `task_list_api_schema.json` | API schema for task list |
| `sample code.md` | Code samples and examples |

---

## REST API Service Registry (`server.mjs`)

A standalone service registry for discovering API services.

**Endpoints:**
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Register an API Service |
| POST | `/deregister` | Deregister an API Service |
| POST | `/heartbeat` | Send heartbeat with status |
| GET | `/discover/one` | Find best available service |
| GET | `/discover/all` | List all registered services |
| GET | `/services/:serviceId` | Get service details |
| GET | `/health` | Health check |
| GET | `/ui` | EJS dashboard |
| GET | `/dashboard` | Inline HTML dashboard |

**To Run:**
```bash
cd prompts
npm install lowdb shortid express ejs
node server.mjs
# Open http://localhost:3000/dashboard
```

---

## Quick Start Guide

### Option A: Build All Projects
```bash
# 1. Create project structure
mkdir -p packages/ui-lib apps/entity-verification-ui apps/entity-verification-api

# 2. Use AI to generate each project following the prompts
# 3. Install dependencies in each folder
# 4. Start services:
cd apps/entity-verification-api && npm start  # Port 4000
cd apps/entity-verification-ui && npm run dev # Port 3001
cd prompts && node server.mjs                  # Port 3000 (Service Registry)
```

### Option B: Run Service Registry Only
```bash
cd prompts
npm install lowdb shortid express ejs
node server.mjs
```

---

## Project Dependencies

### UI Library (packages/ui-lib)
- react, react-dom
- typescript
- styled-components or CSS modules
- storybook (optional)

### UI Project (apps/entity-verification-ui)
- react, react-dom
- @rjsf/core, @rjsf/utils, @rjsf/validator-ajv8
- ajv, ajv-formats
- react-router-dom
- axios

### API Server (apps/entity-verification-api)
- express
- lowdb
- uuid, shortid
- bcryptjs
- multer
- ejs
- ajv, ajv-formats

### Service Registry (prompts/server.mjs)
- express
- lowdb
- shortid
- ejs

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                   Service Registry (Port 3000)               │
│                      REST API Service Registry               │
└─────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          ▼                   ▼                   ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│   UI Library    │ │   UI Project    │ │   API Server    │
│  (Component Lib)│ │   (React App)   │ │   (Express.js)  │
│                 │ │   Port 3001     │ │   Port 4000     │
└─────────────────┘ └─────────────────┘ └─────────────────┘
                              │                   │
                              └───────────────────┘
                                   REST API Calls
```

---

## Notes

- All prompts are designed to be followed sequentially
- Each part builds on the previous parts
- Schema files are shared between UI and API projects
- Service Registry enables microservice discovery
- Projects can be built independently or together
- Do not run into request or response limit error, do the execution in small chunks.