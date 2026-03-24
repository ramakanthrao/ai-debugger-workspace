# Script Generator

JIRA to Playwright script generator.

## Task Reference
- **Task File**: `prompts/task_13_script_generator.md`
- **Task Number**: 13

## Purpose

Generates Playwright scripts from bug tickets:
- JIRA to steps parser
- LLM step analyzer
- Playwright code generator
- Script validation

## Dependencies

- Task 3: MCP JIRA Server
- Task 7: MCP LLM Server

## Installation

```bash
pip install -e ".[dev]"
```

## Testing

```bash
pytest
```
