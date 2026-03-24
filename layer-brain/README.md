# Layer Brain

Brain layer for LLM reasoning and analysis.

## Task Reference
- **Task File**: `prompts/task_10_brain_layer.md`
- **Task Number**: 10

## Purpose

Analyzes failures and generates fixes:
- Failure analyzer
- Root cause detector
- Fix generator

## Dependencies

- Task 7: MCP LLM Server
- Task 8: MCP Knowledge Server

## Installation

```bash
pip install -e ".[dev]"
```

## Testing

```bash
pytest
```
