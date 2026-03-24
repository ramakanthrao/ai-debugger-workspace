# MCP Git Server

Git MCP server for AI Debugger - provides Git repository operations through the Model Context Protocol.

## Features

- **Clone repositories** - Clone any git repo with optional branch selection
- **Read files** - Read file contents from cloned repos
- **List files** - Browse repository structure with glob patterns
- **Get diffs** - View changes in working directory
- **Blame** - See commit history per line
- **Create branches** - Create and checkout new branches
- **Commit** - Stage and commit changes

## Task Reference

- **Task File**: `prompts/task_4_mcp_git_server.md`
- **Task Number**: 4

## Dependencies

- Task 2: MCP Base Server
- Task 1: Shared Config

## Installation

```bash
pip install -e ".[dev]"
```

## Usage

```python
from src import GitMCPServer, GitClient

# Create client and server
client = GitClient(workspace_dir="/tmp/repos")
server = GitMCPServer(git_client=client)

# Start server
await server.start()
```

## Available Tools

| Tool                | Description                |
| ------------------- | -------------------------- |
| `git_clone`         | Clone a git repository     |
| `git_read_file`     | Read file from cloned repo |
| `git_list_files`    | List files in repository   |
| `git_diff`          | Get diff for file or repo  |
| `git_blame`         | Get blame information      |
| `git_create_branch` | Create new branch          |
| `git_commit`        | Commit changes             |

## Testing

```bash
pytest tests/ -v
```
