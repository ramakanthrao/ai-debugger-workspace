"""Tests for Brain Layer main module."""

import pytest
import json
from unittest.mock import AsyncMock, MagicMock

from src.brain_layer import (
    BrainLayer,
    AnalysisContext,
    BrainResult,
)
from src.analyzers.error_analyzer import FailureType, ErrorAnalysis, SuggestedFix
from src.analyzers.selector_analyzer import SelectorAlternative, SelectorType, SelectorAnalysisResult
from src.generators.fix_generator import FixResult, FixType, CodeChange


class TestAnalysisContext:
    """Tests for AnalysisContext dataclass."""
    
    def test_default_values(self):
        """Test AnalysisContext default values."""
        context = AnalysisContext()
        
        assert context.test_name == ""
        assert context.step_description == ""
        assert context.error_type == ""
        assert context.error_message == ""
        assert context.selector == ""
        assert context.dom_snapshot == ""
        assert context.recent_events == []
        assert context.current_code == ""
        assert context.code_language == "python"
        assert context.historical_selectors == []
    
    def test_with_values(self):
        """Test AnalysisContext with values."""
        context = AnalysisContext(
            test_name="test_login",
            error_type="TimeoutError",
            error_message="Timeout",
            selector="#btn",
        )
        
        assert context.test_name == "test_login"
        assert context.error_type == "TimeoutError"


class TestBrainResult:
    """Tests for BrainResult dataclass."""
    
    def test_default_values(self):
        """Test BrainResult default values."""
        result = BrainResult()
        
        assert result.error_analysis is None
        assert result.selector_analysis is None
        assert result.fix_result is None
        assert result.success is False
        assert result.error is None
    
    def test_has_fix_true(self):
        """Test has_fix property when fix has changes."""
        result = BrainResult(
            fix_result=FixResult(
                fix_type=FixType.ADD_WAIT,
                description="Add wait",
                code_changes=[CodeChange("test.py", "old", "new")],
            )
        )
        
        assert result.has_fix is True
    
    def test_has_fix_false_no_changes(self):
        """Test has_fix property when fix has no changes."""
        result = BrainResult(
            fix_result=FixResult(
                fix_type=FixType.OTHER,
                description="No changes",
                code_changes=[],
            )
        )
        
        assert result.has_fix is False
    
    def test_has_fix_false_no_fix(self):
        """Test has_fix property when no fix result."""
        result = BrainResult()
        assert result.has_fix is False
    
    def test_recommended_selector(self):
        """Test recommended_selector property."""
        alt = SelectorAlternative("#new", SelectorType.CSS, 0.9, "reason", 0.8)
        result = BrainResult(
            selector_analysis=SelectorAnalysisResult(
                analysis="test",
                alternatives=[alt],
                recommended_index=0,
            )
        )
        
        assert result.recommended_selector == alt
    
    def test_recommended_selector_none(self):
        """Test recommended_selector when no analysis."""
        result = BrainResult()
        assert result.recommended_selector is None
    
    def test_confidence_calculation(self):
        """Test confidence property calculation."""
        result = BrainResult(
            error_analysis=ErrorAnalysis(
                root_cause="test",
                failure_type=FailureType.TIMING_ISSUE,
                confidence=0.8,
            ),
            fix_result=FixResult(
                fix_type=FixType.ADD_WAIT,
                description="test",
                confidence=0.9,
            ),
        )
        
        # Average of 0.8 and 0.9
        assert abs(result.confidence - 0.85) < 0.0001
    
    def test_confidence_empty(self):
        """Test confidence when no components."""
        result = BrainResult()
        assert result.confidence == 0.0


class TestBrainLayer:
    """Tests for BrainLayer class."""
    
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
        client.record_fix = AsyncMock()
        return client
    
    @pytest.fixture
    def brain(self, mock_llm_client):
        """Create BrainLayer with mock client."""
        return BrainLayer(
            llm_client=mock_llm_client,
            knowledge_client=None,
            max_dom_length=1000,
        )
    
    @pytest.fixture
    def brain_with_kb(self, mock_llm_client, mock_kb_client):
        """Create BrainLayer with both clients."""
        return BrainLayer(
            llm_client=mock_llm_client,
            knowledge_client=mock_kb_client,
            max_dom_length=1000,
        )
    
    @pytest.mark.asyncio
    async def test_process_full_pipeline(self, brain, mock_llm_client):
        """Test full processing pipeline."""
        # Mock error analysis response
        error_response = json.dumps({
            "root_cause": "Element not found",
            "failure_type": "element_not_found",
            "confidence": 0.9,
            "suggested_fixes": [],
        })
        
        # Mock selector analysis response
        selector_response = json.dumps({
            "analysis": "Selector broken",
            "alternatives": [
                {"selector": "#new", "selector_type": "css", "confidence": 0.8, "reasoning": "test", "robustness_score": 0.7}
            ],
            "recommended_index": 0,
        })
        
        # Mock fix generation response
        fix_response = json.dumps({
            "fix_type": "selector_update",
            "description": "Update selector",
            "code_changes": [{"file": "test.py", "original": "#old", "replacement": "#new"}],
            "confidence": 0.85,
        })
        
        # Return different responses for each call
        mock_llm_client.generate.side_effect = [error_response, selector_response, fix_response]
        
        context = AnalysisContext(
            test_name="test_login",
            error_type="TimeoutError",
            error_message="Element not found",
            selector="#login-btn",
        )
        
        result = await brain.process(context)
        
        assert result.success is True
        assert result.error_analysis is not None
        assert result.selector_analysis is not None  # Because it's a selector error
        assert result.fix_result is not None
        assert result.error is None
    
    @pytest.mark.asyncio
    async def test_process_non_selector_error(self, brain, mock_llm_client):
        """Test processing non-selector error (skips selector analysis)."""
        error_response = json.dumps({
            "root_cause": "Network timeout",
            "failure_type": "network_error",
            "confidence": 0.85,
            "suggested_fixes": [],
        })
        
        fix_response = json.dumps({
            "fix_type": "retry_logic",
            "description": "Add retry",
            "code_changes": [],
            "confidence": 0.8,
        })
        
        mock_llm_client.generate.side_effect = [error_response, fix_response]
        
        context = AnalysisContext(
            error_type="NetworkError",
            error_message="Connection timeout",
        )
        
        result = await brain.process(context)
        
        assert result.success is True
        assert result.selector_analysis is None  # Should be skipped
        assert result.error_analysis.failure_type == FailureType.NETWORK_ERROR
    
    @pytest.mark.asyncio
    async def test_process_error_handling(self, brain, mock_llm_client):
        """Test error handling in process.
        
        Note: Individual analyzers handle their own errors gracefully,
        so the overall process may still succeed with degraded results.
        """
        mock_llm_client.generate.side_effect = Exception("LLM unavailable")
        
        context = AnalysisContext(
            error_type="Error",
            error_message="Test",
        )
        
        result = await brain.process(context)
        
        # Process succeeds but with degraded results
        assert result.success is True
        # Error analysis should show failure in root cause
        assert result.error_analysis is not None
        assert "failed" in result.error_analysis.root_cause.lower() or "LLM unavailable" in result.error_analysis.root_cause
        # Confidence should be 0 due to failures
        assert result.error_analysis.confidence == 0.0
    
    @pytest.mark.asyncio
    async def test_analyze_error(self, brain, mock_llm_client):
        """Test direct error analysis."""
        mock_llm_client.generate.return_value = json.dumps({
            "root_cause": "Assertion mismatch",
            "failure_type": "assertion_failed",
            "confidence": 0.95,
            "suggested_fixes": [],
        })
        
        context = AnalysisContext(
            error_type="AssertionError",
            error_message="Expected 5, got 3",
        )
        
        analysis = await brain.analyze_error(context)
        
        assert analysis.failure_type == FailureType.ASSERTION_FAILED
        assert analysis.confidence == 0.95
    
    @pytest.mark.asyncio
    async def test_analyze_selector(self, brain, mock_llm_client):
        """Test direct selector analysis."""
        mock_llm_client.generate.return_value = json.dumps({
            "analysis": "ID changed",
            "alternatives": [
                {"selector": "[data-testid='btn']", "selector_type": "css", "confidence": 0.9, "reasoning": "Stable", "robustness_score": 0.85}
            ],
            "recommended_index": 0,
        })
        
        context = AnalysisContext(
            selector="#old-id",
            dom_snapshot="<button data-testid='btn'>Click</button>",
        )
        
        result = await brain.analyze_selector(context)
        
        assert len(result.alternatives) == 1
        assert result.recommended.selector == "[data-testid='btn']"
    
    @pytest.mark.asyncio
    async def test_generate_fix(self, brain, mock_llm_client):
        """Test direct fix generation."""
        mock_llm_client.generate.return_value = json.dumps({
            "fix_type": "add_wait",
            "description": "Wait for element",
            "code_changes": [{"file": "test.py", "original": "click()", "replacement": "wait()\nclick()"}],
            "confidence": 0.88,
        })
        
        context = AnalysisContext(
            test_name="test_submit",
            error_type="TimeoutError",
            error_message="Timeout",
        )
        
        fix = await brain.generate_fix(context)
        
        assert fix.fix_type == FixType.ADD_WAIT
        assert fix.has_changes is True
    
    @pytest.mark.asyncio
    async def test_heal_selector(self, brain, mock_llm_client):
        """Test heal_selector convenience method."""
        mock_llm_client.generate.return_value = json.dumps({
            "analysis": "Element moved",
            "alternatives": [
                {"selector": "#new-btn", "selector_type": "css", "confidence": 0.92, "reasoning": "New ID", "robustness_score": 0.9}
            ],
            "recommended_index": 0,
        })
        
        result = await brain.heal_selector(
            selector="#old-btn",
            dom_snapshot="<button id='new-btn'>Click</button>",
            error_message="Not found",
        )
        
        assert result is not None
        assert result.selector == "#new-btn"
    
    @pytest.mark.asyncio
    async def test_record_fix_result(self, brain_with_kb, mock_kb_client):
        """Test recording fix result to knowledge base."""
        fix = FixResult(
            fix_type=FixType.SELECTOR_UPDATE,
            description="Updated selector",
            code_changes=[CodeChange("test.py", "#old", "#new")],
            confidence=0.9,
        )
        
        context = AnalysisContext(
            error_type="TimeoutError",
            error_message="Element not found: #old",
        )
        
        await brain_with_kb.record_fix_result(fix, success=True, context=context)
        
        mock_kb_client.record_fix.assert_called_once()
        call_args = mock_kb_client.record_fix.call_args
        assert call_args.kwargs["success"] is True
    
    @pytest.mark.asyncio
    async def test_record_fix_result_no_kb(self, brain):
        """Test recording fix result without knowledge base client."""
        fix = FixResult(fix_type=FixType.OTHER, description="test")
        context = AnalysisContext()
        
        # Should not raise error
        await brain.record_fix_result(fix, success=True, context=context)
    
    def test_is_selector_error_true(self, brain):
        """Test _is_selector_error returns true for selector errors."""
        analysis = ErrorAnalysis(
            root_cause="Selector stale",
            failure_type=FailureType.SELECTOR_STALE,
            confidence=0.9,
        )
        
        assert brain._is_selector_error(analysis) is True
        
        analysis2 = ErrorAnalysis(
            root_cause="Not found",
            failure_type=FailureType.ELEMENT_NOT_FOUND,
            confidence=0.9,
        )
        
        assert brain._is_selector_error(analysis2) is True
    
    def test_is_selector_error_false(self, brain):
        """Test _is_selector_error returns false for non-selector errors."""
        analysis = ErrorAnalysis(
            root_cause="Network issue",
            failure_type=FailureType.NETWORK_ERROR,
            confidence=0.9,
        )
        
        assert brain._is_selector_error(analysis) is False
    
    def test_infer_selector_type_css(self, brain):
        """Test selector type inference for CSS."""
        assert brain._infer_selector_type(".class") == "class"
        assert brain._infer_selector_type("#id") == "id"
        assert brain._infer_selector_type("div.class") == "css"
        assert brain._infer_selector_type("button[type='submit']") == "css"
    
    def test_infer_selector_type_xpath(self, brain):
        """Test selector type inference for XPath."""
        assert brain._infer_selector_type("//div[@id='test']") == "xpath"
        assert brain._infer_selector_type("(//button)[1]") == "xpath"
    
    def test_infer_selector_type_text(self, brain):
        """Test selector type inference for text."""
        assert brain._infer_selector_type("text=Login") == "text"
    
    def test_infer_selector_type_empty(self, brain):
        """Test selector type inference for empty."""
        assert brain._infer_selector_type("") == "css"
    
    def test_component_accessors(self, brain):
        """Test component accessor properties."""
        assert brain.error_analyzer is not None
        assert brain.selector_analyzer is not None
        assert brain.fix_generator is not None
