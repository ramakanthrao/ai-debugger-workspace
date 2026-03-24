# AI Debugger Workspace

Multi-project workspace for an AI debugging agent system. This system automates the debugging process by combining CDP browser events, LLM reasoning, and intelligent healing strategies.

## 🏗️ Architecture

The workspace is organized as independent projects that can be developed and tested separately:

### MCP Servers (Model Context Protocol)
| Project | Description | Status |
|---------|-------------|--------|
| `shared-config` | Shared configuration and settings | ⬜ |
| `mcp-base-server` | Base MCP server implementation | ⬜ |
| `mcp-jira-server` | JIRA integration | ⬜ |
| `mcp-git-server` | Git operations | ⬜ |
| `mcp-browser-server` | Browser/CDP integration | ⬜ |
| `mcp-filesystem-server` | File system operations | ⬜ |
| `mcp-llm-server` | LLM provider abstraction | ⬜ |
| `mcp-knowledge-server` | Knowledge base and fixes | ⬜ |
| `mcp-cicd-server` | CI/CD integration (Jenkins, GitHub Actions) | ⬜ |

### Cognitive Layers
| Project | Description | Status |
|---------|-------------|--------|
| `layer-sensory` | CDP event collection | ⬜ |
| `layer-brain` | LLM reasoning and analysis | ⬜ |
| `layer-action` | Execution and patching | ⬜ |
| `layer-reflex` | Fast pattern responses | ⬜ |
| `layer-memory` | Persistence and learning | ⬜ |

### Engines
| Project | Description | Status |
|---------|-------------|--------|
| `healing-engine` | Selector healing and patches | ⬜ |
| `debugging-engine` | CDP breakpoints and stack analysis | ⬜ |
| `script-generator` | JIRA to Playwright conversion | ⬜ |
| `test-runner` | Test execution with CDP hooks | ⬜ |

### Orchestration
| Project | Description | Status |
|---------|-------------|--------|
| `workflow-orchestrator` | 9-phase debugging pipeline | ⬜ |
| `ai-sidecar-agent` | Main cognitive agent | ⬜ |
| `debug-aware-agent` | Enhanced agent with breakpoints | ⬜ |
| `integration-hub` | Final system integration | ⬜ |

## 🚀 Getting Started

1. **Open the workspace** in VS Code:
   ```bash
   code ai-debugger.code-workspace
   ```

2. **Read the master index**: `prompts/index.md`

3. **Start implementing**: Follow the task order in the index

## 📋 Task Execution

Each task has a corresponding prompt file in `prompts/`:
- Task 0: Workspace setup (this is complete!)
- Task 1-8: MCP Servers
- Task 9-17: Cognitive Layers
- Task 18-19: Engines
- Task 12-14: Execution components
- Task 15, 20: AI Agents
- Task 21-22: Integration and Testing
- Task 23: CI/CD Integration

## 🔧 Configuration

All projects use:
- **Python 3.11+** with type hints
- **Pydantic** for settings and validation
- **Structlog** for structured logging
- **pytest** for testing

## 📁 Project Structure

Each project follows this structure:
```
project-name/
├── prompts/           # Task prompts for this project
├── src/               # Source code
│   └── __init__.py
├── tests/             # Test files
│   └── __init__.py
├── pyproject.toml     # Project configuration
└── README.md          # Project documentation
```

## 🔗 Dependencies

See `prompts/index.md` for the complete dependency graph.

## 📚 Documentation

- Master task index: `prompts/index.md`
- Architecture: See individual task prompts
- API documentation: Generated after implementation

## License

MIT License
