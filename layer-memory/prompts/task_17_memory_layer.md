# Task 17: Memory Layer Implementation

> **Project**: `layer-memory/`
> **Purpose**: Persistent storage and learning from past fixes
> **Dependencies**: Task 1 (Config)
> **Estimated Time**: 45 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 1 (Shared Config) completed
- [ ] `layer-memory/` folder exists

### Sub-Tasks
- [ ] **17.1**: Implement fix storage with FixRecord dataclass
- [ ] **17.2**: Implement selector mappings storage
- [ ] **17.3**: Add suggest_fix method with similarity matching
- [ ] **17.4**: Add record_fix method for learning
- [ ] **17.5**: Implement import/export for knowledge transfer
- [ ] **17.6**: Add success rate tracking

### Verification
- [ ] Fixes persist across sessions (JSON storage)
- [ ] Can find similar fixes by pattern matching
- [ ] Success rate updates correctly
- [ ] Export/import works for knowledge transfer

---

## 🎯 OBJECTIVE

Implement persistent memory for learning from past fixes. The Memory Layer stores:
- Successful fix patterns
- Selector mappings (original → healed)
- Error pattern statistics
- Session history

---

## 📁 FILE STRUCTURE

```
layer-memory/
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── layer_memory/
│       ├── __init__.py
│       ├── memory_layer.py      # Main memory layer
│       ├── models.py            # FixRecord, SelectorMapping
│       └── storage.py           # JSON persistence
├── data/
│   ├── fixes.json
│   ├── selectors.json
│   └── stats.json
└── tests/
    ├── __init__.py
    └── test_memory_layer.py
```

---

## 🔧 IMPLEMENTATION

### 17.1 Models (src/layer_memory/models.py)

```python
"""Memory Layer data models."""

from dataclasses import dataclass, asdict, field
from typing import Optional
from datetime import datetime


@dataclass
class FixRecord:
    """Record of a fix application."""
    id: str
    timestamp: str
    original_issue: str
    fix_type: str
    original_code: str
    fixed_code: str
    success: bool
    success_count: int = 0
    failure_count: int = 0
    last_used: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    
    @property
    def success_rate(self) -> float:
        total = self.success_count + self.failure_count
        return self.success_count / total if total > 0 else 0.0
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> "FixRecord":
        return cls(**data)


@dataclass
class SelectorMapping:
    """Mapping of original to healed selectors."""
    original: str
    healed: str
    context_hash: str  # Hash of DOM context
    success_count: int = 0
    created_at: str = ""
    last_used: Optional[str] = None
    
    def to_dict(self) -> dict:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> "SelectorMapping":
        return cls(**data)
```

### 17.2 Memory Layer (src/layer_memory/memory_layer.py)

```python
"""Memory Layer - Persistent storage and learning."""

from typing import Any, Dict, List, Optional
from datetime import datetime
import json
import logging
from pathlib import Path

from .models import FixRecord, SelectorMapping

logger = logging.getLogger(__name__)


class MemoryLayer:
    """
    Persistent memory for learning from past fixes.
    
    Stores:
    - Successful fix patterns
    - Selector mappings
    - Error pattern statistics
    - Session history
    """
    
    def __init__(self, storage_path: str = "data"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        self.fixes_file = self.storage_path / "fixes.json"
        self.selectors_file = self.storage_path / "selectors.json"
        self.stats_file = self.storage_path / "stats.json"
        
        self.fixes: Dict[str, FixRecord] = {}
        self.selectors: Dict[str, SelectorMapping] = {}
        self.stats: Dict[str, Any] = {"total_fixes": 0, "success_rate": 0.0}
        
        self._initialized = False
    
    async def initialize(self):
        """Load data from persistent storage."""
        await self._load_fixes()
        await self._load_selectors()
        await self._load_stats()
        self._initialized = True
        logger.info(f"Memory initialized: {len(self.fixes)} fixes, {len(self.selectors)} selectors")
    
    # ==================== FIX STORAGE ====================
    
    async def store_fix(
        self,
        original_issue: str,
        solution: str,
        fix_type: str,
        original_code: str = "",
        success: bool = True,
        metadata: Optional[Dict] = None
    ) -> str:
        """Store a fix in memory."""
        fix_id = f"fix_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{len(self.fixes)}"
        
        record = FixRecord(
            id=fix_id,
            timestamp=datetime.now().isoformat(),
            original_issue=original_issue,
            fix_type=fix_type,
            original_code=original_code,
            fixed_code=solution,
            success=success,
            success_count=1 if success else 0,
            failure_count=0 if success else 1,
            metadata=metadata or {}
        )
        
        self.fixes[fix_id] = record
        await self._save_fixes()
        
        logger.info(f"Stored fix: {fix_id}")
        return fix_id
    
    async def record_fix(
        self,
        error_pattern: str,
        fix_type: str,
        original_code: str,
        fixed_code: str,
        metadata: Optional[Dict] = None
    ) -> str:
        """
        Record a new fix in the knowledge base.
        Matches the knowledge-base.js recordFix() method.
        """
        return await self.store_fix(
            original_issue=error_pattern,
            solution=fixed_code,
            fix_type=fix_type,
            original_code=original_code,
            success=True,
            metadata=metadata
        )
    
    # ==================== FIX RETRIEVAL ====================
    
    async def find_similar_fix(self, issue_description: str) -> Optional[FixRecord]:
        """Find a similar fix from history using keyword matching."""
        issue_words = set(issue_description.lower().split())
        
        best_match = None
        best_score = 0
        
        for fix in self.fixes.values():
            if fix.success_rate < 0.5:
                continue
            
            fix_words = set(fix.original_issue.lower().split())
            overlap = len(issue_words & fix_words)
            
            if overlap > best_score:
                best_score = overlap
                best_match = fix
        
        return best_match if best_score >= 3 else None
    
    async def suggest_fix(
        self, 
        error_pattern: str, 
        context: Optional[Dict] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Suggest a fix based on error pattern matching.
        Matches the knowledge-base.js suggestFix() method.
        """
        logger.info(f"Searching for fix matching: {error_pattern[:50]}...")
        
        candidates = []
        
        for fix_id, fix in self.fixes.items():
            score = self._calculate_match_score(error_pattern, fix.original_issue)
            
            # Penalize low success rate
            if fix.success_rate < 0.5:
                score *= 0.5
            
            # Boost by success count
            score += min(fix.success_count * 0.1, 0.5)
            
            if score > 0.3:
                candidates.append((fix, score))
        
        if not candidates:
            logger.info("No matching fix found in knowledge base")
            return None
        
        candidates.sort(key=lambda x: x[1], reverse=True)
        best_fix, best_score = candidates[0]
        
        logger.info(f"Found fix: {best_fix.id} (score: {best_score:.2f})")
        
        return {
            "fix_id": best_fix.id,
            "fix_type": best_fix.fix_type,
            "original_code": best_fix.original_code,
            "fixed_code": best_fix.fixed_code,
            "confidence": best_score,
            "success_rate": best_fix.success_rate
        }
    
    def _calculate_match_score(self, query: str, target: str) -> float:
        """Calculate Jaccard similarity between query and target."""
        query_words = set(query.lower().split())
        target_words = set(target.lower().split())
        
        if not query_words or not target_words:
            return 0.0
        
        intersection = query_words & target_words
        union = query_words | target_words
        
        return len(intersection) / len(union) if union else 0.0
    
    # ==================== SELECTOR MAPPINGS ====================
    
    async def store_selector_mapping(
        self,
        original: str,
        healed: str,
        context_hash: str
    ):
        """Store a selector mapping."""
        key = f"{original}:{context_hash}"
        
        self.selectors[key] = SelectorMapping(
            original=original,
            healed=healed,
            context_hash=context_hash,
            success_count=1,
            created_at=datetime.now().isoformat()
        )
        
        await self._save_selectors()
        logger.info(f"Stored selector mapping: {original} -> {healed}")
    
    async def get_healed_selector(
        self,
        original: str,
        context_hash: str
    ) -> Optional[str]:
        """Get healed selector if known."""
        key = f"{original}:{context_hash}"
        mapping = self.selectors.get(key)
        
        if mapping and mapping.success_count > 0:
            return mapping.healed
        return None
    
    # ==================== SUCCESS TRACKING ====================
    
    async def update_success_rate(self, fix_id: str, success: bool):
        """Update success/failure count for a fix."""
        if fix_id in self.fixes:
            fix = self.fixes[fix_id]
            if success:
                fix.success_count += 1
            else:
                fix.failure_count += 1
            fix.last_used = datetime.now().isoformat()
            await self._save_fixes()
            logger.info(f"Updated fix {fix_id}: success_rate={fix.success_rate:.2f}")
    
    async def get_statistics(self) -> Dict[str, Any]:
        """Get overall statistics."""
        total_fixes = len(self.fixes)
        successful = sum(1 for f in self.fixes.values() if f.success_rate >= 0.5)
        
        fix_types = {}
        for fix in self.fixes.values():
            fix_types[fix.fix_type] = fix_types.get(fix.fix_type, 0) + 1
        
        return {
            "total_fixes": total_fixes,
            "successful_fixes": successful,
            "success_rate": successful / total_fixes if total_fixes > 0 else 0,
            "fix_types": fix_types,
            "total_selectors": len(self.selectors)
        }
    
    # ==================== IMPORT/EXPORT ====================
    
    async def export_knowledge(self) -> Dict[str, Any]:
        """Export all knowledge for backup/transfer."""
        return {
            "fixes": {k: v.to_dict() for k, v in self.fixes.items()},
            "selectors": {k: v.to_dict() for k, v in self.selectors.items()},
            "stats": await self.get_statistics(),
            "exported_at": datetime.now().isoformat()
        }
    
    async def import_knowledge(self, data: Dict[str, Any]):
        """Import knowledge from backup."""
        if "fixes" in data:
            for k, v in data["fixes"].items():
                if k not in self.fixes:
                    self.fixes[k] = FixRecord.from_dict(v)
        
        if "selectors" in data:
            for k, v in data["selectors"].items():
                if k not in self.selectors:
                    self.selectors[k] = SelectorMapping.from_dict(v)
        
        await self._save_fixes()
        await self._save_selectors()
        logger.info("Imported knowledge successfully")
    
    # ==================== PERSISTENCE ====================
    
    async def _load_fixes(self):
        """Load fixes from file."""
        if self.fixes_file.exists():
            try:
                with open(self.fixes_file, 'r') as f:
                    data = json.load(f)
                    self.fixes = {k: FixRecord.from_dict(v) for k, v in data.items()}
            except Exception as e:
                logger.error(f"Failed to load fixes: {e}")
    
    async def _save_fixes(self):
        """Save fixes to file."""
        try:
            with open(self.fixes_file, 'w') as f:
                data = {k: v.to_dict() for k, v in self.fixes.items()}
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save fixes: {e}")
    
    async def _load_selectors(self):
        """Load selectors from file."""
        if self.selectors_file.exists():
            try:
                with open(self.selectors_file, 'r') as f:
                    data = json.load(f)
                    self.selectors = {k: SelectorMapping.from_dict(v) for k, v in data.items()}
            except Exception as e:
                logger.error(f"Failed to load selectors: {e}")
    
    async def _save_selectors(self):
        """Save selectors to file."""
        try:
            with open(self.selectors_file, 'w') as f:
                data = {k: v.to_dict() for k, v in self.selectors.items()}
                json.dump(data, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save selectors: {e}")
    
    async def _load_stats(self):
        """Load stats from file."""
        if self.stats_file.exists():
            try:
                with open(self.stats_file, 'r') as f:
                    self.stats = json.load(f)
            except Exception as e:
                logger.error(f"Failed to load stats: {e}")
```

### 17.3 Unit Tests (tests/test_memory_layer.py)

```python
"""Unit tests for Memory Layer."""
import pytest
import tempfile
from layer_memory.memory_layer import MemoryLayer


class TestMemoryLayer:
    @pytest.fixture
    async def memory(self, tmp_path):
        layer = MemoryLayer(storage_path=str(tmp_path))
        await layer.initialize()
        return layer
    
    @pytest.mark.asyncio
    async def test_store_and_retrieve_fix(self, memory):
        fix_id = await memory.store_fix(
            original_issue="Button not found",
            solution='[data-testid="submit"]',
            fix_type="selector_heal",
            original_code='#submit-btn'
        )
        assert fix_id in memory.fixes
        assert memory.fixes[fix_id].success_count == 1
    
    @pytest.mark.asyncio
    async def test_suggest_fix(self, memory):
        await memory.store_fix(
            original_issue="Button not found with selector",
            solution='[data-testid="btn"]',
            fix_type="selector_heal"
        )
        
        suggestion = await memory.suggest_fix("Button not found")
        assert suggestion is not None
        assert suggestion["fix_type"] == "selector_heal"
    
    @pytest.mark.asyncio
    async def test_update_success_rate(self, memory):
        fix_id = await memory.store_fix(
            original_issue="Test",
            solution="Fix",
            fix_type="test"
        )
        
        await memory.update_success_rate(fix_id, success=True)
        await memory.update_success_rate(fix_id, success=False)
        
        assert memory.fixes[fix_id].success_count == 2
        assert memory.fixes[fix_id].failure_count == 1
    
    @pytest.mark.asyncio
    async def test_selector_mapping(self, memory):
        await memory.store_selector_mapping(
            original="#old-btn",
            healed='[data-testid="new-btn"]',
            context_hash="abc123"
        )
        
        healed = await memory.get_healed_selector("#old-btn", "abc123")
        assert healed == '[data-testid="new-btn"]'
    
    @pytest.mark.asyncio
    async def test_export_import(self, memory, tmp_path):
        await memory.store_fix(
            original_issue="Test issue",
            solution="Test fix",
            fix_type="test"
        )
        
        exported = await memory.export_knowledge()
        assert "fixes" in exported
        
        # Create new memory and import
        new_memory = MemoryLayer(storage_path=str(tmp_path / "new"))
        await new_memory.initialize()
        await new_memory.import_knowledge(exported)
        
        assert len(new_memory.fixes) == 1
```

---

## ✅ COMPLETION CHECKLIST

- [ ] All files created in `layer-memory/`
- [ ] FixRecord and SelectorMapping models defined
- [ ] store_fix and record_fix methods work
- [ ] suggest_fix with similarity matching works
- [ ] Success rate tracking updates correctly
- [ ] Export/import for knowledge transfer
- [ ] JSON persistence across sessions
- [ ] Unit tests pass

---

## 🔗 INTEGRATION POINTS

**Used By:**
- Task 15 (AI Sidecar Agent) - For storing and retrieving fixes
- Task 16 (Reflex Layer) - Loading learned rules
- Task 18 (Healing Engine) - Selector mappings

**Uses:**
- Task 1 (Shared Config) - Storage path configuration
