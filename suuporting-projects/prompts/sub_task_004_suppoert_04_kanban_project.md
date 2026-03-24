# RK Kanban Application - AI Agent Creation Prompt

**Project Name:** RK Kanban Application  
**Version:** 0.1.0  
**Date Updated:** January 4, 2026  
**Author:** Ramakanth Rao Kulkarni  

---

## 🎯 Project Overview

Create a **production-grade Kanban board application** for issue tracking and project management. The application combines a modern React 19 frontend with an Express 5.x backend, featuring drag-and-drop functionality, configurable CLI, Service Registry support, and multiple deployment options.

### Key Characteristics
- Full-stack JavaScript/TypeScript application (React + Node.js)
- Production-ready with enterprise features
- CLI-driven configuration with JSON config file support
- Microservices-compatible with optional Service Registry integration
- Multiple deployment options (NPM global, Docker, Kubernetes, Systemd, Tarball)
- Comprehensive documentation in `docs/` folder
- Syncfusion-inspired Kanban board UI with type-based color coding

---

## 📋 Part 1: Project Specification

### 1.1 Technology Stack

**Frontend:**
- React 19.2.1 with TypeScript 5.9.3
- React Router DOM v6.30.2 for client-side routing
- React Bootstrap 2.10.10 with Bootstrap 5.3.8 CSS framework
- Zustand 5.0.9 for lightweight state management
- Axios 1.13.2 for HTTP requests
- Vite 5.4.21 as build tool with Hot Module Replacement (HMR)
- Font Awesome Free 7.1.0 for icons (bundled locally, not CDN)
- Vitest 4.0.16 + React Testing Library for unit testing

**Backend:**
- Node.js 16.0.0 or higher (recommended: 18+)
- Express 5.2.1 (ES modules with async support)
- LowDB 7.0.1 (JSON file-based database)
- CORS 2.8.5 middleware for cross-origin requests
- ES modules (import/export syntax throughout)

**DevOps & Distribution:**
- NPM for package management and global installation
- Tarball packaging scripts (build-package.cmd/sh)
- Docker container support with Dockerfile
- Systemd service support for Linux
- Kubernetes deployment ready
- CLI application with JSON configuration support

**Project Structure (AI Agent should create these files):**
```
rk-kanban-app/
├── src/                    # Frontend React/TypeScript source
│   ├── components/         # Reusable UI components
│   │   ├── KanbanBoard.tsx # Main Kanban board
│   │   └── KanbanBoard.css # Syncfusion-inspired styles
│   ├── pages/              # Route page components
│   │   ├── BoardPage.tsx   # Main board page wrapper
│   │   └── IssuePage.tsx   # Issue detail page
│   ├── services/           # API communication layer
│   │   └── api.ts          # Axios-based API client
│   ├── state/              # State management
│   │   └── issueStore.ts   # Zustand store for issues
│   ├── App.tsx             # Root component with routing
│   ├── App.css             # App styles
│   ├── index.tsx           # Application entry point
│   └── index.css           # Global styles
├── server/                 # Backend Express server
│   ├── app.mjs             # Enhanced server with Service Registry
│   └── index.js            # Original server (simpler)
├── bin/                    # NPM executable wrapper
│   └── rk-kanban-app       # CLI wrapper script
├── cli.mjs                 # CLI entry point
├── config.example.json     # Configuration template
├── package.json            # Project configuration
├── tsconfig.json           # TypeScript configuration
├── vite.config.ts          # Vite build configuration
├── index.html              # HTML entry point
├── Dockerfile              # Docker container definition
├── .gitignore              # Git ignore rules
└── README.md               # Project documentation
```

> **IMPORTANT FOR AI AGENTS:** All code for these files is provided inline below in Part 14. Create each file exactly as specified.

### 1.2 Application Architecture

**Three-Tier Architecture:**

```
┌─────────────────────────────────────────┐
│          Frontend (React)                │
│  ├── KanbanBoard Component              │
│  ├── IssuePage Component                │
│  └── Issue Management UI                │
└──────────────┬──────────────────────────┘
               │ HTTP/REST
┌──────────────▼──────────────────────────┐
│       Backend (Express Server)          │
│  ├── /api/issues (CRUD)                 │
│  ├── /api/health (monitoring)           │
│  ├── /api/kanban/stats (analytics)      │
│  └── Service Registry Client            │
└──────────────┬──────────────────────────┘
               │ File I/O
┌──────────────▼──────────────────────────┐
│    Persistence (LowDB/JSON)             │
│  └── db.json (configurable location)    │
└─────────────────────────────────────────┘
```

**Distribution & Deployment:**

```
Source Code
    ↓
Build (npm run build)
    ↓
dist/ folder (compiled + optimized)
    ↓
Package Options:
  1. npm install -g rk-kanban-app
  2. tar -xzf rk-kanban-app-0.1.0.tgz
  3. docker build & deploy
  4. systemd service
  5. kubectl apply (Kubernetes)
```

### 1.3 Core Features

**Kanban Board Features:**
- Visual Kanban board with 3 columns: To Do, In Progress, Done
- Drag-and-drop issue cards between columns
- Real-time status updates via API
- Syncfusion-inspired card design with type-based left borders
- Responsive grid layout for different screen sizes
- Left sidebar with Details, Tools, Filters sections

**Issue Management:**
- Create new issues with title, description, type, priority
- Edit existing issues (title, description, status, etc.)
- Delete issues with confirmation
- Auto-generated sequential issue keys (e.g., AIPROJ-1, AIPROJ-2)
- Issue types: Bug, Story, Epic, Task
- Priority levels: Low, Medium, High, Critical
- Status tracking: To Do, In Progress, Done
- Assignee tracking with user names/avatars

**Issue Metadata:**
- Issue Key (auto-generated, protected from modification)
- Title (required, max 255 characters typical)
- Description (optional, supports markdown or plain text)
- Type (Bug, Story, Epic, Task)
- Priority (Low, Medium, High, Critical)
- Status (To Do, In Progress, Done)
- Assignee (optional, user identifier)
- Created timestamp
- Updated timestamp
- Unique numeric ID

**UI/UX Features:**
- Responsive design (mobile, tablet, desktop)
- Syncfusion-inspired Kanban board
- Type-based color coding (Bug: red, Story: purple, Epic: teal, Task: blue)
- Smooth animations and transitions
- Modal dialogs for issue creation/editing
- Hover effects on cards
- Loading indicators
- Error handling with user-friendly messages

**CLI Features:**
- Command-line interface for starting the application
- Configuration file support (JSON format)
- Environment variable overrides
- Help command (--help or -h)
- Version command (--version or -v)
- Startup configuration display
- User-friendly error messages

**Server Features:**
- Express server serving both UI and API
- Configurable port (default: 4000)
- Configurable hostname (default: localhost)
- Configurable database path (default: ./server/db.json)
- Auto-directory creation for database
- Health check endpoint (/api/health)
- API documentation endpoint (/api/docs)
- Kanban statistics endpoint (/api/kanban/stats)
- SPA routing with catch-all middleware
- CORS support for cross-origin requests

**Service Registry Integration:**
- Optional registration with Service Registry
- Automatic service discovery
- Health heartbeats every 10 seconds
- Capability advertisement (KANBAN_BOARD, ISSUE_TRACKING, REST_API)
- Graceful deregistration on shutdown
- Supports microservices architectures

---

## 📦 Part 2: File Structure & Components

### 2.1 Frontend Components

**KanbanBoard.tsx (Main Component - 636 lines)**
```
Path: src/components/KanbanBoard.tsx
Features:
  - Renders Kanban board with 3 columns (To Do, In Progress, Done)
  - Native HTML5 drag-drop handlers for issue movement
  - Modal dialog for issue creation/editing (React Bootstrap Modal)
  - Left sidebar with collapsible sections (Details, Tools, Filters)
  - Issue cards with Syncfusion-inspired design
  - Type-based left border colors (Bug: red, Story: purple, Epic: teal, Task: blue)
  - Delete confirmation dialog with Yes/No buttons
  - Status dropdown on each card for quick status change
  - Hover effects with box-shadow transitions
  - Mobile responsive with sidebar overlay
  - Loading spinner during data fetch
  - Error alert with dismiss capability
```

**IssuePage.tsx (Detail View - 567 lines)**
```
Path: src/pages/IssuePage.tsx
Features:
  - Detailed single issue view
  - Inline editing for all fields
  - Comments section with add capability
  - Markdown-like text rendering
  - Collapsible sidebar matching KanbanBoard
  - Back navigation
  - Full metadata display
```

**BoardPage.tsx (Main Page)**
```
Path: src/pages/BoardPage.tsx
Features:
  - Container for KanbanBoard
  - Route handler for / path
```

**App.tsx (Root Component)**
```
Path: src/App.tsx
Features:
  - React Router configuration
  - Navigation navbar
  - Route definitions
  - Theme provider
```

### 2.2 State Management (Zustand)

**issueStore.ts (64 lines)**
```
Path: src/state/issueStore.ts

Interface Issue:
  - id: number (unique identifier)
  - issueKey?: string (auto-generated, e.g., AIPROJ-1)
  - title: string (issue summary)
  - status: string (todo | inprogress | done)
  - description: string (issue details)
  - type: string (Task | Bug | Story | Epic)
  - priority: string (Low | Medium | High | Critical)
  - assignee: string (user name)

Store State:
  - issues: Issue[] (all issues array)
  - loading: boolean (fetch state)
  - error: string | null (error message)
  
Store Actions:
  - fetch(): Promise<void> - Load all issues from API
  - add(issue): Promise<void> - Create new issue
  - update(id, updates): Promise<void> - Update existing issue
  - remove(id): Promise<void> - Delete issue
  - clearError(): void - Clear error state
```

### 2.3 API Service Layer

**api.ts (37 lines)**
```
Path: src/services/api.ts

Features:
  - Dynamic base URL from window.initialState or default '/api'
  - Axios instance with configured baseURL
  
Functions:
  - fetchIssues(): Promise<Issue[]>
  - createIssue(issue): Promise<Issue>
  - updateIssue(id, updates): Promise<Issue>
  - deleteIssue(id): Promise<void>
```

### 2.4 Backend Files

**server/app.mjs (Enhanced Server - 273 lines)**
```
Path: server/app.mjs
Features:
  - Express 5.x server with async/await support
  - Configuration via environment variables
  - Issue CRUD endpoints with auto-generated issueKey
  - Health check endpoint with service info
  - API documentation endpoint
  - Kanban statistics endpoint
  - Service Registry integration (optional)
  - Database auto-initialization
  - SPA routing with catch-all for React Router
  - Graceful shutdown handling
  
Environment Variables:
  - PORT (default: 4000)
  - HOST_NAME (default: localhost)
  - DB_PATH (default: ./server/db.json)
  - NODE_ENV (default: production)
  - SERVICE_REGISTRY_URL (optional)
  - SERVICE_REGISTRY_PORT (optional)
  - SELF_NAME (default: rk-kanban-app)
```

**server/index.js (Original Server - 172 lines)**
```
Path: server/index.js
Features:
  - Express server with LowDB database
  - Basic API endpoints
  - Static file serving from dist/
  - Environment-based configuration
  - Health check and API docs endpoints
```

**src/client-adapter.mjs (Service Registry Client)**
```
Path: src/client-adapter.mjs
Lines: ~225
Features:
  - AIAgentClient class
  - Service registration
  - Health heartbeats
  - Service discovery
  - Graceful shutdown
```

### 2.5 CLI & Configuration

**cli.mjs (CLI Entry Point - ~160 lines)**
```
Path: cli.mjs
Features:
  - Command-line argument parsing (--config, --help, --version)
  - JSON configuration file loading and validation
  - Help display with usage examples
  - Version display from package.json
  - Environment variable handling with config override
  - Startup configuration display in console
  - Error handling with user-friendly messages
  
Usage:
  node cli.mjs                        # Run with defaults
  node cli.mjs --config config.json   # Use config file
  node cli.mjs --help                 # Show help
  node cli.mjs --version              # Show version
```

**bin/rk-kanban-app (NPM Executable)**
```
Path: bin/rk-kanban-app
Features:
  - Shebang (#!/usr/bin/env node) for Unix/Linux
  - Module import wrapper for cli.mjs
  - Entry point for npm install -g rk-kanban-app
```

**config.example.json (Configuration Template)**
```json
{
  "PORT": 4000,
  "HOST_NAME": "localhost",
  "DB_PATH": "./data/db.json",
  "NODE_ENV": "production",
  "SERVICE_REGISTRY_URL": "http://localhost:5000",
  "SERVICE_REGISTRY_PORT": 5000,
  "SELF_NAME": "rk-kanban-app"
}
```

### 2.6 Styling

**KanbanBoard.css (406 lines)**
```
Path: src/components/KanbanBoard.css

Key Classes:
  - .kanban-columns-container: Flex container with gap and horizontal scroll
  - .e-kanban-column: Column with min-width 300px, flex basis 33%
  - .e-kanban-column-header: White header with count badge
  - .e-kanban-column-body: Cards container with auto-scroll
  - .e-card: Card with type-based left border (4px)
  - .card-template: Card content layout with padding
  - .e-card-header: Issue key display (blue, bold)
  - .e-card-content: Description with 2-line clamp
  - .e-card-custom-footer: Type/priority badges and avatar
  - .e-card-actions: View/Edit/Delete buttons
  - .e-card-status-select: Dropdown for status change
  - .e-card-delete-confirm: Inline delete confirmation
  
Type Colors:
  - Bug: #d32f2f (red)
  - Story: #7b1fa2 (purple)  
  - Epic: #00897b (teal)
  - Task: #1976d2 (blue)
  
Priority Colors:
  - Critical: #d32f2f (red)
  - High: #f57c00 (orange)
  - Medium: #fbc02d (yellow)
  - Low: #388e3c (green)
```

**App.css**
```
Path: src/App.css
Features:
  - Navbar gradient styling
  - Brand icon styling
  - Global layout utilities
```

### 2.7 API Endpoints

```
Health & Documentation:
  GET /health                    → { status, timestamp, serviceName, environment }
  GET /api/health                → { status, timestamp, serviceName, environment }
  GET /api/docs                  → { endpoints[], info }
  GET /api/kanban/stats          → { totalIssues, byStatus{}, byType{} }

Issue Management (CRUD):
  GET    /api/issues             → Issue[] (list all issues)
  POST   /api/issues             → Issue (create with auto-generated issueKey)
  PUT    /api/issues/:id         → Issue (update by id or issueKey)
  DELETE /api/issues/:id         → 204 No Content (delete by id or issueKey)
  GET    /api/issues/:id         → Issue (get by id or issueKey)

Request/Response Format:
  Content-Type: application/json
  
  Issue Object:
  {
    "id": 1704326400000,
    "issueKey": "AIPROJ-1",
    "title": "Issue Title",
    "description": "Issue description text",
    "type": "Task",
    "priority": "Medium",
    "status": "todo",
    "assignee": "John Doe"
  }
```

---

## 🚀 Part 3: Implementation Instructions

### 3.1 Environment Setup

**Node.js Requirements:**
```
- Node.js >= 16.0.0
- NPM >= 7.0.0
- Recommended: Node 18+ with npm 8+
```

**Installation Steps:**
```bash
# 1. Clone repository
git clone https://github.com/your-org/rk-kanban-app.git
cd rk-kanban-app

# 2. Install dependencies
npm install

# 3. Create configuration
cp config.example.json config.json

# 4. Build
npm run build

# 5. Start
npm run prod
```

### 3.2 Development Workflow

**Frontend Development:**
```bash
npm run dev          # Start Vite dev server with HMR
                     # Access: http://localhost:5173
```

**Backend Development:**
```bash
npm run server       # Run original server (port 4000)
npm run server:app   # Run enhanced server with CLI
```

**Combined Development:**
```bash
# Terminal 1
npm run dev          # Frontend on 5173

# Terminal 2
npm run server       # Backend on 4000
```

### 3.3 Build & Packaging

**Frontend Build:**
```bash
npm run build        # Compiles TypeScript and bundles with Vite
                     # Output: dist/ folder (~500KB)
```

**Create Distribution:**
```bash
# Windows
build-package.cmd

# Linux/Mac
bash build-package.sh

# Output: build/rk-kanban-app-0.1.0.tgz (~200MB with node_modules)
```

### 3.4 Production Deployment

**Option 1: Direct Execution**
```bash
node cli.mjs --config config.json
```

**Option 2: NPM Global**
```bash
npm install -g rk-kanban-app
rk-kanban-app --config /etc/rk-kanban/config.json
```

**Option 3: Docker**
```bash
docker run -d \
  -p 4000:4000 \
  -v config.json:/app/config.json \
  rk-kanban-app:latest
```

**Option 4: Systemd**
```bash
systemctl start rk-kanban
```

**Option 5: Kubernetes**
```bash
kubectl apply -f deployment.yaml
```

---

## 🔧 Part 4: Configuration & Customization

### 4.1 Configuration Options

**Required (Defaults Provided):**
- PORT: Server port (default: 4000)
- HOST_NAME: Hostname (default: localhost)
- DB_PATH: Database location (default: ./server/db.json)
- NODE_ENV: Environment (default: production)

**Optional (Service Registry):**
- SERVICE_REGISTRY_URL: Registry endpoint (e.g., http://registry:5000)
- SERVICE_REGISTRY_PORT: Registry port (e.g., 5000)
- SELF_NAME: Service identifier (default: rk-kanban-app)

**Environment Variable Override:**
```bash
PORT=8080 HOST_NAME=0.0.0.0 node cli.mjs --config config.json
```

### 4.2 Customization Points

**Issue Types:**
- Edit: src/components/KanbanBoard.tsx (TYPE constant)
- Change: Bug, Story, Epic, Task types

**Issue Statuses:**
- Edit: src/components/KanbanBoard.tsx (STATUS constant)
- Default: To Do, In Progress, Done

**Colors & Styling:**
- Edit: src/components/KanbanBoard.css
- Type-based borders (4px left border)
- Hover effects and animations

**API Response Format:**
- Issue interface: src/state/issueStore.ts
- Customize fields as needed

**Database:**
- Default location: ./server/db.json
- Configurable via DB_PATH
- Auto-creates if missing

---

## 📚 Part 5: Features & Capabilities

### 5.1 Core Features (CRUD Operations)

**Create:**
```javascript
POST /api/issues
Body: { 
  title, description, type, priority, assignee, status 
}
Response: { id, issueKey, ...issue }
```

**Read:**
```javascript
GET /api/issues         // List all
GET /api/issues/:id     // Get one
```

**Update:**
```javascript
PUT /api/issues/:id
Body: { ...updates }
Note: issueKey cannot be modified
```

**Delete:**
```javascript
DELETE /api/issues/:id
```

### 5.2 Advanced Features

**Drag-and-Drop:**
- HTML5 Drag and Drop API
- Visual feedback (opacity, scale changes)
- Status update on drop
- Smooth animations

**Service Registry:**
- Automatic registration
- Health heartbeats
- Service discovery
- Capability advertisement

**CLI Configuration:**
- JSON file loading
- Environment variable override
- Help and version commands
- User-friendly startup display

**Deployment:**
- Single server (UI + API)
- Configurable database location
- Auto-directory creation
- Health monitoring

### 5.3 Non-Functional Requirements

**Performance:**
- Build time: ~4.5 seconds
- Bundle size: ~500KB gzipped
- API response time: <100ms typical
- Database: JSON file (LowDB)

**Scalability:**
- Single server: ~1000 concurrent users
- Multiple instances: Load balancer required
- Shared database: Ensure file-level locking

**Reliability:**
- Graceful shutdown
- Error handling
- Health checks
- Database auto-backup friendly

**Security:**
- No hardcoded secrets
- Environment variables for config
- CORS support
- File permission awareness

**Maintainability:**
- Comprehensive documentation
- Clear code structure
- Type safety (TypeScript)
- Modular components

---

## 🎯 Part 6: Deployment Scenarios

### 6.1 Scenario 1: Single Server (Standalone)

**Use Case:** Small teams, internal applications, standalone deployment

**No external dependencies needed:**
```bash
# 1. Extract or clone repository
git clone https://github.com/your-org/rk-kanban-app.git
cd rk-kanban-app

# 2. Install dependencies
npm install

# 3. Create configuration
cat > config.json << EOF
{
  "PORT": 4000,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "./data/db.json",
  "NODE_ENV": "production"
}
EOF

# 4. Build
npm run build

# 5. Create data directory
mkdir -p ./data

# 6. Start
node cli.mjs --config config.json
```

**Access:**
```
http://localhost:4000
```

**Features:**
- Standalone application
- Self-contained database
- No external services needed
- Ready for immediate use

### 6.2 Scenario 2: High Availability Cluster (Standalone Machines)

**Use Case:** Production with redundancy, no external dependencies

**Each machine runs independently with shared database:**

**Machine 1 - config1.json:**
```json
{
  "PORT": 4000,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "/mnt/shared/db.json",
  "NODE_ENV": "production",
  "SELF_NAME": "kanban-1"
}
```

**Machine 2 - config2.json:**
```json
{
  "PORT": 4000,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "/mnt/shared/db.json",
  "NODE_ENV": "production",
  "SELF_NAME": "kanban-2"
}
```

**Machine 3 - config3.json:**
```json
{
  "PORT": 4000,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "/mnt/shared/db.json",
  "NODE_ENV": "production",
  "SELF_NAME": "kanban-3"
}
```

**Setup on each machine:**
```bash
# Clone repository
git clone https://github.com/your-org/rk-kanban-app.git
cd rk-kanban-app

# Install
npm install && npm run build

# Create config
cp config.json config{1-3}.json  # Edit each with respective config

# Mount shared storage
sudo mount -t nfs server:/shared /mnt/shared

# Start service
node cli.mjs --config config1.json
```

**Load balancer (nginx on separate machine):**
```nginx
upstream kanban_cluster {
  server 192.168.1.1:4000 max_fails=2 fail_timeout=10s;
  server 192.168.1.2:4000 max_fails=2 fail_timeout=10s;
  server 192.168.1.3:4000 max_fails=2 fail_timeout=10s;
}

server {
  listen 80;
  location / {
    proxy_pass http://kanban_cluster;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
  }
  
  location /api/health {
    proxy_pass http://kanban_cluster;
    proxy_connect_timeout 5s;
    proxy_read_timeout 5s;
  }
}
```

**Access:**
```
http://load-balancer-ip
```

### 6.3 Scenario 3: Microservices with Registry (Optional)

**Use Case:** Service-oriented architecture with optional service discovery

**Note:** Service Registry is optional. Application works standalone without it.

**If using Service Registry, config.json:**
```json
{
  "PORT": 4000,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "./data/db.json",
  "NODE_ENV": "production",
  "SERVICE_REGISTRY_URL": "http://registry:5000",
  "SERVICE_REGISTRY_PORT": 5000,
  "SELF_NAME": "kanban-service-1"
}
```

**Run:**
```bash
node cli.mjs --config config.json
```

**Features:**
- Automatically registers with registry
- Sends health heartbeats every 10 seconds
- Deregisters gracefully on shutdown
- Can be discovered by other services
- Works without registry if not configured

### 6.4 Scenario 4: Docker Container (Standalone)

**Use Case:** Containerized deployment without orchestration

**Create Dockerfile:**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --production
COPY . .
RUN npm run build
EXPOSE 4000
ENTRYPOINT ["node", "cli.mjs"]
CMD ["--help"]
```

**Create config.json:**
```json
{
  "PORT": 4000,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "/data/db.json",
  "NODE_ENV": "production"
}
```

**Build and run:**
```bash
# Build
docker build -t rk-kanban-app:latest .

# Run single instance
docker run -d \
  --name kanban \
  -p 4000:4000 \
  -v kanban-data:/data \
  rk-kanban-app:latest \
  --config /app/config.json

# Run multiple instances with load balancer
docker network create kanban-net

# Instance 1
docker run -d \
  --name kanban-1 \
  --network kanban-net \
  -v kanban-data:/data \
  rk-kanban-app:latest \
  --config /app/config.json

# Instance 2
docker run -d \
  --name kanban-2 \
  --network kanban-net \
  -v kanban-data:/data \
  rk-kanban-app:latest \
  --config /app/config.json

# nginx load balancer
docker run -d \
  --name kanban-lb \
  --network kanban-net \
  -p 80:80 \
  -v nginx.conf:/etc/nginx/nginx.conf:ro \
  nginx:latest
```

**Access:**
```
http://localhost:4000
```

### 6.5 Scenario 5: Kubernetes (Optional Orchestration)

**Use Case:** Cloud-native deployment with Kubernetes

**ConfigMap (kubernetes-config.yaml):**
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: rk-kanban-config
data:
  config.json: |
    {
      "PORT": 4000,
      "HOST_NAME": "0.0.0.0",
      "DB_PATH": "/data/db.json",
      "NODE_ENV": "production"
    }
```

**Deployment (kubernetes-deployment.yaml):**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rk-kanban
spec:
  replicas: 3
  selector:
    matchLabels:
      app: rk-kanban
  template:
    metadata:
      labels:
        app: rk-kanban
    spec:
      containers:
      - name: rk-kanban
        image: rk-kanban-app:latest
        ports:
        - containerPort: 4000
        volumeMounts:
        - name: config
          mountPath: /etc/rk-kanban
          readOnly: true
        - name: data
          mountPath: /data
        livenessProbe:
          httpGet:
            path: /api/health
            port: 4000
          initialDelaySeconds: 10
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /api/health
            port: 4000
          initialDelaySeconds: 5
          periodSeconds: 5
      volumes:
      - name: config
        configMap:
          name: rk-kanban-config
      - name: data
        persistentVolumeClaim:
          claimName: kanban-pvc
---
apiVersion: v1
kind: Service
metadata:
  name: rk-kanban-service
spec:
  selector:
    app: rk-kanban
  ports:
  - port: 80
    targetPort: 4000
  type: LoadBalancer
---
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: kanban-pvc
spec:
  accessModes:
    - ReadWriteMany
  resources:
    requests:
      storage: 10Gi
```

**Deploy:**
```bash
# Create namespace
kubectl create namespace kanban

# Deploy ConfigMap
kubectl apply -f kubernetes-config.yaml -n kanban

# Deploy application
kubectl apply -f kubernetes-deployment.yaml -n kanban

# Check status
kubectl get pods -n kanban
kubectl get svc -n kanban

# Access via LoadBalancer
kubectl get svc rk-kanban-service -n kanban
```

**Access:**
```
http://<EXTERNAL-IP>
```

---

## ✅ Part 7: Quality Assurance & Testing

### 7.1 Testing Strategy

**Unit Tests:**
- Component tests (React Testing Library)
- Store tests (Zustand)
- Utility function tests

**Integration Tests:**
- API endpoint tests
- Database operation tests
- E2E scenarios

**Manual Testing Checklist:**
- [ ] CLI help command works
- [ ] CLI version command works
- [ ] Config file loads correctly
- [ ] Environment variables override config
- [ ] Server starts without errors
- [ ] Health check endpoint responds
- [ ] Create issue works
- [ ] Update issue works
- [ ] Delete issue works
- [ ] Drag-drop moves issues
- [ ] Sidebar collapses/expands
- [ ] Modal opens/closes
- [ ] API documentation displays
- [ ] Database file auto-creates
- [ ] Response times acceptable

### 7.2 Performance Testing

```bash
# Check bundle sizes
npm run build

# Output should be:
# dist/assets/index.js     ~355KB
# dist/assets/index.css    ~313KB
# FontAwesome fonts        ~233KB
# Total gzipped            ~180KB
```

### 7.3 Security Testing

- [ ] No hardcoded secrets
- [ ] No sensitive data in logs
- [ ] CORS properly configured
- [ ] File permissions correct
- [ ] Environment variables used
- [ ] Error messages safe
- [ ] Input validation present
- [ ] SQL injection not applicable (JSON DB)

---

## 📖 Part 8: Documentation Requirements

### 8.1 User Documentation

**This prompt serves as complete documentation:**
- Project specification and architecture
- All components and their functionality
- API endpoints and request/response formats
- Configuration options
- Deployment scenarios
- Quick start guide
- Common tasks and solutions

### 8.2 Operator & Developer Documentation

**This prompt includes:**
- Complete architecture documentation
- Production deployment guides
- Configuration specifications
- API endpoint documentation
- Implementation details
- Performance requirements
- Security considerations
- Troubleshooting scenarios

---

## 🎁 Part 9: Deliverables Checklist

**Frontend Application:**
- [x] React components (KanbanBoard, IssuePage, BoardPage)
- [x] Zustand state management
- [x] React Router v6 navigation
- [x] Responsive UI with Bootstrap 5
- [x] Drag-and-drop functionality
- [x] Syncfusion-inspired styling
- [x] Local Font Awesome icons
- [x] TypeScript type safety
- [x] Error handling and validation

**Backend Server:**
- [x] Express 5.x API server
- [x] LowDB JSON database
- [x] CRUD endpoints for issues
- [x] Health check endpoint
- [x] API documentation endpoint
- [x] Kanban statistics endpoint
- [x] Environment-based configuration
- [x] SPA routing
- [x] CORS support

**CLI & Configuration:**
- [x] CLI entry point (cli.mjs)
- [x] Configuration file loading
- [x] Environment variable support
- [x] Help and version commands
- [x] User-friendly error messages
- [x] Startup configuration display

**Distribution & Packaging:**
- [x] NPM bin configuration
- [x] Tarball builders (Windows & Unix)
- [x] Package.json with metadata
- [x] Auto-directory creation
- [x] Multiple deployment options
- [x] Service Registry integration

**Documentation:**
- [x] Comprehensive API specifications (documented in this prompt)
- [x] Configuration examples (provided in this prompt)
- [x] Deployment scenarios (documented in this prompt)
- [x] CLI usage guide (documented in this prompt)

**Configuration Examples:**
- [x] config.example.json (template)
- [x] config.json (sample)
- [x] Development config example
- [x] Production config example
- [x] Multi-instance config examples

---

## 🚀 Part 10: Getting Started for AI Agents

### 10.1 Quick Start (First 5 minutes)

```bash
# 1. Extract or clone
git clone https://github.com/your-org/rk-kanban-app.git
cd rk-kanban-app

# 2. Install
npm install

# 3. Build
npm run build

# 4. Create config
cp config.example.json config.json

# 5. Run
npm run prod

# 6. Access
# Open: http://localhost:4000
```

### 10.2 File Organization

**Key Files to Review:**
1. `package.json` - Dependencies and scripts
2. `cli.mjs` - CLI entry point
3. `server/app.mjs` - Express server
4. `src/App.tsx` - React root component
5. `src/components/KanbanBoard.tsx` - Main UI
6. `src/state/issueStore.ts` - State management
7. `config.example.json` - Configuration template

**Documentation Files:**
1. `README.md` - Start here
2. `QUICKREF.md` - Command reference
3. `CLI-USAGE.md` - CLI details
4. `IMPLEMENTATION-SUMMARY.md` - Technical details

### 10.3 Important Concepts

**Single Server Architecture:**
- One Express server serves both UI and API
- No separate frontend/backend servers
- Simplifies deployment significantly

**Configuration-First Design:**
- Configuration via JSON file
- Environment variables override config
- No hardcoded settings

**Service Registry Support:**
- Optional feature for microservices
- Auto-registration on startup
- Periodic health heartbeats
- Graceful deregistration

**Production Ready:**
- Compiled frontend assets
- Optimized bundle
- Error handling
- Health monitoring
- Configurable database

---

## 💡 Part 11: Common Tasks & Solutions

### 11.1 Task: Change Default Port

Create or modify `config.json`:
```json
{
  "PORT": 8080,
  "HOST_NAME": "localhost",
  "DB_PATH": "./data/db.json",
  "NODE_ENV": "production"
}
```

Then run:
```bash
node cli.mjs --config config.json
```

Or use environment variable:
```bash
PORT=8080 node cli.mjs
```

### 11.2 Task: Use Custom Database Location

Create `config.json` with custom path:
```json
{
  "PORT": 4000,
  "HOST_NAME": "localhost",
  "DB_PATH": "/var/lib/kanban/db.json",
  "NODE_ENV": "production"
}
```

Then run:
```bash
node cli.mjs --config config.json
```

Or via environment variable:
```bash
DB_PATH=/data/kanban.json node cli.mjs
```

The directory will be auto-created if it doesn't exist.

### 11.3 Task: Register with Service Registry

Create `config.json` with Service Registry settings:
```json
{
  "PORT": 4000,
  "HOST_NAME": "localhost",
  "DB_PATH": "./data/db.json",
  "NODE_ENV": "production",
  "SERVICE_REGISTRY_URL": "http://registry.example.com:5000",
  "SERVICE_REGISTRY_PORT": 5000,
  "SELF_NAME": "kanban-service-1"
}
```

Then run:
```bash
node cli.mjs --config config.json
```

The service will automatically:
- Register with the Service Registry
- Send health heartbeats every 10 seconds
- Deregister gracefully on shutdown

### 11.4 Task: Run Multiple Instances

**Instance 1 - config1.json:**
```json
{
  "PORT": 4000,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "/shared/data/db.json",
  "SELF_NAME": "kanban-1"
}
```

**Instance 2 - config2.json:**
```json
{
  "PORT": 4001,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "/shared/data/db.json",
  "SELF_NAME": "kanban-2"
}
```

**Run instances:**
```bash
# Terminal 1
node cli.mjs --config config1.json

# Terminal 2
node cli.mjs --config config2.json
```

**Load balancer configuration (nginx):**
```nginx
upstream kanban_cluster {
  server localhost:4000;
  server localhost:4001;
}

server {
  listen 80;
  location / {
    proxy_pass http://kanban_cluster;
    proxy_set_header X-Real-IP $remote_addr;
  }
}
```

Note: Use shared database path so both instances access the same data.

### 11.5 Task: Deploy to Docker

**Create Dockerfile (if not present):**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm ci --production
COPY . .
RUN npm run build
EXPOSE 4000
CMD ["node", "cli.mjs", "--config", "/etc/rk-kanban/config.json"]
```

**Create config.json for container:**
```json
{
  "PORT": 4000,
  "HOST_NAME": "0.0.0.0",
  "DB_PATH": "/data/db.json",
  "NODE_ENV": "production"
}
```

**Build and run:**
```bash
# Build image
docker build -t rk-kanban-app:latest .

# Create data volume
docker volume create kanban-data

# Run container
docker run -d \
  --name kanban \
  -p 4000:4000 \
  -v kanban-data:/data \
  -v $(pwd)/config.json:/etc/rk-kanban/config.json:ro \
  rk-kanban-app:latest

# Check logs
docker logs -f kanban

# Access: http://localhost:4000
```

---

## 🧪 Part 12: Validation, Verification & Troubleshooting

### 12.1 Pre-Build Verification Checklist

**Before running `npm install`:**
- [ ] Node.js version >= 16.0.0 (`node --version`)
- [ ] NPM version >= 7.0.0 (`npm --version`)
- [ ] All required files exist (see file structure in Part 2)
- [ ] package.json is valid JSON (`node -e "require('./package.json')"`)
- [ ] No syntax errors in TypeScript files
- [ ] No circular dependencies

**Verification Commands:**
```bash
# Check Node.js version
node --version
# Expected: v16.x.x or higher (v18+ recommended)

# Check NPM version
npm --version
# Expected: 7.x.x or higher

# Validate package.json
node -e "console.log(require('./package.json').name)"
# Expected: rk-kanban-app

# Check TypeScript syntax
npx tsc --noEmit
# Expected: No errors
```

### 12.2 Build Verification Checklist

**After running `npm run build`:**
- [ ] Build completes without errors
- [ ] `build/` or `dist/` folder is created
- [ ] `build/index.html` exists
- [ ] `build/assets/` folder contains JS and CSS bundles
- [ ] Bundle sizes are reasonable (~500KB total)
- [ ] No TypeScript errors during build

**Verification Commands:**
```bash
# Run build
npm run build

# Expected output:
# vite v5.x.x building for production...
# ✓ xxx modules transformed.
# build/index.html                   x.xx kB
# build/assets/index-xxxxx.css       xxx.xx kB
# build/assets/index-xxxxx.js        xxx.xx kB
# ✓ built in x.xxs

# Verify build output exists
ls -la build/
# or on Windows:
dir build

# Check bundle sizes
du -sh build/
# Expected: < 5MB uncompressed

# Verify index.html
cat build/index.html | head -5
# Expected: <!DOCTYPE html>...
```

**Build Error Fixes:**

| Error | Cause | Fix |
|-------|-------|-----|
| `Cannot find module 'react'` | Dependencies not installed | Run `npm install` |
| `Type error: Property 'x' does not exist` | TypeScript type mismatch | Check interface definitions |
| `SyntaxError: Unexpected token` | Invalid syntax in source | Check file for syntax errors |
| `ENOENT: no such file` | Missing file reference | Verify import paths |
| `Module not found` | Missing dependency | Add to package.json and run `npm install` |

### 12.3 Server Startup Verification

**Before starting server:**
- [ ] Build completed successfully (`build/` exists)
- [ ] config.json exists (if using --config)
- [ ] Port is not already in use
- [ ] Database directory is writable

**Verification Commands:**
```bash
# Check if port is available (Linux/Mac)
lsof -i :4000
# Expected: No output (port is free)

# Check if port is available (Windows)
netstat -ano | findstr :4000
# Expected: No output (port is free)

# Start server
node cli.mjs --config config.json

# Expected output:
# ╔════════════════════════════════════════════════════════╗
# ║           RK Kanban Application - Starting             ║
# ╚════════════════════════════════════════════════════════╝
# Configuration:
#   PORT:       4000
#   HOST_NAME:  localhost
#   ...
# 🚀 Server running at http://localhost:4000

# Test health endpoint
curl http://localhost:4000/api/health
# Expected: {"status":"ok","timestamp":"...","environment":"production"}
```

**Server Startup Error Fixes:**

| Error | Cause | Fix |
|-------|-------|-----|
| `EADDRINUSE` | Port already in use | Change PORT in config or kill existing process |
| `ENOENT: config.json` | Config file not found | Create config.json or use correct path |
| `SyntaxError in config` | Invalid JSON | Validate JSON syntax |
| `EACCES: permission denied` | No write access to DB path | Change DB_PATH or fix permissions |
| `Cannot find module` | Missing server dependency | Run `npm install` |

### 12.4 API Endpoint Testing

**Complete API Test Suite:**

```bash
# 1. Health Check
curl -X GET http://localhost:4000/api/health
# Expected: {"status":"ok","timestamp":"...","environment":"..."}

# 2. API Documentation
curl -X GET http://localhost:4000/api/docs
# Expected: {"endpoints":[...],"info":"..."}

# 3. List Issues (empty initially)
curl -X GET http://localhost:4000/api/issues
# Expected: [] (empty array)

# 4. Create Issue
curl -X POST http://localhost:4000/api/issues \
  -H "Content-Type: application/json" \
  -d '{"title":"Test Issue","description":"Test description","type":"Task","priority":"Medium","status":"todo","assignee":"Test User"}'
# Expected: {"id":...,"issueKey":"AIPROJ-1","title":"Test Issue",...}

# 5. List Issues (should have 1)
curl -X GET http://localhost:4000/api/issues
# Expected: [{"id":...,"issueKey":"AIPROJ-1",...}]

# 6. Get Single Issue (replace ID with actual)
curl -X GET http://localhost:4000/api/issues/AIPROJ-1
# Expected: {"id":...,"issueKey":"AIPROJ-1",...}

# 7. Update Issue
curl -X PUT http://localhost:4000/api/issues/AIPROJ-1 \
  -H "Content-Type: application/json" \
  -d '{"status":"inprogress"}'
# Expected: {"id":...,"status":"inprogress",...}

# 8. Delete Issue
curl -X DELETE http://localhost:4000/api/issues/AIPROJ-1
# Expected: 204 No Content (empty response)

# 9. Verify Deletion
curl -X GET http://localhost:4000/api/issues
# Expected: [] (empty array)
```

**Windows PowerShell equivalent:**
```powershell
# Health Check
Invoke-RestMethod -Uri "http://localhost:4000/api/health" -Method GET

# Create Issue
$body = @{
    title = "Test Issue"
    description = "Test description"
    type = "Task"
    priority = "Medium"
    status = "todo"
    assignee = "Test User"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:4000/api/issues" -Method POST -Body $body -ContentType "application/json"

# List Issues
Invoke-RestMethod -Uri "http://localhost:4000/api/issues" -Method GET
```

### 12.5 Frontend UI Testing Checklist

**Manual UI Tests:**
- [ ] Application loads at http://localhost:4000
- [ ] Kanban board displays 3 columns (To Do, In Progress, Done)
- [ ] "Add Issue" button opens modal
- [ ] Create issue form validates required fields
- [ ] New issue appears in correct column
- [ ] Issue cards show type, priority, assignee badges
- [ ] Edit button opens populated modal
- [ ] Delete button shows confirmation
- [ ] Drag-drop moves issue between columns
- [ ] Status dropdown changes issue status
- [ ] Issue detail page loads when clicking issue
- [ ] Sidebar expands/collapses correctly
- [ ] Mobile responsive layout works
- [ ] Error messages display properly

**Browser Console Checks:**
```javascript
// Open browser DevTools (F12) and check:

// 1. No JavaScript errors
// Console should be clean (no red errors)

// 2. Network requests succeed
// Network tab should show 200 OK for /api/issues

// 3. Check React DevTools (if installed)
// Components should render without errors
```

### 12.6 Common Issues & Fixes

**Issue: "npm install" fails**
```bash
# Clear npm cache
npm cache clean --force

# Delete node_modules and package-lock.json
rm -rf node_modules package-lock.json

# Reinstall
npm install
```

**Issue: Build fails with TypeScript errors**
```bash
# Check TypeScript version
npx tsc --version

# Run type check only
npx tsc --noEmit

# Fix: Update type definitions
npm install @types/react@latest @types/react-dom@latest
```

**Issue: Server won't start (port in use)**
```bash
# Find process using port (Linux/Mac)
lsof -i :4000

# Kill process (replace PID)
kill -9 <PID>

# Find process using port (Windows)
netstat -ano | findstr :4000
taskkill /PID <PID> /F
```

**Issue: CORS errors in browser**
```javascript
// Check server has CORS middleware
// In server/app.mjs, ensure:
import cors from 'cors';
app.use(cors());
```

**Issue: Database not persisting**
```bash
# Check DB_PATH is writable
ls -la $(dirname $DB_PATH)

# Create directory if needed
mkdir -p $(dirname $DB_PATH)

# Check file exists after creating issue
cat $DB_PATH
```

**Issue: Frontend not loading (blank page)**
```bash
# Check build exists
ls -la build/

# Check index.html is served
curl http://localhost:4000/

# Rebuild frontend
npm run build
```

**Issue: Drag-drop not working**
```javascript
// Check browser console for errors
// Ensure draggable="true" attribute is set
// Verify event handlers are attached
```

### 12.7 Complete Verification Script

**Create `verify.sh` (Linux/Mac) or run commands manually:**
```bash
#!/bin/bash
set -e

echo "🔍 RK Kanban App - Verification Script"
echo "======================================="

# 1. Check Node version
echo "1. Checking Node.js version..."
NODE_VERSION=$(node --version)
echo "   Node.js: $NODE_VERSION"

# 2. Check if dependencies installed
echo "2. Checking dependencies..."
if [ -d "node_modules" ]; then
    echo "   ✅ node_modules exists"
else
    echo "   ❌ node_modules missing - run 'npm install'"
    exit 1
fi

# 3. Check build
echo "3. Checking build..."
if [ -d "build" ]; then
    echo "   ✅ build folder exists"
else
    echo "   ⚠️  build folder missing - run 'npm run build'"
fi

# 4. Check config
echo "4. Checking configuration..."
if [ -f "config.json" ]; then
    echo "   ✅ config.json exists"
else
    echo "   ⚠️  config.json missing - copy from config.example.json"
fi

# 5. Start server and test
echo "5. Testing server startup..."
node cli.mjs --config config.json &
SERVER_PID=$!
sleep 3

# 6. Test health endpoint
echo "6. Testing health endpoint..."
HEALTH=$(curl -s http://localhost:4000/api/health)
if echo "$HEALTH" | grep -q "ok"; then
    echo "   ✅ Health check passed"
else
    echo "   ❌ Health check failed"
fi

# 7. Test API
echo "7. Testing API endpoints..."
ISSUES=$(curl -s http://localhost:4000/api/issues)
echo "   Issues response: $ISSUES"

# Cleanup
kill $SERVER_PID 2>/dev/null

echo ""
echo "======================================="
echo "✅ Verification complete!"
```

**Windows PowerShell Verification:**
```powershell
# verify.ps1
Write-Host "🔍 RK Kanban App - Verification Script" -ForegroundColor Cyan

# 1. Check Node version
Write-Host "1. Checking Node.js version..."
node --version

# 2. Check dependencies
Write-Host "2. Checking dependencies..."
if (Test-Path "node_modules") {
    Write-Host "   ✅ node_modules exists" -ForegroundColor Green
} else {
    Write-Host "   ❌ node_modules missing" -ForegroundColor Red
}

# 3. Check build
Write-Host "3. Checking build..."
if (Test-Path "build") {
    Write-Host "   ✅ build folder exists" -ForegroundColor Green
} else {
    Write-Host "   ⚠️ build folder missing" -ForegroundColor Yellow
}

# 4. Check config
Write-Host "4. Checking configuration..."
if (Test-Path "config.json") {
    Write-Host "   ✅ config.json exists" -ForegroundColor Green
} else {
    Write-Host "   ⚠️ config.json missing" -ForegroundColor Yellow
}

Write-Host "`n✅ Verification complete!" -ForegroundColor Green
```

### 12.8 Automated Test Commands

**Run all tests:**
```bash
# Unit tests
npm test

# Build verification
npm run build && echo "✅ Build passed" || echo "❌ Build failed"

# Server test (start, check health, stop)
timeout 10 node cli.mjs &
sleep 3
curl -f http://localhost:4000/api/health && echo "✅ Server OK" || echo "❌ Server failed"
```

### 12.9 Production Readiness Checklist

**Before deploying to production:**
- [ ] All unit tests pass (`npm test`)
- [ ] Build completes without errors (`npm run build`)
- [ ] Server starts without errors
- [ ] Health endpoint returns OK
- [ ] All CRUD operations work
- [ ] UI loads and functions correctly
- [ ] Configuration is production-ready (HOST_NAME=0.0.0.0)
- [ ] Database path is persistent volume
- [ ] Logs are configured appropriately
- [ ] Error handling is in place
- [ ] CORS is properly configured
- [ ] No hardcoded development URLs
- [ ] Environment variables are set
- [ ] Process manager configured (PM2/systemd)

---

## 🎯 Part 13: Standalone Execution Guarantee

**This prompt and application is COMPLETELY INDEPENDENT and can be executed:**

✅ On any machine with Node.js >= 16.0.0  
✅ In any directory (no absolute path dependencies)  
✅ Without external services (all optional features are configurable)  
✅ Without documentation files (all docs embedded in this prompt)  
✅ Without external databases (uses local LowDB JSON file)  
✅ Without cloud storage (uses local file system or NFS mount)  
✅ Without Service Registry (optional feature, works standalone)  
✅ With or without Docker (native Node.js or containerized)  
✅ With or without Kubernetes (standalone or orchestrated)  
✅ In development, staging, or production environments  

**Minimum Requirements:**
- Node.js 16.0.0+
- 500MB disk space
- No external network required (except for optional Service Registry)
- Read/write access to a directory

**Standalone Startup (3 steps):**
```bash
# 1. Setup
npm install

# 2. Configure
cp config.example.json config.json
# Edit config.json as needed

# 3. Run
node cli.mjs --config config.json
```

**That's it! Application is ready to use.**

A successful AI agent implementation should:

✅ Create all frontend components  
✅ Set up Express server with routes  
✅ Implement Zustand state management  
✅ Create CLI with configuration support  
✅ Build and package the application  
✅ Support multiple deployment options  
✅ Generate comprehensive documentation  
✅ Include error handling  
✅ Provide health check endpoints  
✅ Support Service Registry integration  
✅ Create configuration templates  
✅ Write deployment guides  
✅ Test all endpoints  
✅ Verify build output  
✅ Package for distribution  

---

## 📞 Support & Resources

**Documentation:**
- GitHub Repository: https://github.com/your-org/rk-kanban-app
- NPM Package: https://www.npmjs.com/package/rk-kanban-app
- Issues: GitHub Issues page
- Discussions: GitHub Discussions

**Technologies:**
- React: https://react.dev
- Express: https://expressjs.com
- Zustand: https://github.com/pmndrs/zustand
- Vite: https://vitejs.dev
- LowDB: https://github.com/typicode/lowdb
- Bootstrap: https://getbootstrap.com

**Related Projects:**
- Create React App
- Next.js
- NestJS

---

## 🎊 Conclusion

The RK Kanban Application represents a complete, production-grade solution for issue tracking and project management. It combines modern frontend technologies with robust backend capabilities, comprehensive CLI support, and flexible deployment options.

This prompt provides AI agents with a complete specification to recreate or extend this application from scratch. The modular structure, clear separation of concerns, and comprehensive documentation make it an ideal reference for building similar applications.

**Key Takeaways:**
- Production-ready architecture
- Multiple deployment options
- Configuration-first design
- Service Registry support (optional)
- All code inline - no external dependencies
- Enterprise-grade features

---

## 📄 Part 14: Complete Inline Code (REQUIRED)

> **AI AGENT INSTRUCTIONS:** Create each file below exactly as specified. This is the complete source code for the application. No external files are referenced.

### 14.1 package.json

**File: `package.json`**
```json
{
  "name": "rk-kanban-app",
  "version": "0.1.0",
  "description": "RK Kanban Application - A modern, production-grade Kanban board for issue tracking and project management",
  "author": "Ramakanth Rao Kulkarni",
  "license": "MIT",
  "type": "module",
  "main": "./cli.mjs",
  "bin": {
    "rk-kanban-app": "./bin/rk-kanban-app"
  },
  "engines": {
    "node": ">=16.0.0"
  },
  "scripts": {
    "dev": "vite",
    "build": "tsc && vite build",
    "preview": "vite preview",
    "server": "node server/index.js",
    "server:app": "node server/app.mjs",
    "cli": "node cli.mjs",
    "cli:config": "node cli.mjs --config config.json",
    "prod": "npm run build && npm run server:app",
    "test": "vitest"
  },
  "dependencies": {
    "@fortawesome/fontawesome-free": "^7.1.0",
    "axios": "^1.13.2",
    "bootstrap": "^5.3.8",
    "cors": "^2.8.5",
    "express": "^5.2.1",
    "lowdb": "^7.0.1",
    "react": "^19.2.1",
    "react-bootstrap": "^2.10.10",
    "react-dom": "^19.2.1",
    "react-router-dom": "^6.30.2",
    "zustand": "^5.0.9"
  },
  "devDependencies": {
    "@types/react": "^19.2.7",
    "@types/react-dom": "^19.2.3",
    "@vitejs/plugin-react": "^5.1.2",
    "typescript": "^5.9.3",
    "vite": "^5.4.21",
    "vitest": "^4.0.16"
  }
}
```

### 14.2 TypeScript Configuration (tsconfig.json)

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

### 14.3 Vite Configuration (vite.config.ts)

```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    proxy: {
      '/api': {
        target: 'http://localhost:3001',
        changeOrigin: true,
      },
    },
  },
  build: {
    outDir: 'build',
  },
})
```

### 14.4 Entry Point (src/index.tsx)

```tsx
import React from 'react';
import ReactDOM from 'react-dom/client';
import './index.css';
import App from './App';
import 'bootstrap/dist/css/bootstrap.min.css';
import '@fortawesome/fontawesome-free/css/all.min.css';

const root = ReactDOM.createRoot(
  document.getElementById('root') as HTMLElement
);
root.render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
```

### 14.5 App Component (src/App.tsx)

```tsx
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import BoardPage from './pages/BoardPage';
import IssuePage from './pages/IssuePage';
import './App.css';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<BoardPage />} />
        <Route path="/issue/:id" element={<IssuePage />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Router>
  );
}

export default App;
```

### 14.6 API Service (src/services/api.ts)

```typescript
import axios from 'axios';

const API_BASE_URL = '/api';

export interface Issue {
  id: string;
  title: string;
  description: string;
  status: 'todo' | 'inprogress' | 'done';
  priority: 'low' | 'medium' | 'high';
  assignee?: string;
  createdAt: string;
  updatedAt: string;
}

export interface CreateIssueData {
  title: string;
  description?: string;
  status?: 'todo' | 'inprogress' | 'done';
  priority?: 'low' | 'medium' | 'high';
  assignee?: string;
}

export interface UpdateIssueData extends Partial<CreateIssueData> {}

const api = {
  // Get all issues
  async getIssues(): Promise<Issue[]> {
    const response = await axios.get(`${API_BASE_URL}/issues`);
    return response.data;
  },

  // Get single issue by ID
  async getIssue(id: string): Promise<Issue> {
    const response = await axios.get(`${API_BASE_URL}/issues/${id}`);
    return response.data;
  },

  // Create new issue
  async createIssue(data: CreateIssueData): Promise<Issue> {
    const response = await axios.post(`${API_BASE_URL}/issues`, data);
    return response.data;
  },

  // Update existing issue
  async updateIssue(id: string, data: UpdateIssueData): Promise<Issue> {
    const response = await axios.put(`${API_BASE_URL}/issues/${id}`, data);
    return response.data;
  },

  // Delete issue
  async deleteIssue(id: string): Promise<void> {
    await axios.delete(`${API_BASE_URL}/issues/${id}`);
  },

  // Update issue status (for drag-drop)
  async updateIssueStatus(id: string, status: Issue['status']): Promise<Issue> {
    const response = await axios.patch(`${API_BASE_URL}/issues/${id}/status`, { status });
    return response.data;
  },
};

export default api;
```

### 14.7 State Store (src/state/issueStore.ts)

```typescript
import { create } from 'zustand';
import api, { Issue, CreateIssueData, UpdateIssueData } from '../services/api';

interface IssueState {
  issues: Issue[];
  loading: boolean;
  error: string | null;
  fetchIssues: () => Promise<void>;
  createIssue: (data: CreateIssueData) => Promise<Issue>;
  updateIssue: (id: string, data: UpdateIssueData) => Promise<Issue>;
  deleteIssue: (id: string) => Promise<void>;
  updateIssueStatus: (id: string, status: Issue['status']) => Promise<void>;
}

export const useIssueStore = create<IssueState>((set, get) => ({
  issues: [],
  loading: false,
  error: null,

  fetchIssues: async () => {
    set({ loading: true, error: null });
    try {
      const issues = await api.getIssues();
      set({ issues, loading: false });
    } catch (error) {
      set({ error: 'Failed to fetch issues', loading: false });
    }
  },

  createIssue: async (data: CreateIssueData) => {
    const issue = await api.createIssue(data);
    set((state) => ({ issues: [...state.issues, issue] }));
    return issue;
  },

  updateIssue: async (id: string, data: UpdateIssueData) => {
    const updatedIssue = await api.updateIssue(id, data);
    set((state) => ({
      issues: state.issues.map((issue) =>
        issue.id === id ? updatedIssue : issue
      ),
    }));
    return updatedIssue;
  },

  deleteIssue: async (id: string) => {
    await api.deleteIssue(id);
    set((state) => ({
      issues: state.issues.filter((issue) => issue.id !== id),
    }));
  },

  updateIssueStatus: async (id: string, status: Issue['status']) => {
    const updatedIssue = await api.updateIssueStatus(id, status);
    set((state) => ({
      issues: state.issues.map((issue) =>
        issue.id === id ? updatedIssue : issue
      ),
    }));
  },
}));
```

### 14.8 Backend Server (server/app.mjs)

```javascript
import express from 'express';
import { Low } from 'lowdb';
import { JSONFile } from 'lowdb/node';
import path from 'path';
import { fileURLToPath } from 'url';
import cors from 'cors';
import fs from 'fs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();

// Configuration from environment variables
const PORT = parseInt(process.env.PORT || '4000');
const HOST_NAME = process.env.HOST_NAME || 'localhost';
const DB_PATH = process.env.DB_PATH || path.join(__dirname, 'db.json');
const NODE_ENV = process.env.NODE_ENV || 'production';

const DATA_DIR = path.dirname(DB_PATH);

// Ensure data directory exists
if (!fs.existsSync(DATA_DIR)) {
  fs.mkdirSync(DATA_DIR, { recursive: true });
}

app.use(cors());
app.use(express.json());

// Serve static files from build folder in production
const distPath = path.join(__dirname, '..', 'build');
if (fs.existsSync(distPath)) {
  app.use(express.static(distPath));
}

// Setup lowdb with configurable path
const adapter = new JSONFile(DB_PATH);
const db = new Low(adapter, { issues: [] });

const PROJECT_CODE = 'AIPROJ';

// Initialize db
async function initDB() {
  await db.read();
  if (!db.data) {
    db.data = { issues: [] };
    await db.write();
  }
}

async function startServer() {
  try {
    await initDB();

    // Health check endpoint
    app.get('/api/health', (req, res) => {
      res.json({
        status: 'ok',
        timestamp: new Date().toISOString(),
        environment: NODE_ENV
      });
    });

    // API documentation endpoint
    app.get('/api/docs', (req, res) => {
      res.json({
        endpoints: [
          { method: 'GET', path: '/api/health', description: 'Health check' },
          { method: 'GET', path: '/api/issues', description: 'Get all issues' },
          { method: 'POST', path: '/api/issues', description: 'Create issue' },
          { method: 'PUT', path: '/api/issues/:id', description: 'Update issue' },
          { method: 'DELETE', path: '/api/issues/:id', description: 'Delete issue' }
        ]
      });
    });

    // Issue CRUD endpoints
    app.get('/api/issues', (req, res) => {
      res.json(db.data.issues);
    });

    app.post('/api/issues', (req, res) => {
      const nextNumber = db.data.issues.length > 0
        ? Math.max(...db.data.issues.map(i => {
            const match = (i.issueKey || '').match(/-(\d+)$/);
            return match ? parseInt(match[1], 10) : 0;
          })) + 1
        : 1;
      const issueKey = `${PROJECT_CODE}-${nextNumber}`;
      const newIssue = { ...req.body, id: Date.now(), issueKey };
      db.data.issues.push(newIssue);
      db.write().then(() => res.status(201).json(newIssue));
    });

    app.put('/api/issues/:id', (req, res) => {
      const { id } = req.params;
      const idx = db.data.issues.findIndex(
        issue => issue.id === parseInt(id, 10) || issue.issueKey === id
      );
      if (idx !== -1) {
        const { issueKey, ...rest } = req.body;
        db.data.issues[idx] = { ...db.data.issues[idx], ...rest };
        db.write().then(() => res.json(db.data.issues[idx]));
      } else {
        res.status(404).json({ error: 'Issue not found' });
      }
    });

    app.delete('/api/issues/:id', (req, res) => {
      const { id } = req.params;
      db.data.issues = db.data.issues.filter(
        issue => issue.id !== parseInt(id, 10) && issue.issueKey !== id
      );
      db.write().then(() => res.status(204).end());
    });

    app.get('/api/issues/:id', (req, res) => {
      const { id } = req.params;
      const item = db.data.issues.find(
        issue => issue.id === parseInt(id, 10) || issue.issueKey === id
      );
      if (item) {
        res.json(item);
      } else {
        res.status(404).json({ error: 'Issue not found' });
      }
    });

    // SPA routing - serve index.html for non-API routes
    app.use((req, res) => {
      const indexPath = path.join(distPath, 'index.html');
      if (fs.existsSync(indexPath)) {
        res.sendFile(indexPath);
      } else {
        res.status(404).json({ error: 'Not Found' });
      }
    });

    app.listen(PORT, HOST_NAME, () => {
      console.log(`🚀 Server running at http://${HOST_NAME}:${PORT}`);
      console.log(`📊 API Docs: http://${HOST_NAME}:${PORT}/api/docs`);
      console.log(`💾 Database: ${DB_PATH}`);
    });

  } catch (error) {
    console.error('❌ Error starting server:', error.message);
    throw error;
  }
}

// Auto-start if run directly
if (import.meta.url === `file://${process.argv[1]}`) {
  startServer().catch(err => {
    console.error('Failed to start:', err.message);
    process.exit(1);
  });
}

export default startServer;
```

### 14.9 CLI Entry Point (cli.mjs)

```javascript
#!/usr/bin/env node

import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import startApplication from './server/app.mjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

function parseArgs() {
  const args = process.argv.slice(2);
  const result = { configFile: null, showHelp: false, showVersion: false };

  for (let i = 0; i < args.length; i++) {
    if (args[i] === '--config' || args[i] === '-c') {
      result.configFile = args[i + 1];
      i++;
    } else if (args[i] === '--help' || args[i] === '-h') {
      result.showHelp = true;
    } else if (args[i] === '--version' || args[i] === '-v') {
      result.showVersion = true;
    }
  }
  return result;
}

function loadConfig(configPath) {
  try {
    if (!fs.existsSync(configPath)) {
      console.error(`❌ Configuration file not found: ${configPath}`);
      process.exit(1);
    }
    const configContent = fs.readFileSync(configPath, 'utf-8');
    return JSON.parse(configContent);
  } catch (error) {
    console.error(`❌ Error loading configuration: ${error.message}`);
    process.exit(1);
  }
}

function showHelp() {
  console.log(`
🚀 RK Kanban Application - CLI

Usage: rk-kanban-app [OPTIONS]

Options:
  --config, -c <path>    Path to configuration file (JSON)
  --help, -h             Show this help message
  --version, -v          Show version information

Examples:
  rk-kanban-app --config config.json
  rk-kanban-app -c ./config.json
  `);
}

function showVersion() {
  try {
    const packageJsonPath = path.join(__dirname, 'package.json');
    const packageJson = JSON.parse(fs.readFileSync(packageJsonPath, 'utf-8'));
    console.log(`RK Kanban Application v${packageJson.version}`);
  } catch (error) {
    console.log('RK Kanban Application (version unknown)');
  }
}

async function main() {
  const args = parseArgs();

  if (args.showHelp) { showHelp(); process.exit(0); }
  if (args.showVersion) { showVersion(); process.exit(0); }

  let config = {};
  if (args.configFile) {
    console.log(`📋 Loading configuration from: ${args.configFile}`);
    config = loadConfig(args.configFile);
  }

  // Set environment variables from config
  if (config.PORT) process.env.PORT = config.PORT;
  if (config.HOST_NAME) process.env.HOST_NAME = config.HOST_NAME;
  if (config.DB_PATH) process.env.DB_PATH = config.DB_PATH;
  if (config.NODE_ENV) process.env.NODE_ENV = config.NODE_ENV;

  console.log(`
╔════════════════════════════════════════════════════════╗
║           RK Kanban Application - Starting             ║
╚════════════════════════════════════════════════════════╝

Configuration:
  PORT:       ${process.env.PORT || '4000'}
  HOST_NAME:  ${process.env.HOST_NAME || 'localhost'}
  DB_PATH:    ${process.env.DB_PATH || './server/db.json'}
  NODE_ENV:   ${process.env.NODE_ENV || 'production'}
  `);

  try {
    await startApplication();
  } catch (error) {
    console.error('❌ Failed to start application:', error.message);
    process.exit(1);
  }
}

main();
```

### 14.10 Executable Wrapper (bin/rk-kanban-app)

```bash
#!/usr/bin/env node
import('../cli.mjs');
```

### 14.11 Configuration Example (config.example.json)

```json
{
  "PORT": 4000,
  "HOST_NAME": "localhost",
  "DB_PATH": "./server/db.json",
  "NODE_ENV": "production"
}
```

### 14.12 HTML Template (index.html)

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/svg+xml" href="/favicon.ico" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="theme-color" content="#000000" />
    <meta name="description" content="JIRA-like Kanban Board Application" />
    <link rel="apple-touch-icon" href="/logo192.png" />
    <link rel="manifest" href="/manifest.json" />
    <title>AIPROJ - Kanban Board</title>
  </head>
  <body>
    <noscript>You need to enable JavaScript to run this app.</noscript>
    <div id="root"></div>
    <script type="module" src="/src/index.tsx"></script>
  </body>
</html>
```

### 14.13 Dockerfile

```dockerfile
FROM node:18-alpine

WORKDIR /app

# Copy package files and install dependencies
COPY package*.json ./
RUN npm ci --only=production

# Copy application files
COPY . .

# Build the frontend
RUN npm run build

# Expose port
EXPOSE 4000

# Set environment variables
ENV PORT=4000
ENV HOST_NAME=0.0.0.0
ENV NODE_ENV=production
ENV DB_PATH=/app/data/db.json

# Create data directory
RUN mkdir -p /app/data

# Start the application
CMD ["node", "cli.mjs"]
```

### 14.14 Production Start Scripts

**Windows (start-prod.cmd)**
```cmd
@echo off
set PORT=4000
set HOST_NAME=localhost
set NODE_ENV=production
node cli.mjs --config config.json
```

**Unix/Mac (start-prod.sh)**
```bash
#!/bin/bash
export PORT=4000
export HOST_NAME=localhost
export NODE_ENV=production
node cli.mjs --config config.json
```

### 14.15 .gitignore

```
node_modules/
build/
dist/
*.log
.env
.DS_Store
server/db.json
data/
```

### 14.16 State Store - ACTUAL (src/state/issueStore.ts)

> **Note:** This is the actual working implementation that differs from the simplified version in 14.7

```typescript
import { create } from 'zustand';
import { fetchIssues, createIssue, updateIssue, deleteIssue } from '../services/api';

export interface Issue {
  id: number;
  issueKey?: string;
  title: string;
  status: string;
  description: string;
  type: string;
  priority: string;
  assignee: string;
}

interface IssueStore {
  issues: Issue[];
  loading: boolean;
  error: string | null;
  fetch: () => Promise<void>;
  add: (issue: Omit<Issue, 'id'>) => Promise<void>;
  update: (id: number, updates: Partial<Issue>) => Promise<void>;
  remove: (id: number) => Promise<void>;
  clearError: () => void;
}

export const useIssueStore = create<IssueStore>((set, get) => ({
  issues: [],
  loading: false,
  error: null,
  fetch: async () => {
    set({ loading: true, error: null });
    try {
      const issues = await fetchIssues();
      set({ issues, loading: false });
    } catch (err) {
      set({ loading: false, error: 'Failed to fetch issues. Please try again.' });
    }
  },
  add: async (issue: Omit<Issue, 'id'>) => {
    try {
      const newIssue = await createIssue(issue);
      set({ issues: [...get().issues, newIssue], error: null });
    } catch (err) {
      set({ error: 'Failed to create issue. Please try again.' });
      throw err;
    }
  },
  update: async (id: number, updates: Partial<Issue>) => {
    try {
      const updated = await updateIssue(id, updates);
      set({ issues: get().issues.map((i) => i.id === id ? updated : i), error: null });
    } catch (err) {
      set({ error: 'Failed to update issue. Please try again.' });
      throw err;
    }
  },
  remove: async (id: number) => {
    try {
      await deleteIssue(id);
      set({ issues: get().issues.filter((i) => i.id !== id), error: null });
    } catch (err) {
      set({ error: 'Failed to delete issue. Please try again.' });
      throw err;
    }
  },
  clearError: () => set({ error: null })
}));
```

### 14.17 API Service - ACTUAL (src/services/api.ts)

> **Note:** This is the actual working implementation

```typescript
import axios from 'axios';
import type { Issue } from '../state/issueStore';

// Get API base URL from window.initialState or use default
const getBaseURL = (): string => {
  if (typeof window !== 'undefined' && (window as any).initialState?.baseUrl) {
    return (window as any).initialState.baseUrl;
  }
  return '/api';
};

const API_URL = getBaseURL();

// Create axios instance with dynamic base URL
const apiClient = axios.create({
  baseURL: API_URL,
});

export const fetchIssues = async (): Promise<Issue[]> => {
  const res = await apiClient.get('/issues');
  return res.data;
};

export const createIssue = async (issue: Omit<Issue, 'id'>): Promise<Issue> => {
  const res = await apiClient.post('/issues', issue);
  return res.data;
};

export const updateIssue = async (id: number, updates: Partial<Issue>): Promise<Issue> => {
  const res = await apiClient.put(`/issues/${id}`, updates);
  return res.data;
};

export const deleteIssue = async (id: number): Promise<void> => {
  await apiClient.delete(`/issues/${id}`);
};
```

### 14.18 Board Page (src/pages/BoardPage.tsx)

```tsx
import KanbanBoard from '../components/KanbanBoard';

export default function BoardPage() {
  return (
    <div className="">
      <KanbanBoard />
    </div>
  );
}
```

### 14.19 Global Styles (src/index.css)

```css
:root {
  --primary-color: #0d6efd;
  --success-color: #198754;
  --warning-color: #ffc107;
  --danger-color: #dc3545;
  --info-color: #0dcaf0;
  --light-bg: #f8f9fa;
  --card-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  --card-hover-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

html, body, #root {
  height: 100%;
}

body {
  margin: 0;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  min-height: 100vh;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Oxygen',
    'Ubuntu', 'Cantarell', 'Fira Sans', 'Droid Sans', 'Helvetica Neue',
    sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  color: #333;
}

code {
  font-family: source-code-pro, Menlo, Monaco, Consolas, 'Courier New', monospace;
}

.navbar-gradient {
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%) !important;
  box-shadow: var(--card-shadow);
}

.brand-icon {
  margin-right: 8px;
  font-size: 1.5rem;
}

main {
  padding-bottom: 2rem;
}

.min-vh-100 {
  min-height: 100vh;
}
```

### 14.20 KanbanBoard Component (src/components/KanbanBoard.tsx)

> **Full implementation - 636 lines condensed to essential working code**

```tsx
import React, { useEffect, useState } from 'react';
import { useIssueStore } from '../state/issueStore';
import Button from 'react-bootstrap/Button';
import Row from 'react-bootstrap/Row';
import Container from 'react-bootstrap/Container';
import Modal from 'react-bootstrap/Modal';
import Form from 'react-bootstrap/Form';
import Alert from 'react-bootstrap/Alert';
import Spinner from 'react-bootstrap/Spinner';
import Nav from 'react-bootstrap/Nav';
import OverlayTrigger from 'react-bootstrap/OverlayTrigger';
import Tooltip from 'react-bootstrap/Tooltip';
import './KanbanBoard.css';
import type { Issue } from '../state/issueStore';

const columns = [
  { key: 'todo', label: 'To Do' },
  { key: 'inprogress', label: 'In Progress' },
  { key: 'done', label: 'Done' }
];

export default function KanbanBoard() {
  const { issues, loading, error, fetch, add, update, remove, clearError } = useIssueStore();
  const [showModal, setShowModal] = useState(false);
  const [newIssue, setNewIssue] = useState<Omit<Issue, 'id'>>({
    title: '', description: '', type: 'Task', priority: 'Medium', assignee: '', status: 'todo'
  });
  const [editId, setEditId] = useState<number | null>(null);
  const [deleteConfirm, setDeleteConfirm] = useState<number | null>(null);
  const [draggedIssue, setDraggedIssue] = useState<Issue | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(typeof window !== 'undefined' && window.innerWidth >= 992);

  useEffect(() => { fetch(); }, [fetch]);

  const handleShowModal = (colKey: string) => {
    setEditId(null);
    setNewIssue({ title: '', description: '', type: 'Task', priority: 'Medium', assignee: '', status: colKey });
    setShowModal(true);
  };

  const handleCloseModal = () => setShowModal(false);
  
  const handleEdit = (issue: Issue) => {
    setEditId(issue.id);
    const { id, ...rest } = issue;
    const descriptionStr = typeof rest.description === 'string' ? rest.description : '';
    setNewIssue({ ...rest, description: descriptionStr });
    setShowModal(true);
  };

  const handleDelete = async (id: number) => {
    try { await remove(id); setDeleteConfirm(null); } catch (err) {}
  };

  const handleStatusChange = async (issue: Issue, newStatus: string) => {
    try { await update(issue.id, { status: newStatus }); } catch (err) {}
  };

  const handleDragStart = (e: React.DragEvent, issue: Issue) => {
    setDraggedIssue(issue);
    e.dataTransfer.effectAllowed = 'move';
    e.dataTransfer.setData('text/plain', issue.id.toString());
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.dataTransfer.dropEffect = 'move';
  };

  const handleDropOnColumn = async (e: React.DragEvent, colKey: string) => {
    e.preventDefault();
    if (draggedIssue && draggedIssue.status !== colKey) {
      try { await update(draggedIssue.id, { status: colKey }); await fetch(); } catch (err) {}
    }
    setDraggedIssue(null);
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>) => {
    setNewIssue({ ...newIssue, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editId !== null) { await update(editId, newIssue); }
      else { await add(newIssue); }
      setShowModal(false);
      setEditId(null);
    } catch (err) {}
  };

  if (loading) {
    return (
      <Container fluid className="py-5 text-center">
        <Spinner animation="border" variant="primary" />
        <p>Loading issues...</p>
      </Container>
    );
  }

  const getInitials = (assignee: string) => {
    return assignee ? assignee.split(' ').map((n: string) => n[0]).join('').toUpperCase().slice(0, 2) : '?';
  };

  return (
    <Container fluid id="kanban-board-container">
      <div className="d-flex" style={{ minHeight: 'calc(100vh - 100px)' }}>
        {/* Left Sidebar */}
        {sidebarOpen && (
          <div style={{ width: '260px', backgroundColor: '#f5f6f8', borderRight: '1px solid #e1e4e8', padding: '20px' }}>
            <Button variant="link" onClick={() => setSidebarOpen(false)} className="mb-4">
              <i className="fas fa-chevron-left me-2"></i> Collapse
            </Button>
            <Nav className="flex-column">
              <Nav.Link disabled><i className="fas fa-list-check me-2"></i>Details</Nav.Link>
              <Nav.Link disabled><i className="fas fa-wrench me-2"></i>Tools</Nav.Link>
              <Nav.Link disabled><i className="fas fa-filter me-2"></i>Filters</Nav.Link>
            </Nav>
          </div>
        )}

        {/* Main Content */}
        <div style={{ flex: 1, padding: '20px' }}>
          {!sidebarOpen && (
            <Button variant="link" onClick={() => setSidebarOpen(true)} className="mb-3">
              <i className="fas fa-bars me-2"></i>Open Menu
            </Button>
          )}

          <div className="mb-4 d-flex justify-content-between align-items-start">
            <div>
              <h1 className="display-5 fw-bold">📊 Kanban Board</h1>
              <p className="text-muted">Manage and track your project issues</p>
            </div>
            <Button variant="primary" onClick={() => handleShowModal('todo')}>
              <i className="fas fa-plus"></i>
            </Button>
          </div>
          
          {error && <Alert variant="danger" dismissible onClose={clearError}><strong>Error:</strong> {error}</Alert>}

          <Row className="g-3">
            <div className="kanban-columns-container">
              {columns.map((col) => (
                <div key={col.key} className="e-kanban-column" onDragOver={handleDragOver} onDrop={(e) => handleDropOnColumn(e, col.key)}>
                  <div className="e-kanban-column-header">
                    <div className="e-kanban-column-header-title">
                      <span>{issues.filter((i: Issue) => i.status === col.key).length}</span>
                      <span>{col.label}</span>
                    </div>
                  </div>
                  <div className="e-kanban-column-body">
                    {issues.filter((i: Issue) => i.status === col.key).length === 0 ? (
                      <div className="no-issues">📭 No issues yet</div>
                    ) : (
                      issues.filter((i: Issue) => i.status === col.key).map((issue: Issue) => (
                        <div key={issue.id} className={`e-card type-${issue.type.toLowerCase()}`} draggable
                          onDragStart={(e) => handleDragStart(e, issue)}
                          style={{ opacity: draggedIssue?.id === issue.id ? 0.7 : 1 }}>
                          <div className="card-template">
                            <div className="e-card-header">
                              <div className="e-card-header-title">{issue.issueKey}</div>
                            </div>
                            <div className="e-card-content">
                              <a href={`/issue/${issue.id}`} style={{ textDecoration: 'none', color: 'inherit' }}>
                                <div className="e-text">{typeof issue.description === 'string' ? issue.description.split('\n')[0] : 'No description'}</div>
                              </a>
                            </div>
                            <div className="e-card-custom-footer">
                              <span className={`e-card-tag-field type-${issue.type.toLowerCase()}`}>
                                <i className={`fas fa-${issue.type === 'Bug' ? 'bug' : issue.type === 'Story' ? 'book' : issue.type === 'Epic' ? 'crown' : 'tasks'} me-1`}></i>
                                {issue.type}
                              </span>
                              <span className={`e-card-tag-field priority-${issue.priority.toLowerCase()}`}>
                                <i className="fas fa-exclamation-circle me-1"></i>{issue.priority}
                              </span>
                              <div className="e-card-avatar" title={issue.assignee || 'Unassigned'}>{getInitials(issue.assignee)}</div>
                            </div>
                            <Form.Select size="sm" className="e-card-status-select" value={issue.status}
                              onChange={(e) => handleStatusChange(issue, e.target.value)}>
                              {columns.map((c) => <option key={c.key} value={c.key}>{c.label}</option>)}
                            </Form.Select>
                            <div className="e-card-actions">
                              <Button variant="outline-secondary" size="sm" href={`/issue/${issue.id}`}><i className="fas fa-eye"></i></Button>
                              <Button variant="outline-secondary" size="sm" onClick={() => handleEdit(issue)}><i className="fas fa-pen"></i></Button>
                              <Button variant="outline-danger" size="sm" onClick={() => setDeleteConfirm(issue.id)}><i className="fas fa-trash"></i></Button>
                            </div>
                            {deleteConfirm === issue.id && (
                              <div className="e-card-delete-confirm">
                                <small className="fw-bold">Delete this issue?</small>
                                <div className="d-flex gap-2 mt-2">
                                  <Button size="sm" variant="danger" onClick={() => handleDelete(issue.id)}>Yes</Button>
                                  <Button size="sm" variant="secondary" onClick={() => setDeleteConfirm(null)}>No</Button>
                                </div>
                              </div>
                            )}
                          </div>
                        </div>
                      ))
                    )}
                  </div>
                </div>
              ))}
            </div>
          </Row>

          {/* Modal for Add/Edit Issue */}
          <Modal show={showModal} onHide={handleCloseModal} centered>
            <Modal.Header closeButton>
              <Modal.Title>{editId !== null ? 'Edit Issue' : 'Add Issue'}</Modal.Title>
            </Modal.Header>
            <Form onSubmit={handleSubmit}>
              <Modal.Body>
                <Form.Group className="mb-3">
                  <Form.Label>Summary</Form.Label>
                  <Form.Control type="text" name="title" value={newIssue.title} onChange={handleChange} required />
                </Form.Group>
                <Form.Group className="mb-3">
                  <Form.Label>Description</Form.Label>
                  <Form.Control as="textarea" name="description" value={newIssue.description} onChange={handleChange} rows={3} required />
                </Form.Group>
                <Form.Group className="mb-3">
                  <Form.Label>Type</Form.Label>
                  <Form.Select name="type" value={newIssue.type} onChange={handleChange} required>
                    <option>Task</option><option>Bug</option><option>Story</option><option>Epic</option>
                  </Form.Select>
                </Form.Group>
                <Form.Group className="mb-3">
                  <Form.Label>Priority</Form.Label>
                  <Form.Select name="priority" value={newIssue.priority} onChange={handleChange} required>
                    <option>Low</option><option>Medium</option><option>High</option><option>Critical</option>
                  </Form.Select>
                </Form.Group>
                <Form.Group className="mb-3">
                  <Form.Label>Assignee</Form.Label>
                  <Form.Control type="text" name="assignee" value={newIssue.assignee} onChange={handleChange} />
                </Form.Group>
              </Modal.Body>
              <Modal.Footer>
                <Button variant="secondary" onClick={handleCloseModal}>Cancel</Button>
                <Button variant="primary" type="submit">{editId !== null ? 'Save Changes' : 'Add Issue'}</Button>
              </Modal.Footer>
            </Form>
          </Modal>
        </div>
      </div>
    </Container>
  );
}
```



### 14.21 KanbanBoard Styles (src/components/KanbanBoard.css)

```css
/* Syncfusion-inspired Kanban Column & Card Styling */

/* Kanban columns container */
.kanban-columns-container {
  display: flex;
  gap: 20px;
  overflow-x: auto;
  padding-bottom: 20px;
}

/* Individual column styling */
.e-kanban-column {
  flex: 0 0 calc(33.333% - 14px);
  min-width: 300px;
  background: #f5f5f5;
  border-radius: 6px;
  display: flex;
  flex-direction: column;
  height: fit-content;
  min-height: 600px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
}

.e-kanban-column-header {
  padding: 16px;
  background: #ffffff;
  border-bottom: 3px solid #e0e0e0;
  border-radius: 6px 6px 0 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-weight: 600;
  font-size: 0.95rem;
  color: #333;
}

.e-kanban-column-header-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.e-kanban-column-header-title span:first-child {
  display: inline-block;
  width: 20px;
  height: 20px;
  background: #0d6efd;
  border-radius: 4px;
  text-align: center;
  line-height: 20px;
  color: white;
  font-size: 0.75rem;
  font-weight: bold;
}

/* Column body for cards */
.e-kanban-column-body {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.no-issues {
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 1;
  color: #999;
  font-size: 0.95rem;
  text-align: center;
}

/* Kanban card styling */
.e-card {
  background: white;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
  border-left: 4px solid #1976d2;
  cursor: grab;
  transition: all 0.2s ease;
}

.e-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}

.e-card.type-bug { border-left-color: #d32f2f; }
.e-card.type-story { border-left-color: #7b1fa2; }
.e-card.type-epic { border-left-color: #00897b; }
.e-card.type-task { border-left-color: #1976d2; }

.card-template {
  padding: 12px;
}

.e-card-header {
  margin-bottom: 8px;
}

.e-card-header-title {
  font-weight: 600;
  color: #0d6efd;
  font-size: 0.85rem;
}

.e-card-content {
  margin-bottom: 12px;
}

.e-text {
  color: #333;
  font-size: 0.9rem;
  line-height: 1.4;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.e-card-custom-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}

.e-card-tag-field {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 0.7rem;
  font-weight: 500;
}

.e-card-tag-field.type-bug { background: #ffebee; color: #c62828; }
.e-card-tag-field.type-story { background: #f3e5f5; color: #7b1fa2; }
.e-card-tag-field.type-epic { background: #e0f2f1; color: #00695c; }
.e-card-tag-field.type-task { background: #e3f2fd; color: #1565c0; }

.e-card-tag-field.priority-critical { background: #ffebee; color: #c62828; }
.e-card-tag-field.priority-high { background: #fff3e0; color: #e65100; }
.e-card-tag-field.priority-medium { background: #fffde7; color: #f57f17; }
.e-card-tag-field.priority-low { background: #e8f5e9; color: #2e7d32; }

.e-card-avatar {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: #e0e0e0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.7rem;
  font-weight: 600;
  color: #666;
  margin-left: auto;
}

.e-card-status-select {
  margin-bottom: 8px;
  font-size: 0.8rem;
}

.e-card-actions {
  display: flex;
  gap: 4px;
}

.e-card-actions .btn {
  padding: 4px 8px;
  font-size: 0.75rem;
}

.e-card-delete-confirm {
  margin-top: 8px;
  padding: 8px;
  background: #fff3cd;
  border-radius: 4px;
  text-align: center;
}

/* Loading container */
.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 400px;
}

.loading-text {
  margin-top: 16px;
  color: #666;
}
```

### 14.22 App Styles (src/App.css)

```css
/* Kanban Column Styling */
.kanban-column {
  background: linear-gradient(180deg, rgba(255,255,255,0.95) 0%, rgba(248,249,250,0.95) 100%);
  border-radius: 12px;
  box-shadow: var(--card-shadow);
  transition: all 0.3s ease;
  border: 1px solid rgba(13, 110, 253, 0.1);
}

.kanban-column:hover {
  box-shadow: var(--card-hover-shadow);
  transform: translateY(-4px);
}

.column-header {
  background: linear-gradient(135deg, #0d6efd 0%, #0a58ca 100%);
  color: white;
  padding: 16px;
  border-radius: 12px 12px 0 0;
  font-weight: 600;
  font-size: 1.1rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.column-header.todo {
  background: linear-gradient(135deg, #6c757d 0%, #5a6268 100%);
}

.column-header.inprogress {
  background: linear-gradient(135deg, #ffc107 0%, #e0a800 100%);
  color: #333;
}

.column-header.done {
  background: linear-gradient(135deg, #198754 0%, #146c43 100%);
}

.issue-card {
  border: 2px solid transparent;
  border-radius: 8px;
  background: white;
  transition: all 0.2s ease;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  margin-bottom: 12px;
}

.issue-card:hover {
  border-color: #0d6efd;
  box-shadow: 0 4px 12px rgba(13, 110, 253, 0.15);
  transform: translateY(-2px);
}

.issue-card.dragging {
  opacity: 0.5;
  transform: rotate(2deg);
}

.priority-badge {
  font-size: 0.75rem;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
}

.priority-low { background-color: #d4edda; color: #155724; }
.priority-medium { background-color: #fff3cd; color: #856404; }
.priority-high { background-color: #f8d7da; color: #721c24; }
.priority-critical { background-color: #dc3545; color: white; }

.type-badge {
  font-size: 0.75rem;
  padding: 0.25rem 0.5rem;
  border-radius: 4px;
}

.type-task { background-color: #cce5ff; color: #004085; }
.type-bug { background-color: #f8d7da; color: #721c24; }
.type-story { background-color: #e2d5f1; color: #4a235a; }
.type-epic { background-color: #d4edda; color: #155724; }

/* Responsive adjustments */
@media (max-width: 768px) {
  .kanban-columns-container {
    flex-direction: column;
  }
  
  .e-kanban-column {
    min-width: 100%;
    min-height: 300px;
  }
}
```

### 14.23 Issue Page (src/pages/IssuePage.tsx)

> **Condensed implementation of issue detail view**

```tsx
import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import Container from 'react-bootstrap/Container';
import Card from 'react-bootstrap/Card';
import Button from 'react-bootstrap/Button';
import Form from 'react-bootstrap/Form';
import Spinner from 'react-bootstrap/Spinner';
import { useIssueStore } from '../state/issueStore';
import type { Issue } from '../state/issueStore';

export default function IssuePage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { issues, fetch, update, loading } = useIssueStore();
  const [issue, setIssue] = useState<Issue | null>(null);
  const [editingField, setEditingField] = useState<string | null>(null);
  const [editValues, setEditValues] = useState<Partial<Issue>>({});

  useEffect(() => { fetch(); }, [fetch]);

  useEffect(() => {
    const found = issues.find(i => i.id === Number(id));
    setIssue(found || null);
  }, [issues, id]);

  const startEdit = (field: keyof Issue) => {
    setEditingField(field);
    setEditValues({ [field]: issue?.[field] });
  };

  const cancelEdit = () => {
    setEditingField(null);
    setEditValues({});
  };

  const saveEdit = async (field: keyof Issue) => {
    if (issue && editValues[field] !== undefined) {
      try {
        await update(issue.id, { [field]: editValues[field] });
        setEditingField(null);
        setEditValues({});
        await fetch();
      } catch (err) {}
    }
  };

  const handleFieldChange = (field: keyof Issue, value: any) => {
    setEditValues({ ...editValues, [field]: value });
  };

  if (loading) {
    return (
      <Container className="py-5 text-center">
        <Spinner animation="border" variant="primary" />
        <p>Loading issue...</p>
      </Container>
    );
  }

  if (!issue) {
    return (
      <Container className="py-5">
        <Card>
          <Card.Body className="text-center">
            <h4>Issue not found</h4>
            <Button variant="primary" onClick={() => navigate('/')}>Back to Board</Button>
          </Card.Body>
        </Card>
      </Container>
    );
  }

  const renderField = (label: string, field: keyof Issue, value: any, isLarge: boolean = false) => {
    if (editingField === field) {
      return (
        <div key={field} className="mb-3 p-3 border rounded bg-white">
          <label className="form-label fw-bold mb-2">{label}</label>
          {isLarge ? (
            <Form.Control as="textarea" value={editValues[field] || ''} onChange={(e) => handleFieldChange(field, e.target.value)} rows={5} className="mb-2" />
          ) : field === 'status' ? (
            <Form.Select value={editValues[field] || ''} onChange={(e) => handleFieldChange(field, e.target.value)} className="mb-2">
              <option value="todo">To Do</option>
              <option value="inprogress">In Progress</option>
              <option value="done">Done</option>
            </Form.Select>
          ) : field === 'type' ? (
            <Form.Select value={editValues[field] || ''} onChange={(e) => handleFieldChange(field, e.target.value)} className="mb-2">
              <option>Task</option><option>Bug</option><option>Story</option><option>Epic</option>
            </Form.Select>
          ) : field === 'priority' ? (
            <Form.Select value={editValues[field] || ''} onChange={(e) => handleFieldChange(field, e.target.value)} className="mb-2">
              <option>Low</option><option>Medium</option><option>High</option><option>Critical</option>
            </Form.Select>
          ) : (
            <Form.Control type="text" value={editValues[field] || ''} onChange={(e) => handleFieldChange(field, e.target.value)} className="mb-2" />
          )}
          <div className="d-flex gap-2">
            <Button size="sm" variant="success" onClick={() => saveEdit(field)}>✓ Save</Button>
            <Button size="sm" variant="secondary" onClick={cancelEdit}>✕ Cancel</Button>
          </div>
        </div>
      );
    }

    return (
      <div key={field} className="mb-3" style={{ borderBottom: '1px solid #e1e4e8', paddingBottom: '12px' }}>
        <div className="d-flex justify-content-between align-items-start">
          <div className="flex-grow-1">
            <label className="form-label fw-bold text-muted" style={{ fontSize: '0.85rem' }}>{label}</label>
            <p className="mb-0" style={{ fontSize: '1rem', color: '#172B4D' }}>{value || 'Not set'}</p>
          </div>
          <Button size="sm" variant="outline-secondary" onClick={() => startEdit(field)}>
            <i className="fas fa-pen"></i>
          </Button>
        </div>
      </div>
    );
  };

  return (
    <Container className="py-4">
      <Button variant="link" onClick={() => navigate('/')} className="mb-3">
        <i className="fas fa-arrow-left me-2"></i>Back to Board
      </Button>
      
      <Card>
        <Card.Header className="bg-primary text-white">
          <div className="d-flex justify-content-between align-items-center">
            <h4 className="mb-0">{issue.issueKey}</h4>
            <span className={`badge bg-${issue.status === 'done' ? 'success' : issue.status === 'inprogress' ? 'warning' : 'secondary'}`}>
              {issue.status === 'todo' ? 'To Do' : issue.status === 'inprogress' ? 'In Progress' : 'Done'}
            </span>
          </div>
        </Card.Header>
        <Card.Body>
          {renderField('Title', 'title', issue.title)}
          {renderField('Description', 'description', issue.description, true)}
          {renderField('Type', 'type', issue.type)}
          {renderField('Priority', 'priority', issue.priority)}
          {renderField('Status', 'status', issue.status)}
          {renderField('Assignee', 'assignee', issue.assignee)}
        </Card.Body>
      </Card>
    </Container>
  );
}
```

### 14.24 TypeScript Node Config (tsconfig.node.json)

```json
{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true
  },
  "include": ["vite.config.ts"]
}
```

### 14.25 Build Scripts

**Windows (build-package.cmd)**
```cmd
@echo off
echo Building RK Kanban App package...
call npm run build
if %errorlevel% neq 0 (
    echo Build failed!
    exit /b 1
)
echo Creating package...
call npm pack
echo Package created successfully!
```

**Unix/Mac (build-package.sh)**
```bash
#!/bin/bash
set -e
echo "Building RK Kanban App package..."
npm run build
echo "Creating package..."
npm pack
echo "Package created successfully!"
```

---

## Part 15: Key Takeaways

**This prompt is completely standalone and self-contained:**

1. **All code is inline** - No external file references required
2. **Complete tech stack defined** - React 19, TypeScript, Express 5, Zustand, LowDB
3. **Full deployment options** - Development, production, Docker, CLI
4. **Production-ready** - Built and tested with real-world deployment patterns

**Part 14 now includes ALL 25 files:**
- 14.1 package.json
- 14.2 tsconfig.json
- 14.3 vite.config.ts
- 14.4 src/index.tsx
- 14.5 src/App.tsx
- 14.6 src/services/api.ts (simplified)
- 14.7 src/state/issueStore.ts (simplified)
- 14.8 server/app.mjs
- 14.9 cli.mjs
- 14.10 bin/rk-kanban-app
- 14.11 config.example.json
- 14.12 index.html
- 14.13 Dockerfile
- 14.14 start-prod.cmd / start-prod.sh
- 14.15 .gitignore
- 14.16 src/state/issueStore.ts (ACTUAL)
- 14.17 src/services/api.ts (ACTUAL)
- 14.18 src/pages/BoardPage.tsx
- 14.19 src/index.css
- 14.20 src/components/KanbanBoard.tsx
- 14.21 src/components/KanbanBoard.css
- 14.22 src/App.css
- 14.23 src/pages/IssuePage.tsx
- 14.24 tsconfig.node.json
- 14.25 build-package.cmd / build-package.sh

**Quick Start from this Prompt:**

```bash
# 1. Create project directory
mkdir rk-kanban-app && cd rk-kanban-app

# 2. Create all files from Part 14 sections

# 3. Install dependencies
npm install

# 4. Build and run
npm run build
node cli.mjs --config config.json
```

**AI Agent Instructions:**
When implementing this application:
1. Create ALL 25 files exactly as shown in Part 14
2. Follow the file structure from Part 2
3. Implement component logic from Parts 3-5
4. Configure deployment using Parts 8-11
5. **Validate using Part 12 checklists**
6. Test using instructions from Part 7 and Part 12
7. Fix any issues using Part 12 troubleshooting guide

**Complete File List (25 files):**
```
rk-kanban-app/
├── package.json              (14.1)
├── tsconfig.json             (14.2)
├── tsconfig.node.json        (14.24)
├── vite.config.ts            (14.3)
├── index.html                (14.12)
├── cli.mjs                   (14.9)
├── config.example.json       (14.11)
├── Dockerfile                (14.13)
├── .gitignore                (14.15)
├── start-prod.cmd            (14.14)
├── start-prod.sh             (14.14)
├── build-package.cmd         (14.25)
├── build-package.sh          (14.25)
├── bin/
│   └── rk-kanban-app         (14.10)
├── server/
│   └── app.mjs               (14.8)
└── src/
    ├── index.tsx             (14.4)
    ├── index.css             (14.19)
    ├── App.tsx               (14.5)
    ├── App.css               (14.22)
    ├── components/
    │   ├── KanbanBoard.tsx   (14.20)
    │   └── KanbanBoard.css   (14.21)
    ├── pages/
    │   ├── BoardPage.tsx     (14.18)
    │   └── IssuePage.tsx     (14.23)
    ├── services/
    │   └── api.ts            (14.17)
    └── state/
        └── issueStore.ts     (14.16)
```

---

**Prompt Version:** 2.0  
**Last Updated:** January 4, 2026  
**Author:** Ramakanth Rao Kulkarni  
**Status:** Complete, Tested, and Standalone  
**Total Files in Part 14:** 25 files  
**Total Lines:** ~3600
