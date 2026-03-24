"""
Knowledge Base MCP Server.

Provides tools for storing, retrieving, and managing learned fixes
with success tracking and similarity-based search.
"""

from typing import Any, Dict, Optional
import uuid
import sys
from pathlib import Path
import structlog

# Add mcp-base-server to path for imports
_base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
if str(_base_server_path) not in sys.path:
    sys.path.insert(0, str(_base_server_path))

from src.base_server import BaseMCPServer

from .knowledge_store import KnowledgeStore, Fix, KnowledgeQuery

logger = structlog.get_logger()


class KnowledgeMCPServer(BaseMCPServer):
    """
    MCP Server for knowledge base operations.
    
    Tools:
        kb_suggest_fix: Get suggested fix for error/selector
        kb_record_fix: Record a new learned fix
        kb_update_result: Update fix success/failure
        kb_search: Search for fixes
        kb_get_stats: Get knowledge base statistics
    """
    
    def __init__(
        self,
        storage_path: str = "./data/fixes.json",
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(name="knowledge-mcp-server", version="1.0.0", config=config)
        self._store = KnowledgeStore(storage_path=storage_path)
    
    @property
    def store(self) -> KnowledgeStore:
        """Access the underlying knowledge store."""
        return self._store
    
    def _register_tools(self):
        """Register all knowledge base tools."""
        self.add_tool(
            name="kb_suggest_fix",
            description="Get suggested fix for error/selector",
            input_schema={
                "type": "object",
                "properties": {
                    "error_signature": {
                        "type": "string",
                        "description": "Error signature to match"
                    },
                    "selector": {
                        "type": "string",
                        "description": "CSS selector to match"
                    },
                    "min_success_rate": {
                        "type": "number",
                        "default": 0.5,
                        "description": "Minimum success rate filter"
                    }
                }
            },
            handler=self._handle_suggest_fix,
        )
        
        self.add_tool(
            name="kb_record_fix",
            description="Record a new learned fix",
            input_schema={
                "type": "object",
                "properties": {
                    "error_signature": {
                        "type": "string",
                        "description": "Error signature this fix addresses"
                    },
                    "original_selector": {
                        "type": "string",
                        "description": "Original broken selector"
                    },
                    "fixed_selector": {
                        "type": "string",
                        "description": "Fixed/corrected selector"
                    },
                    "fix_type": {
                        "type": "string",
                        "enum": ["selector", "code_patch", "config"],
                        "description": "Type of fix"
                    },
                    "fix_content": {
                        "type": "object",
                        "description": "Fix details/content"
                    },
                    "context": {
                        "type": "object",
                        "description": "Additional context about the fix"
                    }
                },
                "required": ["fix_type", "fix_content"]
            },
            handler=self._handle_record_fix,
        )
        
        self.add_tool(
            name="kb_update_result",
            description="Update fix success/failure result",
            input_schema={
                "type": "object",
                "properties": {
                    "fix_id": {
                        "type": "string",
                        "description": "ID of the fix to update"
                    },
                    "success": {
                        "type": "boolean",
                        "description": "Whether the fix was successful"
                    }
                },
                "required": ["fix_id", "success"]
            },
            handler=self._handle_update_result,
        )
        
        self.add_tool(
            name="kb_search",
            description="Search for fixes in the knowledge base",
            input_schema={
                "type": "object",
                "properties": {
                    "error_signature": {
                        "type": "string",
                        "description": "Error signature to search for"
                    },
                    "selector": {
                        "type": "string",
                        "description": "Selector to search for"
                    },
                    "fix_type": {
                        "type": "string",
                        "description": "Filter by fix type"
                    },
                    "min_success_rate": {
                        "type": "number",
                        "description": "Minimum success rate filter"
                    },
                    "limit": {
                        "type": "integer",
                        "default": 10,
                        "description": "Maximum results to return"
                    }
                }
            },
            handler=self._handle_search,
        )
        
        self.add_tool(
            name="kb_get_stats",
            description="Get knowledge base statistics",
            input_schema={
                "type": "object",
                "properties": {}
            },
            handler=self._handle_get_stats,
        )
    
    async def _handle_suggest_fix(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle kb_suggest_fix tool call."""
        fix = self._store.get_best_fix(
            error_signature=args.get("error_signature"),
            selector=args.get("selector"),
        )
        
        if fix:
            return {
                "found": True,
                "fix_id": fix.id,
                "fix_type": fix.fix_type,
                "fix_content": fix.fix_content,
                "confidence": fix.confidence,
                "success_rate": fix.success_rate,
            }
        return {"found": False}
    
    async def _handle_record_fix(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle kb_record_fix tool call."""
        fix = Fix(
            id=str(uuid.uuid4()),
            error_signature=args.get("error_signature", ""),
            original_selector=args.get("original_selector"),
            fixed_selector=args.get("fixed_selector"),
            fix_type=args["fix_type"],
            fix_content=args["fix_content"],
            context=args.get("context", {}),
        )
        
        fix_id = self._store.add_fix(fix)
        return {"fix_id": fix_id, "success": True}
    
    async def _handle_update_result(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle kb_update_result tool call."""
        fix_id = args["fix_id"]
        success = args["success"]
        
        if success:
            self._store.record_success(fix_id)
        else:
            self._store.record_failure(fix_id)
        
        fix = self._store.get_fix(fix_id)
        return {
            "updated": True,
            "new_success_rate": fix.success_rate if fix else 0,
        }
    
    async def _handle_search(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle kb_search tool call."""
        query = KnowledgeQuery(
            error_signature=args.get("error_signature"),
            selector=args.get("selector"),
            fix_type=args.get("fix_type"),
            min_success_rate=args.get("min_success_rate", 0.0),
            limit=args.get("limit", 10),
        )
        
        fixes = self._store.find_fixes(query)
        
        return {
            "count": len(fixes),
            "fixes": [
                {
                    "id": f.id,
                    "fix_type": f.fix_type,
                    "error_signature": f.error_signature,
                    "original_selector": f.original_selector,
                    "fixed_selector": f.fixed_selector,
                    "success_rate": f.success_rate,
                    "confidence": f.confidence,
                    "fix_content": f.fix_content,
                }
                for f in fixes
            ],
        }
    
    async def _handle_get_stats(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle kb_get_stats tool call."""
        fixes = self._store.get_all_fixes()
        
        if not fixes:
            return {"total_fixes": 0}
        
        fix_types = set(f.fix_type for f in fixes)
        
        return {
            "total_fixes": len(fixes),
            "by_type": {
                fix_type: len([f for f in fixes if f.fix_type == fix_type])
                for fix_type in fix_types
            },
            "avg_success_rate": sum(f.success_rate for f in fixes) / len(fixes),
            "high_confidence_fixes": len([f for f in fixes if f.confidence > 0.8]),
        }
