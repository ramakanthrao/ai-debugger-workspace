# JIRA MCP Server

MCP server for JIRA integration in AI Debugger.

## Tools

| Tool                          | Description                |
| ----------------------------- | -------------------------- |
| `jira_get_issue`              | Fetch issue by key         |
| `jira_search`                 | Search with JQL            |
| `jira_add_comment`            | Add comment to issue       |
| `jira_get_steps_to_reproduce` | Extract reproduction steps |
| `jira_update_status`          | Transition issue status    |

## Installation

```bash
pip install -e .
```

## Configuration

Set environment variables:

```bash
export JIRA_URL=https://company.atlassian.net
export JIRA_USERNAME=user@example.com
export JIRA_API_TOKEN=your-token
```

## Usage

```python
from mcp_jira_server import JiraMCPServer

server = JiraMCPServer()
await server.start()
```

## Testing

```bash
pytest tests/ -v
```
