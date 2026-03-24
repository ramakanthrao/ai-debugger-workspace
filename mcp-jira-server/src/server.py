"""
JIRA MCP Server.

Extends BaseMCPServer with JIRA-specific tools.
"""

from typing import Any, Dict, Optional
import structlog

# Import from local src modules for mcp-base-server
import sys
from pathlib import Path

# Add parent paths to support cross-project imports during development
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
if base_server_path.exists():
    sys.path.insert(0, str(base_server_path))
if shared_config_path.exists():
    sys.path.insert(0, str(shared_config_path))

from src.base_server import BaseMCPServer
from src.settings import get_settings
from src.providers import JiraConfig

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
