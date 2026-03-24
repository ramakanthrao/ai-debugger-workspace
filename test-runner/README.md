# Test Runner

Test runner with CDP hooks.

## Task Reference
- **Task File**: `prompts/task_12_test_runner.md`
- **Task Number**: 12

## Purpose

Runs tests with debugging capabilities:
- Runner with CDP hooks
- Pause-on-failure
- WebSocket reporting
- Failure context capture

## Dependencies

- Task 5: MCP Browser Server
- Task 9: Layer Sensory
- Task 11: Layer Action

## Installation

```bash
pip install -e ".[dev]"
```

## Testing

```bash
pytest
```
