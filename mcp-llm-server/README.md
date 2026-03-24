# MCP LLM Server

LLM provider abstraction MCP server for the AI Debugger.

## Task Reference
- **Task File**: `prompts/task_7_mcp_llm_server.md`
- **Task Number**: 7

## Purpose

Provides unified LLM access:
- Provider abstraction (OpenAI, Anthropic, LM Studio)
- Streaming support
- Tool calling

## Dependencies

- Task 2: MCP Base Server

## Installation

```bash
pip install -e ".[dev]"
```

## Configuration

Set environment variables:
```
LLM_PROVIDER=openai
OPENAI_API_KEY=your-key
# or
LLM_PROVIDER=anthropic
ANTHROPIC_API_KEY=your-key
```

## Testing

```bash
pytest
```
