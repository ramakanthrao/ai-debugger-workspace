# Task 3: JIRA MCP Server Project

> **Objective**: Create a JIRA MCP server for bug ticket access and updates.
> **Dependencies**: Task 2 (mcp-base-server)
> **Project Folder**: `mcp-jira-server/`
> **Estimated Time**: 45 minutes

---

## 📋 PRE-TASK CHECKLIST

- [ ] Task 2 completed (mcp-base-server exists and installs)
- [ ] `mcp-jira-server/` folder exists
- [ ] JIRA credentials available (for testing)

---

## 🎯 TASK DESCRIPTION

Create a JIRA MCP server that:
1. Extends BaseMCPServer
2. Provides tools for JIRA issue CRUD operations
3. Supports searching and querying
4. Extracts steps-to-reproduce
5. Is fully configurable via environment variables

---

## 📁 PROJECT STRUCTURE

```
mcp-jira-server/
├── prompts/
│   └── task_3_mcp_jira_server.md
├── src/
│   ├── __init__.py
│   ├── server.py                # Main MCP server
│   ├── jira_client.py           # JIRA API client
│   └── parsers.py               # Bug report parsers
├── tests/
│   ├── __init__.py
│   └── test_jira_server.py
├── pyproject.toml
├── .env.example
└── README.md
```

---

## 🛠️ IMPLEMENTATION

### File 1: `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "mcp-jira-server"
version = "0.1.0"
description = "JIRA MCP server for AI Debugger"
requires-python = ">=3.11"
dependencies = [
    "mcp-base-server",
    "ai-debugger-shared-config",
    "aiohttp>=3.9.0",
    "jira>=3.5.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
    "aioresponses>=0.7.0",
]
```

### File 2: `src/__init__.py`

```python
"""JIRA MCP Server Package."""

from .server import JiraMCPServer
from .jira_client import JiraClient

__all__ = ["JiraMCPServer", "JiraClient"]
__version__ = "0.1.0"
```

### File 3: `src/jira_client.py`

```python
"""
JIRA API Client.

Async client for JIRA REST API operations.
All connection details from configuration - no hard-coded values.
"""

from typing import Any, Dict, List, Optional
import aiohttp
import base64
import structlog

logger = structlog.get_logger()


class JiraClient:
    """
    Async JIRA REST API client.
    
    Configurable via constructor - no hard-coded URLs or credentials.
    """
    
    def __init__(
        self,
        base_url: str,
        username: str,
        api_token: str,
        timeout: int = 30,
    ):
        """
        Initialize JIRA client.
        
        Args:
            base_url: JIRA instance URL (e.g., https://company.atlassian.net)
            username: JIRA username/email
            api_token: JIRA API token
            timeout: Request timeout in seconds
        """
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.api_token = api_token
        self.timeout = timeout
        
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self._session is None or self._session.closed:
            auth_str = f"{self.username}:{self.api_token}"
            auth_bytes = base64.b64encode(auth_str.encode()).decode()
            
            headers = {
                "Authorization": f"Basic {auth_bytes}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            }
            
            timeout = aiohttp.ClientTimeout(total=self.timeout)
            self._session = aiohttp.ClientSession(
                headers=headers,
                timeout=timeout,
            )
        
        return self._session
    
    async def close(self):
        """Close the session."""
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def get_issue(self, issue_key: str) -> Dict[str, Any]:
        """
        Get issue by key.
        
        Args:
            issue_key: Issue key (e.g., BUG-123)
        
        Returns:
            Issue data dict
        """
        session = await self._get_session()
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        
        async with session.get(url) as response:
            response.raise_for_status()
            data = await response.json()
        
        # Normalize response
        fields = data.get("fields", {})
        return {
            "key": data.get("key"),
            "id": data.get("id"),
            "summary": fields.get("summary", ""),
            "description": self._extract_text(fields.get("description")),
            "status": fields.get("status", {}).get("name", ""),
            "priority": fields.get("priority", {}).get("name", ""),
            "issue_type": fields.get("issuetype", {}).get("name", ""),
            "assignee": fields.get("assignee", {}).get("displayName", ""),
            "reporter": fields.get("reporter", {}).get("displayName", ""),
            "created": fields.get("created", ""),
            "updated": fields.get("updated", ""),
            "labels": fields.get("labels", []),
            "environment": fields.get("environment", ""),
            "attachments": [
                {"filename": a.get("filename"), "url": a.get("content")}
                for a in fields.get("attachment", [])
            ],
        }
    
    async def search_issues(
        self,
        jql: str,
        max_results: int = 50,
        fields: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search issues using JQL.
        
        Args:
            jql: JQL query string
            max_results: Maximum results to return
            fields: Fields to include
        
        Returns:
            List of issue dicts
        """
        session = await self._get_session()
        url = f"{self.base_url}/rest/api/3/search"
        
        payload = {
            "jql": jql,
            "maxResults": max_results,
            "fields": fields or ["summary", "status", "priority"],
        }
        
        async with session.post(url, json=payload) as response:
            response.raise_for_status()
            data = await response.json()
        
        return [
            {
                "key": issue.get("key"),
                "summary": issue.get("fields", {}).get("summary", ""),
                "status": issue.get("fields", {}).get("status", {}).get("name", ""),
            }
            for issue in data.get("issues", [])
        ]
    
    async def add_comment(self, issue_key: str, comment: str) -> Dict[str, Any]:
        """
        Add comment to issue.
        
        Args:
            issue_key: Issue key
            comment: Comment text
        
        Returns:
            Created comment data
        """
        session = await self._get_session()
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/comment"
        
        payload = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "paragraph",
                        "content": [{"type": "text", "text": comment}]
                    }
                ]
            }
        }
        
        async with session.post(url, json=payload) as response:
            response.raise_for_status()
            return await response.json()
    
    async def update_status(self, issue_key: str, transition_id: str) -> bool:
        """
        Transition issue to new status.
        
        Args:
            issue_key: Issue key
            transition_id: Target transition ID
        
        Returns:
            Success boolean
        """
        session = await self._get_session()
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        
        payload = {"transition": {"id": transition_id}}
        
        async with session.post(url, json=payload) as response:
            return response.status == 204
    
    async def get_transitions(self, issue_key: str) -> List[Dict[str, Any]]:
        """Get available transitions for issue."""
        session = await self._get_session()
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        
        async with session.get(url) as response:
            response.raise_for_status()
            data = await response.json()
        
        return [
            {"id": t.get("id"), "name": t.get("name")}
            for t in data.get("transitions", [])
        ]
    
    def _extract_text(self, content: Any) -> str:
        """Extract plain text from Atlassian Document Format."""
        if content is None:
            return ""
        if isinstance(content, str):
            return content
        
        # Handle ADF (Atlassian Document Format)
        text_parts = []
        
        def extract_recursive(node):
            if isinstance(node, dict):
                if node.get("type") == "text":
                    text_parts.append(node.get("text", ""))
                for child in node.get("content", []):
                    extract_recursive(child)
            elif isinstance(node, list):
                for item in node:
                    extract_recursive(item)
        
        extract_recursive(content)
        return "\n".join(text_parts)
```

### File 4: `src/parsers.py`

```python
"""
Bug Report Parsers.

Extracts structured data from JIRA bug descriptions.
"""

from typing import Dict, List, Optional
import re
import structlog

logger = structlog.get_logger()


class BugReportParser:
    """
    Parses bug report descriptions to extract structured data.
    """
    
    def extract_steps_to_reproduce(self, description: str) -> List[str]:
        """
        Extract steps to reproduce from description.
        
        Args:
            description: Bug description text
        
        Returns:
            List of step strings
        """
        if not description:
            return []
        
        steps = []
        
        # Look for "Steps to Reproduce" section
        patterns = [
            r"steps?\s*(?:to)?\s*reproduce[:\s]*\n?(.*?)(?=expected|actual|$)",
            r"reproduction\s*steps?[:\s]*\n?(.*?)(?=expected|actual|$)",
            r"how\s*to\s*reproduce[:\s]*\n?(.*?)(?=expected|actual|$)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.I | re.S)
            if match:
                steps_text = match.group(1)
                steps = self._parse_numbered_list(steps_text)
                if steps:
                    break
        
        return steps
    
    def extract_expected_result(self, description: str) -> str:
        """Extract expected result from description."""
        patterns = [
            r"expected\s*(?:result|behavior|outcome)?[:\s]*\n?(.*?)(?=actual|$)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.I | re.S)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def extract_actual_result(self, description: str) -> str:
        """Extract actual result from description."""
        patterns = [
            r"actual\s*(?:result|behavior|outcome)?[:\s]*\n?(.*?)$",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.I | re.S)
            if match:
                return match.group(1).strip()
        
        return ""
    
    def extract_credentials(self, description: str) -> Dict[str, str]:
        """Extract login credentials if mentioned."""
        creds = {}
        
        # Username patterns
        user_match = re.search(
            r"(?:user(?:name)?|login|email)[:\s]*([^\s\n]+)",
            description, re.I
        )
        if user_match:
            creds["username"] = user_match.group(1)
        
        # Password patterns
        pass_match = re.search(
            r"(?:pass(?:word)?|pwd)[:\s]*([^\s\n]+)",
            description, re.I
        )
        if pass_match:
            creds["password"] = pass_match.group(1)
        
        return creds
    
    def extract_url(self, description: str) -> Optional[str]:
        """Extract URL from description."""
        url_match = re.search(
            r"https?://[^\s<>\"]+",
            description
        )
        return url_match.group(0) if url_match else None
    
    def _parse_numbered_list(self, text: str) -> List[str]:
        """Parse numbered or bulleted list."""
        steps = []
        
        # Split by numbered items (1. 2. etc.) or bullets
        lines = re.split(r"\n\s*(?:\d+[.)]\s*|[-*•]\s*)", text)
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 3:  # Skip very short lines
                steps.append(line)
        
        return steps
    
    def parse_full_report(self, description: str) -> Dict[str, Any]:
        """
        Parse full bug report into structured data.
        
        Args:
            description: Full bug description
        
        Returns:
            Structured bug report dict
        """
        return {
            "steps_to_reproduce": self.extract_steps_to_reproduce(description),
            "expected_result": self.extract_expected_result(description),
            "actual_result": self.extract_actual_result(description),
            "url": self.extract_url(description),
            "credentials": self.extract_credentials(description),
        }
```

### File 5: `src/server.py`

```python
"""
JIRA MCP Server.

Extends BaseMCPServer with JIRA-specific tools.
"""

from typing import Any, Dict, Optional
import structlog

from mcp_base_server import BaseMCPServer
from shared_config import get_settings, JiraConfig

from .jira_client import JiraClient
from .parsers import BugReportParser

logger = structlog.get_logger()


class JiraMCPServer(BaseMCPServer):
    """
    MCP Server for JIRA integration.
    
    Provides tools for:
    - Fetching bug tickets
    - Searching issues
    - Adding comments
    - Updating status
    - Extracting steps to reproduce
    """
    
    def __init__(
        self,
        jira_client: Optional[JiraClient] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize JIRA MCP server.
        
        Args:
            jira_client: Optional pre-configured JiraClient
            config: Optional configuration dict
        """
        super().__init__(name="jira-mcp-server", version="1.0.0", config=config)
        
        # Use injected client or create from settings
        if jira_client:
            self._client = jira_client
        else:
            settings = get_settings()
            jira_config = JiraConfig.from_settings(settings)
            
            self._client = JiraClient(
                base_url=jira_config.url,
                username=jira_config.username,
                api_token=jira_config.api_token,
            )
        
        self._parser = BugReportParser()
    
    def _register_tools(self):
        """Register JIRA tools."""
        
        self.add_tool(
            name="jira_get_issue",
            description="Fetch a JIRA issue by key",
            input_schema={
                "type": "object",
                "properties": {
                    "issue_key": {
                        "type": "string",
                        "description": "JIRA issue key (e.g., BUG-123)"
                    }
                },
                "required": ["issue_key"]
            },
            handler=self._handle_get_issue,
        )
        
        self.add_tool(
            name="jira_search",
            description="Search JIRA issues using JQL",
            input_schema={
                "type": "object",
                "properties": {
                    "jql": {
                        "type": "string",
                        "description": "JQL query string"
                    },
                    "max_results": {
                        "type": "integer",
                        "description": "Maximum results (default: 50)"
                    }
                },
                "required": ["jql"]
            },
            handler=self._handle_search,
        )
        
        self.add_tool(
            name="jira_add_comment",
            description="Add a comment to a JIRA issue",
            input_schema={
                "type": "object",
                "properties": {
                    "issue_key": {"type": "string"},
                    "comment": {"type": "string"}
                },
                "required": ["issue_key", "comment"]
            },
            handler=self._handle_add_comment,
        )
        
        self.add_tool(
            name="jira_get_steps_to_reproduce",
            description="Extract steps to reproduce from a bug ticket",
            input_schema={
                "type": "object",
                "properties": {
                    "issue_key": {"type": "string"}
                },
                "required": ["issue_key"]
            },
            handler=self._handle_get_steps,
        )
        
        self.add_tool(
            name="jira_update_status",
            description="Transition issue to new status",
            input_schema={
                "type": "object",
                "properties": {
                    "issue_key": {"type": "string"},
                    "transition_id": {"type": "string"}
                },
                "required": ["issue_key", "transition_id"]
            },
            handler=self._handle_update_status,
        )
    
    async def _handle_get_issue(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle jira_get_issue tool."""
        issue_key = args["issue_key"]
        logger.info("Fetching issue", issue_key=issue_key)
        
        issue = await self._client.get_issue(issue_key)
        return issue
    
    async def _handle_search(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle jira_search tool."""
        jql = args["jql"]
        max_results = args.get("max_results", 50)
        
        logger.info("Searching issues", jql=jql)
        
        issues = await self._client.search_issues(jql, max_results)
        return {"issues": issues, "total": len(issues)}
    
    async def _handle_add_comment(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle jira_add_comment tool."""
        issue_key = args["issue_key"]
        comment = args["comment"]
        
        logger.info("Adding comment", issue_key=issue_key)
        
        result = await self._client.add_comment(issue_key, comment)
        return {"success": True, "comment_id": result.get("id")}
    
    async def _handle_get_steps(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle jira_get_steps_to_reproduce tool."""
        issue_key = args["issue_key"]
        
        logger.info("Extracting steps", issue_key=issue_key)
        
        issue = await self._client.get_issue(issue_key)
        description = issue.get("description", "")
        
        parsed = self._parser.parse_full_report(description)
        
        return {
            "issue_key": issue_key,
            "summary": issue.get("summary"),
            **parsed,
        }
    
    async def _handle_update_status(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle jira_update_status tool."""
        issue_key = args["issue_key"]
        transition_id = args["transition_id"]
        
        logger.info("Updating status", issue_key=issue_key)
        
        success = await self._client.update_status(issue_key, transition_id)
        return {"success": success}
    
    async def stop(self):
        """Stop server and cleanup."""
        await super().stop()
        await self._client.close()
```

### File 6: `.env.example`

```bash
# JIRA Configuration
JIRA_URL=https://your-company.atlassian.net
JIRA_USERNAME=your-email@example.com
JIRA_API_TOKEN=your-api-token
JIRA_PROJECT_KEY=BUG
```

### File 7: `README.md`

```markdown
# JIRA MCP Server

MCP server for JIRA integration in AI Debugger.

## Tools

| Tool | Description |
|------|-------------|
| `jira_get_issue` | Fetch issue by key |
| `jira_search` | Search with JQL |
| `jira_add_comment` | Add comment to issue |
| `jira_get_steps_to_reproduce` | Extract reproduction steps |
| `jira_update_status` | Transition issue status |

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
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `src/__init__.py` created
- [ ] `src/jira_client.py` created
- [ ] `src/parsers.py` created
- [ ] `src/server.py` created
- [ ] `.env.example` created
- [ ] `README.md` created
- [ ] Tests created and passing
- [ ] Can fetch JIRA issues

---

## 🔍 VERIFICATION STEPS

```bash
cd mcp-jira-server
pip install -e .
pytest tests/ -v

# Test with real JIRA (requires credentials)
python -c "
from mcp_jira_server import JiraMCPServer
import asyncio

async def test():
    server = JiraMCPServer()
    await server.start()
    print('Tools:', server.get_tool_names())

asyncio.run(test())
"
```

---

**Next Task**: `task_4_mcp_git_server.md`
