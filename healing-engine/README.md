# Healing Engine

Selector healing and patch generation engine.

## Task Reference
- **Task File**: `prompts/task_18_healing_engine.md`
- **Task Number**: 18

## Purpose

Heals broken selectors and generates patches:
- Selector healing (priority: data-testid > aria > id > placeholder > name > class)
- Wait strategies
- Patch generator

## Dependencies

- Task 1: Shared Config
- Task 5: MCP Browser Server
- Task 17: Layer Memory

## Installation

```bash
pip install -e ".[dev]"
```

## Testing

```bash
pytest
```
