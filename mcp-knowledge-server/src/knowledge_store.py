"""
Knowledge Store.

Persistent storage for learned fixes with success tracking.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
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
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    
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
            
            # If no specific query criteria, include all that pass filters
            if not query.error_signature and not query.selector:
                results.append(fix)
        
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
            fix.last_used = datetime.now(timezone.utc).isoformat()
            self._save()
            logger.info(f"Recorded success for fix {fix_id}: {fix.success_rate:.2%}")
    
    def record_failure(self, fix_id: str):
        """Record a failed fix application."""
        if fix_id in self._fixes:
            fix = self._fixes[fix_id]
            fix.attempts += 1
            fix.last_used = datetime.now(timezone.utc).isoformat()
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
    
    def clear(self):
        """Clear all fixes (useful for testing)."""
        self._fixes.clear()
        self._save()
