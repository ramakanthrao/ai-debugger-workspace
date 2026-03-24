"""Tests for fix generator."""

import pytest
import json
from unittest.mock import AsyncMock, MagicMock

from src.generators.fix_generator import (
    FixGenerator,
    FixResult,
    CodeChange,
    FixType,
    _extract_json,
)


class TestCodeChange:
    """Tests for CodeChange dataclass."""
    
    def test_from_dict(self):
        """Test creating CodeChange from dictionary."""
        data = {
            "file": "test.py",
            "original": "old_code()",
            "replacement": "new_code()",
            "line_hint": "line 42",
        }
        change = CodeChange.from_dict(data)
        
        assert change.file == "test.py"
        assert change.original == "old_code()"
        assert change.replacement == "new_code()"
        assert change.line_hint == "line 42"
    
    def test_from_dict_defaults(self):
        """Test CodeChange with missing fields."""
        data = {}
        change = CodeChange.from_dict(data)
        
        assert change.file == "inline"
        assert change.original == ""
        assert change.replacement == ""
        assert change.line_hint == ""


class TestFixResult:
    """Tests for FixResult dataclass."""
    
    def test_from_llm_response_valid(self):
        """Test parsing valid LLM response."""
        response = json.dumps({
            "fix_type": "add_wait",
            "description": "Add explicit wait before click",
            "code_changes": [
                {
                    "file": "test_login.py",
                    "original": "page.click('#btn')",
                    "replacement": "page.wait_for_selector('#btn')\npage.click('#btn')",
                    "line_hint": "15",
                }
            ],
            "confidence": 0.85,
            "side_effects": ["May increase test duration"],
            "verification_steps": ["Run test and verify no timeout"],
        })
        
        result = FixResult.from_llm_response(response)
        
        assert result.fix_type == FixType.ADD_WAIT
        assert result.description == "Add explicit wait before click"
        assert len(result.code_changes) == 1
        assert result.confidence == 0.85
        assert len(result.side_effects) == 1
        assert len(result.verification_steps) == 1
    
    def test_from_llm_response_unknown_fix_type(self):
        """Test handling unknown fix type."""
        response = json.dumps({
            "fix_type": "unknown_fix",
            "description": "Some fix",
            "code_changes": [],
            "confidence": 0.5,
        })
        
        result = FixResult.from_llm_response(response)
        
        assert result.fix_type == FixType.OTHER
    
    def test_from_llm_response_invalid(self):
        """Test handling invalid JSON response."""
        response = "Not JSON"
        
        result = FixResult.from_llm_response(response)
        
        assert "Parse error" in result.description
        assert result.confidence == 0.0
    
    def test_has_changes_true(self):
        """Test has_changes property with changes."""
        result = FixResult(
            fix_type=FixType.SELECTOR_UPDATE,
            description="Update selector",
            code_changes=[CodeChange("test.py", "old", "new")],
        )
        
        assert result.has_changes is True
    
    def test_has_changes_false(self):
        """Test has_changes property without changes."""
        result = FixResult(
            fix_type=FixType.OTHER,
            description="No changes",
            code_changes=[],
        )
        
        assert result.has_changes is False
    
    def test_from_knowledge_base(self):
        """Test creating FixResult from knowledge base data."""
        kb_data = {
            "fix_type": "selector_update",
            "description": "Use data-testid instead",
            "code_changes": [
                {"file": "test.py", "original": "#old", "replacement": "[data-testid='btn']"}
            ],
            "confidence": 0.9,
        }
        
        result = FixResult.from_knowledge_base(kb_data)
        
        assert result.fix_type == FixType.SELECTOR_UPDATE
        assert result.confidence == 0.9
        assert len(result.code_changes) == 1


class TestFixGenerator:
    """Tests for FixGenerator class."""
    
    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        client = MagicMock()
        client.generate = AsyncMock()
        return client
    
    @pytest.fixture
    def mock_kb_client(self):
        """Create mock knowledge base client."""
        client = MagicMock()
        client.suggest_fix = AsyncMock(return_value=None)
        return client
    
    @pytest.fixture
    def generator(self, mock_llm_client):
        """Create FixGenerator with mock client."""
        return FixGenerator(
            llm_client=mock_llm_client,
            knowledge_client=None,
            prefer_kb=True,
            min_kb_confidence=0.7,
        )
    
    @pytest.fixture
    def generator_with_kb(self, mock_llm_client, mock_kb_client):
        """Create FixGenerator with mock clients."""
        return FixGenerator(
            llm_client=mock_llm_client,
            knowledge_client=mock_kb_client,
            prefer_kb=True,
            min_kb_confidence=0.7,
        )
    
    @pytest.mark.asyncio
    async def test_generate_success(self, generator, mock_llm_client):
        """Test successful fix generation."""
        mock_llm_client.generate.return_value = json.dumps({
            "fix_type": "add_wait",
            "description": "Add wait for element",
            "code_changes": [
                {"file": "inline", "original": "click()", "replacement": "wait(); click()"}
            ],
            "confidence": 0.9,
            "side_effects": [],
            "verification_steps": ["Run test"],
        })
        
        result = await generator.generate(
            test_name="test_login",
            step_description="Click submit",
            error_type="TimeoutError",
            error_message="Timeout",
            root_cause_analysis="Element not ready",
        )
        
        assert result.fix_type == FixType.ADD_WAIT
        assert result.has_changes is True
        assert result.confidence == 0.9
    
    @pytest.mark.asyncio
    async def test_generate_with_kb_preferred(self, generator_with_kb, mock_llm_client, mock_kb_client):
        """Test that knowledge base is preferred when available."""
        # KB returns a confident fix
        mock_kb_client.suggest_fix.return_value = {
            "fix_type": "selector_update",
            "description": "KB fix",
            "code_changes": [{"file": "test.py", "original": "a", "replacement": "b"}],
            "confidence": 0.9,
        }
        
        result = await generator_with_kb.generate(
            test_name="test_login",
            step_description="Click submit",
            error_type="TimeoutError",
            error_message="Timeout",
            root_cause_analysis="Element not ready",
        )
        
        assert result.description == "KB fix"
        # LLM should not be called when KB provides confident fix
        mock_llm_client.generate.assert_not_called()
    
    @pytest.mark.asyncio
    async def test_generate_kb_low_confidence_falls_to_llm(self, generator_with_kb, mock_llm_client, mock_kb_client):
        """Test that LLM is used when KB confidence is too low."""
        # KB returns low confidence fix
        mock_kb_client.suggest_fix.return_value = {
            "fix_type": "other",
            "description": "Low confidence KB fix",
            "confidence": 0.3,  # Below min_kb_confidence
        }
        
        mock_llm_client.generate.return_value = json.dumps({
            "fix_type": "retry_logic",
            "description": "LLM fix",
            "code_changes": [],
            "confidence": 0.8,
        })
        
        result = await generator_with_kb.generate(
            test_name="test_login",
            step_description="Click submit",
            error_type="TimeoutError",
            error_message="Timeout",
            root_cause_analysis="Element not ready",
        )
        
        assert result.description == "LLM fix"
        mock_llm_client.generate.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_generate_llm_error(self, generator, mock_llm_client):
        """Test handling LLM error."""
        mock_llm_client.generate.side_effect = Exception("LLM error")
        
        result = await generator.generate(
            test_name="test",
            step_description="step",
            error_type="Error",
            error_message="msg",
            root_cause_analysis="cause",
        )
        
        assert "Generation failed" in result.description
        assert result.confidence == 0.0
    
    def test_extract_error_pattern(self, generator):
        """Test error pattern extraction."""
        message = 'Element "#btn-123" not found after 5000ms'
        pattern = generator._extract_error_pattern(message)
        
        # Numbers should be replaced
        assert "123" not in pattern
        assert "5000" not in pattern
        assert "N" in pattern
    
    def test_extract_error_pattern_quotes(self, generator):
        """Test error pattern extraction with quotes."""
        message = 'Expected "Hello World" but got "Goodbye"'
        pattern = generator._extract_error_pattern(message)
        
        assert "Hello World" not in pattern
        assert "Goodbye" not in pattern
        assert '...' in pattern or "Expected" in pattern
    
    def test_format_strategies(self, generator):
        """Test formatting strategies."""
        strategies = ["selector_update", "add_wait"]
        result = generator._format_strategies(strategies)
        
        assert "selector_update" in result
        assert "add_wait" in result
    
    def test_format_strategies_none(self, generator):
        """Test formatting with no strategies."""
        result = generator._format_strategies(None)
        
        assert "All strategies available" in result
