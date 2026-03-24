"""
Tests for the Knowledge Base MCP Server.
"""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime

from src.knowledge_store import Fix, KnowledgeQuery, KnowledgeStore
from src.similarity import (
    fuzzy_match,
    extract_selector_parts,
    selector_similarity,
    error_signature_match,
    normalize_error_signature,
    levenshtein_distance,
    levenshtein_similarity,
)
from src.server import KnowledgeMCPServer


# ============ Fix Dataclass Tests ============

class TestFix:
    """Tests for Fix dataclass."""
    
    def test_fix_creation(self):
        """Test creating a Fix."""
        fix = Fix(
            id="fix-1",
            error_signature="Element not found: .submit-btn",
            original_selector=".submit-btn",
            fixed_selector="button[type='submit']",
            fix_type="selector",
            fix_content={"new_selector": "button[type='submit']"},
        )
        
        assert fix.id == "fix-1"
        assert fix.fix_type == "selector"
        assert fix.attempts == 0
        assert fix.successes == 0
    
    def test_fix_success_rate_zero_attempts(self):
        """Test success rate with no attempts."""
        fix = Fix(
            id="fix-1",
            error_signature="",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
        )
        
        assert fix.success_rate == 0.0
    
    def test_fix_success_rate_with_attempts(self):
        """Test success rate calculation."""
        fix = Fix(
            id="fix-1",
            error_signature="",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
            attempts=10,
            successes=7,
        )
        
        assert fix.success_rate == 0.7
    
    def test_fix_confidence_low_attempts(self):
        """Test confidence with few attempts."""
        fix = Fix(
            id="fix-1",
            error_signature="",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
            attempts=2,
            successes=2,
        )
        
        # Low confidence with < 3 attempts
        assert fix.confidence == 0.5  # success_rate * 0.5
    
    def test_fix_confidence_high_attempts(self):
        """Test confidence with many attempts."""
        fix = Fix(
            id="fix-1",
            error_signature="",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
            attempts=5,
            successes=4,
        )
        
        # Full confidence with >= 3 attempts
        assert fix.confidence == 0.8


class TestKnowledgeQuery:
    """Tests for KnowledgeQuery dataclass."""
    
    def test_query_defaults(self):
        """Test query default values."""
        query = KnowledgeQuery()
        
        assert query.error_signature is None
        assert query.selector is None
        assert query.fix_type is None
        assert query.min_success_rate == 0.0
        assert query.limit == 10
    
    def test_query_with_params(self):
        """Test query with custom parameters."""
        query = KnowledgeQuery(
            error_signature="ElementNotFound",
            selector=".btn",
            fix_type="selector",
            min_success_rate=0.8,
            limit=5,
        )
        
        assert query.error_signature == "ElementNotFound"
        assert query.limit == 5


# ============ Similarity Function Tests ============

class TestSimilarity:
    """Tests for similarity functions."""
    
    def test_fuzzy_match_exact(self):
        """Test exact match."""
        assert fuzzy_match("hello", "hello") == 1.0
    
    def test_fuzzy_match_similar(self):
        """Test similar strings."""
        score = fuzzy_match("hello", "hallo")
        assert 0.7 < score < 1.0
    
    def test_fuzzy_match_different(self):
        """Test different strings."""
        score = fuzzy_match("hello", "world")
        assert score < 0.5
    
    def test_fuzzy_match_empty(self):
        """Test empty strings."""
        assert fuzzy_match("", "hello") == 0.0
        assert fuzzy_match("hello", "") == 0.0
    
    def test_extract_selector_parts_simple(self):
        """Test extracting parts from simple selector."""
        parts = extract_selector_parts("button.submit-btn")
        
        assert "tag:button" in parts
        assert "class:submit-btn" in parts
    
    def test_extract_selector_parts_complex(self):
        """Test extracting parts from complex selector."""
        parts = extract_selector_parts("div#main.container[data-test='value']")
        
        assert "tag:div" in parts
        assert "id:main" in parts
        assert "class:container" in parts
        assert "attr:data-test='value'" in parts
    
    def test_selector_similarity_identical(self):
        """Test identical selectors."""
        score = selector_similarity("button.btn-primary", "button.btn-primary")
        assert score == 1.0
    
    def test_selector_similarity_partial(self):
        """Test partially matching selectors."""
        score = selector_similarity("button.btn-primary", "button.btn-secondary")
        assert 0.3 < score < 1.0  # tag:button matches
    
    def test_normalize_error_signature(self):
        """Test error signature normalization."""
        sig = "Error at /path/to/file.js:42:10"
        normalized = normalize_error_signature(sig)
        
        assert ":42:10" not in normalized
        assert "/path/to/file.js" not in normalized
    
    def test_error_signature_match_similar(self):
        """Test matching similar error signatures."""
        sig1 = "ElementNotFound: .submit-btn at /file.js:10:5"
        sig2 = "ElementNotFound: .submit-btn at /other.js:20:3"
        
        score = error_signature_match(sig1, sig2)
        assert score > 0.7  # Should match after normalization
    
    def test_levenshtein_distance_identical(self):
        """Test Levenshtein distance for identical strings."""
        assert levenshtein_distance("hello", "hello") == 0
    
    def test_levenshtein_distance_one_edit(self):
        """Test Levenshtein distance for one edit."""
        assert levenshtein_distance("hello", "hallo") == 1
    
    def test_levenshtein_similarity(self):
        """Test Levenshtein similarity."""
        score = levenshtein_similarity("hello", "hallo")
        assert score == 0.8  # 1 - (1/5)


# ============ KnowledgeStore Tests ============

class TestKnowledgeStore:
    """Tests for KnowledgeStore."""
    
    @pytest.fixture
    def temp_store(self, tmp_path):
        """Create a store with temporary storage."""
        storage_path = tmp_path / "fixes.json"
        return KnowledgeStore(storage_path=str(storage_path))
    
    def test_add_and_get_fix(self, temp_store):
        """Test adding and retrieving a fix."""
        fix = Fix(
            id="test-fix-1",
            error_signature="ElementNotFound",
            original_selector=".old-btn",
            fixed_selector=".new-btn",
            fix_type="selector",
            fix_content={"selector": ".new-btn"},
        )
        
        temp_store.add_fix(fix)
        retrieved = temp_store.get_fix("test-fix-1")
        
        assert retrieved is not None
        assert retrieved.id == "test-fix-1"
        assert retrieved.fix_type == "selector"
    
    def test_find_fixes_by_error_signature(self, temp_store):
        """Test finding fixes by error signature."""
        fix = Fix(
            id="test-fix-1",
            error_signature="ElementNotFound: .submit-btn",
            original_selector=".submit-btn",
            fixed_selector="button[type='submit']",
            fix_type="selector",
            fix_content={},
            attempts=5,
            successes=4,
        )
        temp_store.add_fix(fix)
        
        query = KnowledgeQuery(
            error_signature="ElementNotFound: .submit-btn",
        )
        results = temp_store.find_fixes(query)
        
        assert len(results) == 1
        assert results[0].id == "test-fix-1"
    
    def test_find_fixes_by_selector(self, temp_store):
        """Test finding fixes by selector."""
        fix = Fix(
            id="test-fix-1",
            error_signature="",
            original_selector=".old-selector",
            fixed_selector=".new-selector",
            fix_type="selector",
            fix_content={},
        )
        temp_store.add_fix(fix)
        
        query = KnowledgeQuery(selector=".old-selector")
        results = temp_store.find_fixes(query)
        
        assert len(results) == 1
    
    def test_record_success(self, temp_store):
        """Test recording success."""
        fix = Fix(
            id="test-fix-1",
            error_signature="",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
        )
        temp_store.add_fix(fix)
        
        temp_store.record_success("test-fix-1")
        
        updated = temp_store.get_fix("test-fix-1")
        assert updated.attempts == 1
        assert updated.successes == 1
        assert updated.success_rate == 1.0
    
    def test_record_failure(self, temp_store):
        """Test recording failure."""
        fix = Fix(
            id="test-fix-1",
            error_signature="",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
        )
        temp_store.add_fix(fix)
        
        temp_store.record_failure("test-fix-1")
        
        updated = temp_store.get_fix("test-fix-1")
        assert updated.attempts == 1
        assert updated.successes == 0
        assert updated.success_rate == 0.0
    
    def test_get_best_fix(self, temp_store):
        """Test getting best fix."""
        # Add a low confidence fix
        fix1 = Fix(
            id="fix-low",
            error_signature="Error1",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
            attempts=5,
            successes=3,
        )
        
        # Add a high confidence fix
        fix2 = Fix(
            id="fix-high",
            error_signature="Error1",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
            attempts=5,
            successes=5,
        )
        
        temp_store.add_fix(fix1)
        temp_store.add_fix(fix2)
        
        best = temp_store.get_best_fix(error_signature="Error1")
        assert best.id == "fix-high"
    
    def test_delete_fix(self, temp_store):
        """Test deleting a fix."""
        fix = Fix(
            id="test-fix-1",
            error_signature="",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={},
        )
        temp_store.add_fix(fix)
        
        result = temp_store.delete_fix("test-fix-1")
        assert result is True
        assert temp_store.get_fix("test-fix-1") is None
    
    def test_persistence(self, tmp_path):
        """Test data persistence."""
        storage_path = tmp_path / "fixes.json"
        
        # Create store and add fix
        store1 = KnowledgeStore(storage_path=str(storage_path))
        fix = Fix(
            id="persistent-fix",
            error_signature="Persistent error",
            original_selector=None,
            fixed_selector=None,
            fix_type="config",
            fix_content={"key": "value"},
        )
        store1.add_fix(fix)
        
        # Create new store from same path
        store2 = KnowledgeStore(storage_path=str(storage_path))
        loaded = store2.get_fix("persistent-fix")
        
        assert loaded is not None
        assert loaded.error_signature == "Persistent error"


# ============ KnowledgeMCPServer Tests ============

class TestKnowledgeMCPServer:
    """Tests for KnowledgeMCPServer."""
    
    @pytest.fixture
    def server(self, tmp_path):
        """Create server with temporary storage."""
        storage_path = tmp_path / "fixes.json"
        return KnowledgeMCPServer(storage_path=str(storage_path))
    
    @pytest.fixture
    async def initialized_server(self, server):
        """Create and initialize server."""
        await server._handle_initialize({})
        return server
    
    def test_server_initialization(self, server):
        """Test server initializes correctly."""
        assert server.name == "knowledge-mcp-server"
        assert server.version == "1.0.0"
    
    @pytest.mark.asyncio
    async def test_server_has_tools(self, initialized_server):
        """Test server has expected tools."""
        result = await initialized_server._handle_tools_list({})
        tools = result["tools"]
        tool_names = [t["name"] for t in tools]
        
        assert "kb_suggest_fix" in tool_names
        assert "kb_record_fix" in tool_names
        assert "kb_update_result" in tool_names
        assert "kb_search" in tool_names
        assert "kb_get_stats" in tool_names
    
    @pytest.mark.asyncio
    async def test_record_and_suggest_fix(self, initialized_server):
        """Test recording and suggesting a fix."""
        # Record a fix
        record_result = await initialized_server._handle_record_fix({
            "error_signature": "Element not found",
            "original_selector": ".old-btn",
            "fixed_selector": ".new-btn",
            "fix_type": "selector",
            "fix_content": {"new_selector": ".new-btn"},
        })
        
        fix_id = record_result["fix_id"]
        assert record_result["success"] is True
        
        # Update with successes to meet min_success_rate
        for _ in range(3):
            await initialized_server._handle_update_result({
                "fix_id": fix_id,
                "success": True,
            })
        
        # Suggest fix
        suggest_result = await initialized_server._handle_suggest_fix({
            "error_signature": "Element not found",
        })
        
        assert suggest_result["found"] is True
        assert suggest_result["fix_id"] == fix_id
    
    @pytest.mark.asyncio
    async def test_search_fixes(self, initialized_server):
        """Test searching for fixes."""
        # Record fixes
        await initialized_server._handle_record_fix({
            "fix_type": "selector",
            "fix_content": {"value": 1},
            "error_signature": "Error A",
        })
        
        await initialized_server._handle_record_fix({
            "fix_type": "config",
            "fix_content": {"value": 2},
            "error_signature": "Error B",
        })
        
        # Search all
        result = await initialized_server._handle_search({})
        assert result["count"] == 2
        
        # Search by type
        result = await initialized_server._handle_search({
            "fix_type": "selector",
        })
        assert result["count"] == 1
    
    @pytest.mark.asyncio
    async def test_update_result(self, initialized_server):
        """Test updating fix results."""
        # Record fix
        record_result = await initialized_server._handle_record_fix({
            "fix_type": "config",
            "fix_content": {},
        })
        fix_id = record_result["fix_id"]
        
        # Record successes and failures
        await initialized_server._handle_update_result({
            "fix_id": fix_id,
            "success": True,
        })
        await initialized_server._handle_update_result({
            "fix_id": fix_id,
            "success": True,
        })
        await initialized_server._handle_update_result({
            "fix_id": fix_id,
            "success": False,
        })
        
        # Check stats
        fix = initialized_server.store.get_fix(fix_id)
        assert fix.attempts == 3
        assert fix.successes == 2
        assert abs(fix.success_rate - 0.667) < 0.01
    
    @pytest.mark.asyncio
    async def test_get_stats_empty(self, initialized_server):
        """Test getting stats with empty store."""
        result = await initialized_server._handle_get_stats({})
        assert result["total_fixes"] == 0
    
    @pytest.mark.asyncio
    async def test_get_stats_with_fixes(self, initialized_server):
        """Test getting stats with fixes."""
        await initialized_server._handle_record_fix({
            "fix_type": "selector",
            "fix_content": {},
        })
        await initialized_server._handle_record_fix({
            "fix_type": "selector",
            "fix_content": {},
        })
        await initialized_server._handle_record_fix({
            "fix_type": "config",
            "fix_content": {},
        })
        
        result = await initialized_server._handle_get_stats({})
        
        assert result["total_fixes"] == 3
        assert result["by_type"]["selector"] == 2
        assert result["by_type"]["config"] == 1
