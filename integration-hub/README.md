# Integration Hub

Final integration of all AI Debugger components.

## Task Reference
- **Task File**: `prompts/task_21_integration_hub.md`
- **Task Number**: 21

## Purpose

Wires all components together:
- MCP Hub (connect all MCP servers)
- Layer Stack (wire all layers)
- CLI entry point
- Health monitoring

## Dependencies

- ALL previous tasks

## Installation

```bash
pip install -e ".[dev]"
```

## Usage

```bash
ai-debugger --help
```

## Testing

```bash
pytest
```
