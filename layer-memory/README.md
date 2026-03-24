# Layer Memory

Memory layer for persistence and learning.

## Task Reference
- **Task File**: `prompts/task_17_memory_layer.md`
- **Task Number**: 17

## Purpose

Provides persistent storage:
- Fix storage (FixRecord, SelectorMapping)
- suggest_fix/record_fix methods
- JSON persistence with backup
- Import/export

## Dependencies

- Task 1: Shared Config

## Installation

```bash
pip install -e ".[dev]"
```

## Testing

```bash
pytest
```
