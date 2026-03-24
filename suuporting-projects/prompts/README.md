# 🤖 AI Agent Prompt Reference Guide

**Purpose:** Quick guide for using the AI prompts to recreate RK Kanban Application  
**Date:** January 4, 2026  
**Status:** Ready to use

---

## 📂 Files in This Folder

### 1. `project_prompt.md` (12 parts, comprehensive)

**Use this for:** Complete project specification  
**When to use:** Starting from scratch, need full context  
**Length:** ~4000 lines, covers everything

**Contains:**
- Part 1: Project Overview & Specification
- Part 2: File Structure & Components
- Part 3: Implementation Instructions
- Part 4: Configuration & Customization
- Part 5: Features & Capabilities
- Part 6: Deployment Scenarios
- Part 7: Quality Assurance
- Part 8: Documentation Requirements
- Part 9: Deliverables Checklist
- Part 10: Getting Started
- Part 11: Common Tasks & Solutions
- Part 12: Success Criteria

**How to use:**
```
1. Copy entire file to AI agent
2. Ask: "Create this application following this specification"
3. Agent will generate code phase by phase
4. Monitor for response limits
5. Save checkpoints
```

### 2. `agent_implementation_guide.md` (9 parts, operational)

**Use this for:** Step-by-step implementation guidance  
**When to use:** Managing AI agent execution, avoiding response limits  
**Length:** ~3000 lines, focused on execution

**Contains:**
- Part 1: Agent Execution Strategy (chunked phases)
- Part 2: Step-by-Step Creation Guide
- Part 3: Key Implementation Details
- Part 4: Critical Implementation Points
- Part 5: Testing Checklist
- Part 6: Monitoring & Troubleshooting
- Part 7: Success Metrics
- Part 8: Optimization Tips for AI Agents
- Part 9: Implementation Checklist

**How to use:**
```
1. Copy execution strategy section
2. Have AI agent follow chunked phases
3. After each phase, verify with checklist
4. Save checkpoint before next phase
5. Use troubleshooting section if issues arise
```

---

## 🚀 Quick Start Scenarios

### Scenario 1: "Generate Complete Application"

**Command:**
```
You are a full-stack developer. Using the specification in this prompt,
create the complete RK Kanban Application step by step.
Follow the chunked execution plan to manage response length.
After each major section, provide a checkpoint summary.
```

**File to use:** `project_prompt.md` Part 1-3

**Expected duration:** 3-4 interactions

---

### Scenario 2: "Generate with Checkpoints"

**Command:**
```
I will guide you through creating the RK Kanban Application using checkpoints.
Follow the 8-phase plan from the implementation guide.
After each phase, wait for my confirmation before continuing.
Provide file creation summary after each phase.
```

**File to use:** `agent_implementation_guide.md` Part 1

**Expected duration:** 8 separate interactions (one per phase)

---

### Scenario 3: "Just the Frontend"

**Command:**
```
Using project_prompt.md, create only the Frontend for RK Kanban Application.
Include:
- React components (KanbanBoard, IssuePage, BoardPage)
- Zustand state management
- React Router setup
- CSS styling
- TypeScript types

Skip the backend for now.
```

**File to use:** `project_prompt.md` Part 2 (Frontend Components)

**Expected duration:** 1-2 interactions

---

### Scenario 4: "Just the Backend"

**Command:**
```
Using project_prompt.md, create only the Backend for RK Kanban Application.
Include:
- Express server
- LowDB database setup
- API endpoints (CRUD + health)
- CLI entry point
- Configuration loading

Skip the frontend build for now.
```

**File to use:** `project_prompt.md` Part 2 (Backend Files) + Part 3

**Expected duration:** 1-2 interactions

---

### Scenario 5: "Deployment Only"

**Command:**
```
Using project_prompt.md Part 6, help me set up deployment for RK Kanban Application.
I already have the application built.
Create:
- Docker configuration
- Kubernetes manifests
- Systemd service file
- Configuration files for production
- Load balancer configuration
```

**File to use:** `project_prompt.md` Part 6

**Expected duration:** 1-2 interactions

---

## 📋 How to Use These Prompts

### Method 1: Copy-Paste Entire Prompt

```bash
# 1. Read entire project_prompt.md
# 2. Copy all content
# 3. Paste into AI agent (e.g., ChatGPT, Claude, Gemini)
# 4. Add instruction: "Create this application phase by phase"
# 5. Wait for response
```

**Result:** Complete application generated

### Method 2: Copy Part by Part

```bash
# 1. Start with Part 1-3 of project_prompt.md
# 2. Paste into AI agent
# 3. Wait for frontend generation
# 4. Checkpoint - verify output
# 5. Copy Part 3 (Backend)
# 6. Paste into same conversation
# 7. Ask: "Continue with backend implementation"
```

**Result:** Controlled, staged implementation

### Method 3: Use Implementation Guide

```bash
# 1. Read agent_implementation_guide.md Part 1
# 2. Follow 8-phase execution plan
# 3. For each phase, use corresponding section from project_prompt.md
# 4. After each phase, verify with testing checklist
# 5. Save checkpoint before next phase
```

**Result:** Robust, well-tested implementation

### Method 4: Generate Configuration

```bash
# 1. Use project_prompt.md Part 4 (Configuration)
# 2. Ask AI: "Generate configuration files for these scenarios"
# 3. Generate: development, staging, production configs
# 4. Generate: Docker config, Kubernetes manifest, Systemd service
```

**Result:** Production-ready configurations

### Method 5: Generate Documentation

```bash
# 1. Use project_prompt.md Part 8 (Documentation)
# 2. Ask AI: "Generate documentation for this application"
# 3. Include: README, CLI guide, deployment guide
# 4. Create: API documentation, troubleshooting guide
```

**Result:** Complete documentation suite

---

## 🎯 Response Limit Management

### If Response Is Getting Too Long

**Signal:** AI agent says "I've reached response limit" or output cuts off

**Action:**
```bash
1. Save current output
2. Copy agent_implementation_guide.md Part 1.2 (Response Limit Management)
3. Ask AI to create checkpoint summary
4. Continue from checkpoint in next message
```

**Example:**
```
Based on Part 1.2 of the implementation guide, save your progress:

✅ COMPLETED:
[List what was done]

❌ PENDING:
[List what's remaining]

📁 KEY FILES CREATED:
[List new files]

🚀 NEXT STEPS:
[Specific next actions]
```

### Checkpoint Template

```markdown
# Checkpoint: [Phase Name]

## Completed
- [Item 1]
- [Item 2]

## Files Created
- src/components/KanbanBoard.tsx ✅
- server/app.mjs ✅

## Next Phase
- [Specific action to resume from]

## Resume Command
[Exact command to start next section]
```

---

## 🔍 Verification Checklists

### After Frontend Generation

Use `agent_implementation_guide.md` Part 5.1:

```
[ ] Kanban board displays correctly
[ ] Create issue modal works
[ ] Drag-drop functionality works
[ ] Issue appears on board after creation
[ ] Sidebar opens/closes
[ ] Responsive on mobile
```

### After Backend Generation

```
[ ] Server starts without errors
[ ] GET /api/issues returns array
[ ] POST /api/issues creates issue
[ ] DELETE /api/issues removes issue
[ ] /api/health endpoint works
[ ] Database file auto-creates
```

### After CLI Generation

```
[ ] node cli.mjs --help shows help
[ ] node cli.mjs --version shows version
[ ] Config file loads correctly
[ ] Environment variables override config
[ ] Server starts via CLI
```

---

## 💡 Pro Tips for AI Agents

### Tip 1: Use Section References

Instead of repeating spec, reference it:

```
❌ WRONG:
"The configuration should have PORT, HOST_NAME, DB_PATH..."

✅ RIGHT:
"As specified in project_prompt.md Part 4.1, implement configuration options..."
```

### Tip 2: Save Code Between Interactions

```
// After each phase, save:
1. File list (paths)
2. Line counts
3. Key checksum (first 100 chars of each file)
4. Status of dependencies
```

### Tip 3: Batch Similar Work

```
✅ Good:
"Generate all 3 components (KanbanBoard, IssuePage, BoardPage) 
following the pattern in Part 2.1"

❌ Not optimal:
"Generate KanbanBoard component... 
[wait for response] 
Now generate IssuePage component..."
```

### Tip 4: Test Incrementally

```
After each major section, verify:
1. File syntax (no parse errors)
2. Dependencies (all imports available)
3. File paths (match structure)
4. Function signatures (match spec)
```

### Tip 5: Track Dependencies

```
Keep a manifest:
- Frontend dependencies installed
- Backend dependencies installed
- All imports resolved
- Version conflicts checked
```

---

## 📊 Expected Artifacts

### By Phase 1 (Setup)
- [ ] package.json (updated)
- [ ] tsconfig.json
- [ ] vite.config.ts
- [ ] Directory structure

### By Phase 2 (Frontend)
- [ ] KanbanBoard.tsx
- [ ] IssuePage.tsx
- [ ] BoardPage.tsx
- [ ] App.tsx
- [ ] issueStore.ts

### By Phase 3 (Styling)
- [ ] KanbanBoard.css (~400 lines)
- [ ] App.css
- [ ] index.css

### By Phase 4 (State)
- [ ] issueStore.ts (complete)
- [ ] TypeScript interfaces

### By Phase 5 (Backend)
- [ ] server/app.mjs (~265 lines)
- [ ] Database initialized
- [ ] API endpoints working

### By Phase 6 (CLI)
- [ ] cli.mjs (~140 lines)
- [ ] bin/rk-kanban-app
- [ ] config.example.json

### By Phase 7 (Build)
- [ ] npm run build works
- [ ] dist/ folder generated
- [ ] build-package.cmd
- [ ] build-package.sh

### By Phase 8 (Docs)
- [ ] README.md
- [ ] CLI-USAGE.md
- [ ] PACKAGING.md
- [ ] Configuration examples

---

## 🛠️ Troubleshooting AI Agent Issues

### Issue: "Response too long, cutting off"

**Solution from Part 1.2:**
```
Use checkpoint system - save progress and resume in next interaction
Reference: agent_implementation_guide.md Part 1.2
```

### Issue: "Module not found errors"

**Solution from Part 4.2:**
```
Verify all dependencies in package.json
Review imports against dependency list
Ensure path resolution correct
Check for CJS/ESM mismatches
```

### Issue: "Different file from specification"

**Solution:**
```
Review project_prompt.md Part 2 for exact structure
Verify file paths match
Check line counts are reasonable
Confirm content matches description
```

### Issue: "Build fails"

**Solution from Part 5.3:**
```
Check dist/ folder created
Verify bundle sizes reasonable
Check for TypeScript errors
Ensure all assets included
Test with npm run prod
```

---

## 📞 Quick Reference Commands

### For Starting Conversation with AI

```
"Based on the RK Kanban Application specification in the attached prompt,
generate [COMPONENT/PHASE] following the chunked execution plan.
Reference: [FILE.md Part #]"
```

### For Continuing After Checkpoint

```
"Continue from checkpoint - Phase [N].
Previous completion: [summary]
Next phase: [specific action]
Reference: [FILE.md Part #] Step [#]"
```

### For Fixing Issues

```
"The generated [COMPONENT] has [ISSUE].
According to [FILE.md Part #], it should [SPECIFICATION].
Please correct: [SPECIFIC INSTRUCTION]"
```

### For Verification

```
"Verify the generated [COMPONENT] against:
- [FILE.md Part #] - [spec section]
- [CHECKLIST from Part #]
Provide checklist results"
```

---

## ✨ Success Indicators

### Phase Completion Signals

- ✅ Specific files created (verify list)
- ✅ No console errors during build
- ✅ All dependencies resolved
- ✅ Tests pass or verification succeeds
- ✅ Output matches specification

### Overall Success Indicators

- ✅ All 8 phases completed
- ✅ Application runs without errors
- ✅ All features functional
- ✅ Documentation complete
- ✅ Can deploy to multiple options
- ✅ No hardcoded secrets
- ✅ Error handling present
- ✅ Performance acceptable

---

## 📚 Additional Resources

**In Project Repository:**
- `project_prompt.md` - Main specification
- `agent_implementation_guide.md` - Execution guide
- `prompts/` - All prompt files
- `README.md` - Project overview
- `CLI-USAGE.md` - CLI documentation

**External Resources:**
- React Docs: https://react.dev
- Express Docs: https://expressjs.com
- Zustand: https://github.com/pmndrs/zustand
- Vite Docs: https://vitejs.dev

---

## 🎯 Final Checklist Before Starting

Before using prompts with AI agent:

- [ ] Read this reference guide (you are here ✓)
- [ ] Scan project_prompt.md Part 1 (overview)
- [ ] Scan agent_implementation_guide.md Part 1 (phases)
- [ ] Understand chunked execution concept
- [ ] Have checkpoint template ready
- [ ] Know your AI agent's token limit
- [ ] Set up file/project directory
- [ ] Test AI agent with small prompt first

---

**Reference Version:** 1.0  
**Last Updated:** January 4, 2026  
**Ready to use:** ✅ YES

### 🚀 Ready to create the application?

1. Copy one of the prompts
2. Paste into your AI agent
3. Follow chunked execution
4. Save checkpoints
5. Verify each phase
6. Deploy with confidence!

---

**Happy building! 🎉**
