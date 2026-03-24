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
