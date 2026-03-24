# MCP Browser Server

Browser CDP (Chrome DevTools Protocol) MCP server for the AI Debugger.

## Task Reference
- **Task File**: `prompts/task_5_mcp_browser_server.md`
- **Task Number**: 5

## Purpose

Provides browser automation and debugging:
- CDP client connection
- DOM inspection
- Console/network monitoring
- Screenshot capture
- Debugger integration

## Dependencies

- Task 2: MCP Base Server

## Installation

```bash
pip install -e ".[dev]"
playwright install chromium
```

## Testing

```bash
pytest
```
