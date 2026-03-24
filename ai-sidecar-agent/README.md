# AI Sidecar Agent

Main cognitive agent for AI debugging.

## Task Reference
- **Task File**: `prompts/task_15_ai_sidecar_agent.md`
- **Task Number**: 15

## Purpose

Core AI agent with cognitive loop:
- WebSocket server
- Cognitive loop (Sense → Think → Act → Reflect)
- Tool definitions for LLM
- LLM integration
- Fix application
- MCP coordinator

## Dependencies

- Tasks 9-14 (all previous components)

## Installation

```bash
pip install -e ".[dev]"
```

## Configuration

Set environment variables:
```
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key
```

## Testing

```bash
pytest
```
