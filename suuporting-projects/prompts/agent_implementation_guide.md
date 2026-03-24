# AI Agent Implementation Guide - RK Kanban Application

**Purpose:** Detailed instructions for AI agents/LLMs to recreate the RK Kanban Application  
**Target Agents:** Copilot, Gemini CLI, Claude, ChatGPT, or similar AI assistants  
**Date:** January 4, 2026

---

## 🤖 Part 1: Agent Execution Strategy

### 1.1 Chunked Execution Plan

**To avoid response limit errors, execute in these phases:**

**Phase 1: Project Setup (10 minutes)**
- [ ] Create project directory structure
- [ ] Initialize package.json
- [ ] Install dependencies
- [ ] Create TypeScript configuration
- [ ] Set up Vite build tool

**Phase 2: Frontend Components (20 minutes)**
- [ ] Create React components structure
- [ ] Build KanbanBoard component
- [ ] Build IssuePage component
- [ ] Build BoardPage component
- [ ] Create App.tsx with routing

**Phase 3: Styling (10 minutes)**
- [ ] Create CSS for KanbanBoard
- [ ] Add Syncfusion-inspired styling
- [ ] Create responsive layout
- [ ] Add drag-drop visual effects

**Phase 4: State Management (10 minutes)**
- [ ] Create Zustand store
- [ ] Define issue interfaces
- [ ] Implement store actions
- [ ] Add store persistence

**Phase 5: Backend Setup (15 minutes)**
- [ ] Create Express server (app.mjs)
- [ ] Set up database (LowDB)
- [ ] Create API endpoints
- [ ] Add health checks
- [ ] Configure CORS

**Phase 6: CLI & Configuration (10 minutes)**
- [ ] Create cli.mjs entry point
- [ ] Create bin/rk-kanban-app wrapper
- [ ] Create config.example.json
- [ ] Add environment variable support

**Phase 7: Build & Packaging (10 minutes)**
- [ ] Create build scripts
- [ ] Test production build
- [ ] Create tarball scripts
- [ ] Verify package.json

**Phase 8: Documentation (20 minutes)**
- [ ] Create README.md
- [ ] Create CLI-USAGE.md
- [ ] Create PACKAGING.md
- [ ] Create deployment guides
- [ ] Create configuration examples

**Total Estimated Time: ~2-3 hours for complete setup**

### 1.2 Response Limit Management

**If approaching response limit:**
- Save current progress immediately
- Create a checkpoint/milestone file
- Output summary of what was completed
- List next steps clearly
- Include specific file paths for continuation

**Example Checkpoint:**
```
✅ COMPLETED:
- Project setup
- Frontend components
- Styling

❌ PENDING:
- Backend setup (start with express server creation)
- Next file: server/app.mjs

Last Command: npm install
Next Command: Create src/components/KanbanBoard.tsx
```

### 1.3 File Creation Sequence

**Create files in this order to manage dependencies:**

1. `package.json` (before npm install)
2. `tsconfig.json` (before TypeScript files)
3. `vite.config.ts` (before build)
4. Component files (after setup)
5. Server files (independent)
6. CLI files (near end)
7. Configuration files (last)

---

## 📋 Part 2: Step-by-Step Creation Guide

### Step 1: Initialize Project

```bash
mkdir rk-kanban-app
cd rk-kanban-app
npm init -y
npm install --save react react-dom react-router-dom zustand axios bootstrap react-bootstrap @fortawesome/fontawesome-free
npm install --save-dev typescript vite @vitejs/plugin-react vitest @testing-library/react
```

### Step 2: Create TypeScript Configuration

```bash
npx tsc --init
```

Edit `tsconfig.json` for strict mode.

### Step 3: Create Vite Configuration

Create `vite.config.ts`:
- Add React plugin
- Configure build output
- Set up dev server

### Step 4: Create Project Structure

```bash
mkdir -p src/components src/pages src/services src/state public server bin
touch src/index.tsx src/App.tsx src/index.css
touch src/components/KanbanBoard.tsx src/components/KanbanBoard.css
touch src/pages/BoardPage.tsx src/pages/IssuePage.tsx
touch src/services/api.ts src/state/issueStore.ts
touch server/app.mjs
touch cli.mjs bin/rk-kanban-app
touch config.example.json
```

### Step 5: Create Frontend Files

**Priority Order:**
1. `src/state/issueStore.ts` (core state)
2. `src/components/KanbanBoard.tsx` (main UI)
3. `src/pages/BoardPage.tsx` (page wrapper)
4. `src/pages/IssuePage.tsx` (detail view)
5. `src/App.tsx` (root component)
6. `src/index.tsx` (entry point)
7. CSS files (styling)

### Step 6: Create Backend Files

**Priority Order:**
1. `server/app.mjs` (main server)
2. `src/client-adapter.mjs` (service registry)
3. `cli.mjs` (CLI entry point)
4. `bin/rk-kanban-app` (NPM wrapper)

### Step 7: Create Configuration

1. `package.json` (update with scripts and metadata)
2. `config.example.json` (template)
3. `config.json` (sample)
4. `tsconfig.json` (TypeScript config)
5. `vite.config.ts` (build config)

### Step 8: Create Build Scripts

1. `build-package.cmd` (Windows)
2. `build-package.sh` (Unix)

### Step 9: Create Documentation

1. `README.md`
2. `CLI-USAGE.md`
3. `PACKAGING.md`
4. `DISTRIBUTION.md`
5. `DEPLOYMENT.md`
6. `PRODUCTION.md`
7. `QUICKREF.md`

### Step 10: Test & Verify

```bash
npm run build        # Test build
npm run prod         # Test production run
node cli.mjs --help  # Test CLI
```

---

## 🔍 Part 3: Key Implementation Details

### 3.1 Frontend Architecture

**Component Hierarchy:**
```
App
├── Navbar
├── Routes
│   ├── BoardPage
│   │   └── KanbanBoard
│   │       ├── ColumnContainer (×3)
│   │       │   └── IssueCard (×n)
│   │       └── Modal (Create/Edit)
│   └── IssuePage
└── Footer
```

**State Flow:**
```
Zustand Store
├── Fetch Issues → Display
├── Create Issue → Add to Store → API
├── Update Issue → Update Store → API
├── Delete Issue → Remove from Store → API
└── Drag-Drop → Update Status → API
```

### 3.2 Backend Architecture

**Express Routes:**
```
GET  /                    → Serve index.html
GET  /api/health          → Health check
GET  /api/docs            → Documentation
GET  /api/issues          → List issues
POST /api/issues          → Create issue
GET  /api/issues/:id      → Get issue
PUT  /api/issues/:id      → Update issue
DELETE /api/issues/:id    → Delete issue
GET  /api/kanban/stats    → Statistics
```

**Middleware Stack:**
```
CORS
↓
JSON Parser
↓
Static File Serving (dist/)
↓
API Routes
↓
SPA Catch-All (index.html)
```

### 3.3 Configuration Loading Order

**Priority (Highest to Lowest):**
1. Environment Variables (process.env.*)
2. Configuration File (config.json)
3. Command-line Defaults
4. Built-in Defaults

**Example:**
```bash
# This order:
PORT=5000 node cli.mjs --config config.json

# Results in:
# 1. Check process.env.PORT → 5000
# 2. Load config.json
# 3. PORT from env wins
# 4. Result: PORT = 5000
```

### 3.4 Database Operations

**Issue Storage Schema:**
```javascript
{
  id: number,                    // Unique numeric ID
  issueKey: string,              // Auto-generated "AIPROJ-1"
  title: string,                 // Issue title
  description: string,           // Full description
  type: string,                  // Bug, Story, Epic, Task
  priority: string,              // Low, Medium, High, Critical
  status: string,                // To Do, In Progress, Done
  assignee: string,              // Person assigned
  createdAt: timestamp,          // Creation time
  updatedAt: timestamp           // Last update
}
```

**Database File Structure:**
```json
{
  "issues": [
    { "id": 1, "issueKey": "AIPROJ-1", ... },
    { "id": 2, "issueKey": "AIPROJ-2", ... }
  ]
}
```

---

## 🎯 Part 4: Critical Implementation Points

### 4.1 Must-Have Features

**Frontend:**
- [ ] Drag-and-drop between columns
- [ ] Modal for issue creation
- [ ] Issue edit functionality
- [ ] Delete confirmation
- [ ] Responsive layout
- [ ] Real-time status updates
- [ ] Error handling

**Backend:**
- [ ] Auto-generating issue keys
- [ ] Database auto-creation
- [ ] Environment variable support
- [ ] Health check endpoint
- [ ] Error responses
- [ ] CORS enabled

**CLI:**
- [ ] Config file loading
- [ ] Help command
- [ ] Version command
- [ ] Error messages
- [ ] Startup display

### 4.2 Don't Forget

- [ ] File permissions for database
- [ ] CORS configuration
- [ ] Error handling in API
- [ ] TypeScript strict mode
- [ ] CSS vendor prefixes
- [ ] Accessibility IDs
- [ ] Console error handling
- [ ] Loading states
- [ ] Empty state UI

### 4.3 Common Pitfalls to Avoid

**Frontend:**
- ❌ Using CJS imports with ES modules config
- ❌ Forgetting CSS files
- ❌ Not handling async operations
- ❌ Missing error boundaries
- ✅ Use `import` for ES modules
- ✅ Verify CSS is imported
- ✅ Wrap API calls with try-catch
- ✅ Add error handling

**Backend:**
- ❌ Hardcoding configuration values
- ❌ Not creating database directory
- ❌ Forgetting Content-Type headers
- ❌ Not handling file I/O errors
- ✅ Use environment variables
- ✅ Use `fs.mkdirSync({ recursive: true })`
- ✅ Set Content-Type: application/json
- ✅ Wrap I/O in try-catch blocks

**Build:**
- ❌ Building without cleaning dist/
- ❌ Forgetting dependencies in package.json
- ❌ Not testing the build output
- ✅ Clean dist/ before build
- ✅ Verify all dependencies listed
- ✅ Test with `npm run prod`

---

## 🧪 Part 5: Testing Checklist

### 5.1 Functionality Tests

**Frontend:**
```
[ ] Kanban board displays
[ ] Create issue modal opens
[ ] Create issue submits
[ ] Issue appears on board
[ ] Can drag issue between columns
[ ] Issue status updates on drag
[ ] Edit modal opens
[ ] Edit submits changes
[ ] Delete confirmation shows
[ ] Delete removes issue
[ ] Sidebar opens/closes
[ ] Responsive on mobile
```

**Backend:**
```
[ ] Server starts without errors
[ ] GET /api/issues returns array
[ ] POST /api/issues creates issue
[ ] Issue has issueKey
[ ] issueKey is sequential
[ ] GET /api/issues/:id returns issue
[ ] PUT /api/issues/:id updates
[ ] issueKey cannot be changed on update
[ ] DELETE /api/issues/:id removes
[ ] GET /api/health returns ok
[ ] GET /api/kanban/stats returns stats
```

**CLI:**
```
[ ] node cli.mjs --help shows help
[ ] node cli.mjs --version shows version
[ ] node cli.mjs without args starts
[ ] node cli.mjs --config config.json loads config
[ ] Environment variables override config
[ ] Invalid config shows error
[ ] Server configuration displays on start
```

### 5.2 Performance Tests

```bash
# Check build time
npm run build                   # Should be < 10s

# Check bundle sizes
npm run build                   # dist/ should be ~500KB

# Check startup time
time node cli.mjs --config config.json
                                # Should be < 2s

# Check API response time
curl -w "%{time_total}\n" http://localhost:4000/api/health
                                # Should be < 100ms
```

### 5.3 Integration Tests

```javascript
// Test full flow
1. Start server
2. Create issue via API
3. Verify in database
4. Update issue via API
5. Verify update
6. Delete issue via API
7. Verify deletion
8. Verify issue removed from file
```

---

## 📊 Part 6: Monitoring & Troubleshooting

### 6.1 Health Checks

**Check server health:**
```bash
curl http://localhost:4000/api/health
```

**Expected response:**
```json
{
  "status": "ok",
  "timestamp": "2026-01-04T...",
  "serviceName": "rk-kanban-app",
  "environment": "production"
}
```

### 6.2 Common Issues

**Issue: Port already in use**
```bash
# Solution: Use different port
PORT=5000 node cli.mjs --config config.json
```

**Issue: Database not created**
```bash
# Solution: Create directory
mkdir -p data
# Server will auto-create db.json
```

**Issue: Config file not found**
```bash
# Solution: Create from template
cp config.example.json config.json
```

**Issue: Module not found**
```bash
# Solution: Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

### 6.3 Debugging

**Enable detailed logging:**
```bash
DEBUG=* node cli.mjs --config config.json
```

**Check database content:**
```bash
cat data/db.json | jq '.'        # Format JSON
cat data/db.json | jq '.issues | length'  # Count issues
```

**Check network:**
```bash
netstat -tulpn | grep 4000       # Check port listening
```

---

## 🎯 Part 7: Success Metrics

### 7.1 Build Verification

```bash
✅ npm run build completes without errors
✅ dist/ folder contains index.html
✅ dist/assets/ contains JS and CSS files
✅ Build size is reasonable (~500KB)
✅ No console errors during build
```

### 7.2 Runtime Verification

```bash
✅ Server starts without errors
✅ Health check responds
✅ Can create issues via API
✅ Can retrieve issues via API
✅ Can update issues via API
✅ Can delete issues via API
✅ Frontend loads at http://localhost:4000
✅ Drag-drop works on board
```

### 7.3 CLI Verification

```bash
✅ node cli.mjs --version shows version
✅ node cli.mjs --help shows help
✅ node cli.mjs loads config correctly
✅ Environment variables override config
✅ Server starts via CLI
✅ Startup display shows configuration
```

### 7.4 Deployment Verification

```bash
✅ Tarball can be created
✅ Tarball can be extracted
✅ Application runs from tarball
✅ NPM install -g works
✅ Docker image builds
✅ Docker container runs
```

---

## 🚀 Part 8: Optimization Tips for AI Agents

### 8.1 Code Generation Strategy

**For AI agents generating code:**

1. **Use templates:** Generate one component, then use as template for similar ones
2. **Batch similar operations:** Generate multiple CSS classes at once
3. **Reuse patterns:** Apply same pattern to multiple endpoints
4. **Modularize:** Break large files into smaller logical pieces
5. **Comment inline:** Add helpful comments for clarity

### 8.2 File Size Management

**To keep files manageable:**

- Components: Aim for < 500 lines
- Server files: Aim for < 300 lines
- CSS: Organize by component
- Tests: One test file per component

### 8.3 Dependency Management

**Always verify:**
- Dependency versions are compatible
- No peer dependency conflicts
- Security vulnerabilities checked
- Unnecessary dependencies removed

### 8.4 Documentation Generation

**Automate documentation:**
- Generate configuration docs from code
- Create API docs from route definitions
- Generate changelog from commits
- Create architecture diagrams

---

## 📝 Part 9: Implementation Checklist

### Initialization
- [ ] Create project directory
- [ ] Initialize npm project
- [ ] Create gitignore
- [ ] Create git repository

### Dependencies
- [ ] Install production dependencies
- [ ] Install dev dependencies
- [ ] Verify no conflicts
- [ ] Update package.json

### Configuration Files
- [ ] Create tsconfig.json
- [ ] Create vite.config.ts
- [ ] Create .env.example
- [ ] Create config.example.json

### Frontend
- [ ] Create project structure
- [ ] Create state management
- [ ] Create components
- [ ] Create styling
- [ ] Create routing
- [ ] Create services

### Backend
- [ ] Create Express server
- [ ] Create routes
- [ ] Create database setup
- [ ] Create middleware
- [ ] Add error handling

### CLI
- [ ] Create CLI entry point
- [ ] Create bin wrapper
- [ ] Add help command
- [ ] Add version command
- [ ] Add config loading

### Build
- [ ] Create build script (Windows)
- [ ] Create build script (Unix)
- [ ] Test production build
- [ ] Verify output sizes

### Documentation
- [ ] Create README
- [ ] Create CLI guide
- [ ] Create deployment guide
- [ ] Create packaging guide
- [ ] Create examples

### Testing
- [ ] Manual feature tests
- [ ] API endpoint tests
- [ ] CLI tests
- [ ] Build verification
- [ ] Deployment tests

### Deployment
- [ ] Package tarball
- [ ] Test tarball extraction
- [ ] Docker image
- [ ] Kubernetes manifests
- [ ] Systemd service

---

## 🎊 Conclusion

This guide provides AI agents with a structured, chunked approach to implementing the RK Kanban Application. By following the phase-based execution plan and monitoring response limits, agents can successfully recreate the entire application while managing token usage effectively.

**Key Success Factors:**
1. Follow chunked execution phases
2. Test after each major phase
3. Save checkpoints frequently
4. Refer to project_prompt.md for specifications
5. Verify all endpoints work
6. Check build output
7. Test deployment options

---

**Guide Version:** 1.0  
**Last Updated:** January 4, 2026  
**Designed for:** AI Agents, Copilot, Claude, Gemini CLI
