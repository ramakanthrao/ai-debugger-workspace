# MCP CI/CD Server

CI/CD integration MCP server for the AI Debugger.

## Task Reference
- **Task File**: `prompts/task_23_mcp_cicd_server.md`
- **Task Number**: 23

## Purpose

Provides CI/CD integration:
- Jenkins, GitHub Actions, GitLab CI support
- Build trigger and status
- Pub-Sub messaging (Redis)
- JIRA evidence upload
- Bug intelligence engine

## Dependencies

- Task 2: MCP Base Server
- Task 3: MCP JIRA Server
- Task 4: MCP Git Server

## Installation

```bash
pip install -e ".[dev]"
```

## Testing

```bash
pytest
```
