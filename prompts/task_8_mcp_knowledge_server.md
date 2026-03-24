# Task 8: Knowledge Base MCP Server Project

> **Objective**: Create a Knowledge Base MCP server for storing/retrieving learned fixes.
> **Dependencies**: Task 2 (mcp-base-server)
> **Project Folder**: `mcp-knowledge-server/`
> **Estimated Time**: 40 minutes

---

## 🎯 TASK DESCRIPTION

Create a Knowledge Base MCP server that:
1. Stores learned fixes with metadata
2. Retrieves fixes by error signature/selector
3. Tracks success rates
4. Provides similarity-based search
5. Persists data to JSON (upgradable to SQLite)

---

## 📁 PROJECT STRUCTURE

```
mcp-knowledge-server/
├── src/
│   ├── __init__.py
│   ├── server.py
│   ├── knowledge_store.py
│   └── similarity.py
├── data/
│   └── fixes.json
├── tests/
├── config/
│   └── knowledge.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/knowledge.yaml`

```yaml
knowledge:
  storage:
    type: "json"  # json or sqlite
    path: "${KNOWLEDGE_DATA_PATH:-./data/fixes.json}"
  
  similarity:
    threshold: 0.7
    algorithm: "fuzzy"  # fuzzy or embedding
  
  success_tracking:
    decay_rate: 0.1
    min_attempts_for_confidence: 3
```

### `src/knowledge_store.py`

```python
"""
Knowledge Store.

Persistent storage for learned fixes with success tracking.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Any, Dict, List, Optional
import json
from pathlib import Path
import structlog

logger = structlog.get_logger()


@dataclass
class Fix:
    """A stored fix."""
    id: str
    error_signature: str
    original_selector: Optional[str]
    fixed_selector: Optional[str]
    fix_type: str  # "selector", "code_patch", "config"
    fix_content: Dict[str, Any]
    context: Dict[str, Any] = field(default_factory=dict)
    
    # Success tracking
    attempts: int = 0
    successes: int = 0
    last_used: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate."""
        if self.attempts == 0:
            return 0.0
        return self.successes / self.attempts
    
    @property
    def confidence(self) -> float:
        """
        Calculate confidence score.
        
        Higher with more attempts and higher success rate.
        """
        if self.attempts < 3:
            return self.success_rate * 0.5  # Low confidence with few attempts
        return self.success_rate


@dataclass
class KnowledgeQuery:
    """Query for finding fixes."""
    error_signature: Optional[str] = None
    selector: Optional[str] = None
    fix_type: Optional[str] = None
    min_success_rate: float = 0.0
    limit: int = 10


class KnowledgeStore:
    """
    Persistent knowledge store for fixes.
    
    Supports:
    - Adding new fixes
    - Finding similar fixes
    - Updating success/failure
    - Persistence to JSON
    """
    
    def __init__(self, storage_path: str = "./data/fixes.json"):
        self._storage_path = Path(storage_path)
        self._fixes: Dict[str, Fix] = {}
        self._load()
    
    def _load(self):
        """Load fixes from storage."""
        if self._storage_path.exists():
            try:
                data = json.loads(self._storage_path.read_text())
                for fix_data in data.get("fixes", []):
                    fix = Fix(**fix_data)
                    self._fixes[fix.id] = fix
                logger.info(f"Loaded {len(self._fixes)} fixes from storage")
            except Exception as e:
                logger.error(f"Failed to load fixes: {e}")
    
    def _save(self):
        """Save fixes to storage."""
        self._storage_path.parent.mkdir(parents=True, exist_ok=True)
        data = {"fixes": [asdict(f) for f in self._fixes.values()]}
        self._storage_path.write_text(json.dumps(data, indent=2))
    
    def add_fix(self, fix: Fix) -> str:
        """Add a new fix."""
        self._fixes[fix.id] = fix
        self._save()
        logger.info(f"Added fix: {fix.id}")
        return fix.id
    
    def get_fix(self, fix_id: str) -> Optional[Fix]:
        """Get a fix by ID."""
        return self._fixes.get(fix_id)
    
    def find_fixes(self, query: KnowledgeQuery) -> List[Fix]:
        """Find fixes matching query."""
        results = []
        
        for fix in self._fixes.values():
            # Filter by fix type
            if query.fix_type and fix.fix_type != query.fix_type:
                continue
            
            # Filter by success rate
            if fix.success_rate < query.min_success_rate:
                continue
            
            # Match by error signature
            if query.error_signature:
                if self._matches(fix.error_signature, query.error_signature):
                    results.append(fix)
                    continue
            
            # Match by selector
            if query.selector:
                if self._matches(fix.original_selector, query.selector):
                    results.append(fix)
                    continue
        
        # Sort by confidence and recency
        results.sort(key=lambda f: (f.confidence, f.last_used or ""), reverse=True)
        
        return results[:query.limit]
    
    def _matches(self, stored: Optional[str], query: str) -> bool:
        """Check if stored value matches query (fuzzy)."""
        if not stored:
            return False
        
        # Exact match
        if stored == query:
            return True
        
        # Contains match
        if query in stored or stored in query:
            return True
        
        # Simple fuzzy match (for selectors)
        from .similarity import fuzzy_match
        return fuzzy_match(stored, query) > 0.7
    
    def record_success(self, fix_id: str):
        """Record a successful fix application."""
        if fix_id in self._fixes:
            fix = self._fixes[fix_id]
            fix.attempts += 1
            fix.successes += 1
            fix.last_used = datetime.utcnow().isoformat()
            self._save()
            logger.info(f"Recorded success for fix {fix_id}: {fix.success_rate:.2%}")
    
    def record_failure(self, fix_id: str):
        """Record a failed fix application."""
        if fix_id in self._fixes:
            fix = self._fixes[fix_id]
            fix.attempts += 1
            fix.last_used = datetime.utcnow().isoformat()
            self._save()
            logger.info(f"Recorded failure for fix {fix_id}: {fix.success_rate:.2%}")
    
    def get_best_fix(
        self,
        error_signature: Optional[str] = None,
        selector: Optional[str] = None,
    ) -> Optional[Fix]:
        """Get the best fix for given error/selector."""
        query = KnowledgeQuery(
            error_signature=error_signature,
            selector=selector,
            min_success_rate=0.5,
            limit=1,
        )
        fixes = self.find_fixes(query)
        return fixes[0] if fixes else None
    
    def get_all_fixes(self) -> List[Fix]:
        """Get all stored fixes."""
        return list(self._fixes.values())
    
    def delete_fix(self, fix_id: str) -> bool:
        """Delete a fix."""
        if fix_id in self._fixes:
            del self._fixes[fix_id]
            self._save()
            return True
        return False
```

### `src/similarity.py`

```python
"""
Similarity matching utilities.
"""

from difflib import SequenceMatcher
from typing import List, Tuple


def fuzzy_match(s1: str, s2: str) -> float:
    """
    Calculate fuzzy match ratio between two strings.
    
    Returns: 0.0 to 1.0
    """
    if not s1 or not s2:
        return 0.0
    return SequenceMatcher(None, s1.lower(), s2.lower()).ratio()


def extract_selector_parts(selector: str) -> List[str]:
    """Extract parts from a CSS selector."""
    import re
    parts = []
    
    # Extract tag
    tag_match = re.match(r'^(\w+)', selector)
    if tag_match:
        parts.append(f"tag:{tag_match.group(1)}")
    
    # Extract classes
    for cls in re.findall(r'\.([\w-]+)', selector):
        parts.append(f"class:{cls}")
    
    # Extract ID
    id_match = re.search(r'#([\w-]+)', selector)
    if id_match:
        parts.append(f"id:{id_match.group(1)}")
    
    # Extract attributes
    for attr in re.findall(r'\[([^\]]+)\]', selector):
        parts.append(f"attr:{attr}")
    
    return parts


def selector_similarity(sel1: str, sel2: str) -> float:
    """
    Calculate similarity between two CSS selectors.
    
    Considers structural similarity, not just string matching.
    """
    parts1 = set(extract_selector_parts(sel1))
    parts2 = set(extract_selector_parts(sel2))
    
    if not parts1 or not parts2:
        return fuzzy_match(sel1, sel2)
    
    intersection = parts1 & parts2
    union = parts1 | parts2
    
    # Jaccard similarity
    return len(intersection) / len(union)


def error_signature_match(sig1: str, sig2: str) -> float:
    """
    Match error signatures.
    
    Handles dynamic parts like line numbers, file paths.
    """
    import re
    
    # Normalize dynamic parts
    def normalize(s: str) -> str:
        # Remove line numbers
        s = re.sub(r':\d+:\d+', ':X:X', s)
        # Remove file paths
        s = re.sub(r'/[\w/.-]+\.js', '/FILE.js', s)
        # Remove memory addresses
        s = re.sub(r'0x[0-9a-f]+', '0xADDR', s)
        return s
    
    return fuzzy_match(normalize(sig1), normalize(sig2))
```

### `src/server.py`

```python
"""
Knowledge Base MCP Server.
"""

from typing import Any, Dict, Optional
import uuid
import structlog

from mcp_base_server import BaseMCPServer
from .knowledge_store import KnowledgeStore, Fix, KnowledgeQuery

logger = structlog.get_logger()


class KnowledgeMCPServer(BaseMCPServer):
    """
    MCP Server for knowledge base operations.
    
    Tools: kb_suggest_fix, kb_record_fix, kb_update_result, kb_search, kb_get_stats
    """
    
    def __init__(
        self,
        storage_path: str = "./data/fixes.json",
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(name="knowledge-mcp-server", version="1.0.0", config=config)
        self._store = KnowledgeStore(storage_path=storage_path)
    
    def _register_tools(self):
        self.add_tool(
            name="kb_suggest_fix",
            description="Get suggested fix for error/selector",
            input_schema={
                "type": "object",
                "properties": {
                    "error_signature": {"type": "string"},
                    "selector": {"type": "string"},
                    "min_success_rate": {"type": "number", "default": 0.5}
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
                    "error_signature": {"type": "string"},
                    "original_selector": {"type": "string"},
                    "fixed_selector": {"type": "string"},
                    "fix_type": {"type": "string", "enum": ["selector", "code_patch", "config"]},
                    "fix_content": {"type": "object"},
                    "context": {"type": "object"}
                },
                "required": ["fix_type", "fix_content"]
            },
            handler=self._handle_record_fix,
        )
        
        self.add_tool(
            name="kb_update_result",
            description="Update fix success/failure",
            input_schema={
                "type": "object",
                "properties": {
                    "fix_id": {"type": "string"},
                    "success": {"type": "boolean"}
                },
                "required": ["fix_id", "success"]
            },
            handler=self._handle_update_result,
        )
        
        self.add_tool(
            name="kb_search",
            description="Search for fixes",
            input_schema={
                "type": "object",
                "properties": {
                    "error_signature": {"type": "string"},
                    "selector": {"type": "string"},
                    "fix_type": {"type": "string"},
                    "min_success_rate": {"type": "number"},
                    "limit": {"type": "integer", "default": 10}
                }
            },
            handler=self._handle_search,
        )
        
        self.add_tool(
            name="kb_get_stats",
            description="Get knowledge base statistics",
            input_schema={"type": "object", "properties": {}},
            handler=self._handle_get_stats,
        )
    
    async def _handle_suggest_fix(self, args: Dict[str, Any]) -> Dict[str, Any]:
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
                    "success_rate": f.success_rate,
                    "confidence": f.confidence,
                    "fix_content": f.fix_content,
                }
                for f in fixes
            ],
        }
    
    async def _handle_get_stats(self, args: Dict[str, Any]) -> Dict[str, Any]:
        fixes = self._store.get_all_fixes()
        
        if not fixes:
            return {"total_fixes": 0}
        
        return {
            "total_fixes": len(fixes),
            "by_type": {
                fix_type: len([f for f in fixes if f.fix_type == fix_type])
                for fix_type in set(f.fix_type for f in fixes)
            },
            "avg_success_rate": sum(f.success_rate for f in fixes) / len(fixes),
            "high_confidence_fixes": len([f for f in fixes if f.confidence > 0.8]),
        }
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` with dependencies
- [ ] `config/knowledge.yaml` created
- [ ] `src/knowledge_store.py` with Fix dataclass and persistence
- [ ] `src/similarity.py` with fuzzy matching
- [ ] `src/server.py` with all tools
- [ ] `data/fixes.json` initialized with empty structure
- [ ] Tests passing
- [ ] Can record and retrieve fixes

---

## 🔍 VERIFICATION

```bash
cd mcp-knowledge-server
pip install -e .
pytest tests/ -v
python -c "from mcp_knowledge_server import KnowledgeMCPServer; print('OK')"
```

---

**Next Task**: `task_9_sensory_layer.md`
