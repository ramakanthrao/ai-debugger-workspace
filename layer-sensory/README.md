# Layer Sensory

Sensory layer for CDP event collection.

## Task Reference
- **Task File**: `prompts/task_9_sensory_layer.md`
- **Task Number**: 9

## Purpose

Collects sensory data from various sources:
- CDP sensor for browser events
- JIRA sensor for bug tickets
- Sensory aggregator

## Dependencies

- Task 5: MCP Browser Server

## Installation

```bash
pip install -e ".[dev]"
```

## Testing

```bash
pytest
```
