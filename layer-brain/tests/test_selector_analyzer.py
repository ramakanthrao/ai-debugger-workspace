"""Tests for selector analyzer."""

import pytest
import json
from unittest.mock import AsyncMock, MagicMock

from src.analyzers.selector_analyzer import (
    SelectorAnalyzer,
    SelectorAlternative,
    SelectorAnalysisResult,
    SelectorType,
    _extract_json,
)


class TestSelectorAlternative:
    """Tests for SelectorAlternative dataclass."""
    
    def test_from_dict(self):
        """Test creating SelectorAlternative from dictionary."""
        data = {
            "selector": "#new-btn",
            "selector_type": "css",
            "confidence": 0.9,
            "reasoning": "Uses stable ID",
            "robustness_score": 0.85,
        }
        alt = SelectorAlternative.from_dict(data)
        
        assert alt.selector == "#new-btn"
        assert alt.selector_type == SelectorType.CSS
        assert alt.confidence == 0.9
        assert alt.reasoning == "Uses stable ID"
        assert alt.robustness_score == 0.85
    
    def test_from_dict_with_unknown_type(self):
        """Test handling unknown selector type."""
        data = {
            "selector": "//div",
            "selector_type": "unknown_type",
            "confidence": 0.5,
            "reasoning": "",
            "robustness_score": 0.5,
        }
        alt = SelectorAlternative.from_dict(data)
        
        assert alt.selector_type == SelectorType.CSS  # Default
    
    def test_from_dict_xpath(self):
        """Test creating XPath selector."""
        data = {
            "selector": "//button[@id='submit']",
            "selector_type": "xpath",
            "confidence": 0.8,
            "reasoning": "XPath with ID",
            "robustness_score": 0.75,
        }
        alt = SelectorAlternative.from_dict(data)
        
        assert alt.selector_type == SelectorType.XPATH


class TestSelectorAnalysisResult:
    """Tests for SelectorAnalysisResult dataclass."""
    
    def test_from_llm_response_valid(self):
        """Test parsing valid LLM response."""
        response = json.dumps({
            "analysis": "Selector targets dynamic class",
            "alternatives": [
                {
                    "selector": "[data-testid='submit']",
                    "selector_type": "css",
                    "confidence": 0.95,
                    "reasoning": "Data attribute is stable",
                    "robustness_score": 0.9,
                },
                {
                    "selector": "//button[text()='Submit']",
                    "selector_type": "xpath",
                    "confidence": 0.8,
                    "reasoning": "Text content based",
                    "robustness_score": 0.7,
                },
            ],
            "recommended_index": 0,
        })
        
        result = SelectorAnalysisResult.from_llm_response(response)
        
        assert result.analysis == "Selector targets dynamic class"
        assert len(result.alternatives) == 2
        assert result.recommended_index == 0
    
    def test_recommended_property(self):
        """Test recommended property returns correct alternative."""
        result = SelectorAnalysisResult(
            analysis="Test",
            alternatives=[
                SelectorAlternative("#first", SelectorType.CSS, 0.9, "First", 0.8),
                SelectorAlternative("#second", SelectorType.CSS, 0.8, "Second", 0.7),
            ],
            recommended_index=1,
        )
        
        assert result.recommended.selector == "#second"
    
    def test_recommended_empty_alternatives(self):
        """Test recommended property with no alternatives."""
        result = SelectorAnalysisResult(analysis="No alternatives", alternatives=[])
        assert result.recommended is None
    
    def test_best_by_confidence(self):
        """Test best_by_confidence property."""
        result = SelectorAnalysisResult(
            analysis="Test",
            alternatives=[
                SelectorAlternative("#low", SelectorType.CSS, 0.5, "", 0.9),
                SelectorAlternative("#high", SelectorType.CSS, 0.95, "", 0.3),
                SelectorAlternative("#mid", SelectorType.CSS, 0.7, "", 0.6),
            ],
        )
        
        assert result.best_by_confidence.selector == "#high"
    
    def test_best_by_robustness(self):
        """Test best_by_robustness property."""
        result = SelectorAnalysisResult(
            analysis="Test",
            alternatives=[
                SelectorAlternative("#low", SelectorType.CSS, 0.9, "", 0.3),
                SelectorAlternative("#high", SelectorType.CSS, 0.5, "", 0.95),
                SelectorAlternative("#mid", SelectorType.CSS, 0.7, "", 0.6),
            ],
        )
        
        assert result.best_by_robustness.selector == "#high"
    
    def test_from_llm_response_invalid(self):
        """Test handling invalid LLM response."""
        response = "Not valid JSON"
        
        result = SelectorAnalysisResult.from_llm_response(response)
        
        assert "Parse error" in result.analysis
        assert len(result.alternatives) == 0


class TestSelectorAnalyzer:
    """Tests for SelectorAnalyzer class."""
    
    @pytest.fixture
    def mock_llm_client(self):
        """Create mock LLM client."""
        client = MagicMock()
        client.generate = AsyncMock()
        return client
    
    @pytest.fixture
    def analyzer(self, mock_llm_client):
        """Create SelectorAnalyzer with mock client."""
        return SelectorAnalyzer(
            llm_client=mock_llm_client,
            max_dom_length=1000,
            max_alternatives=3,
        )
    
    @pytest.mark.asyncio
    async def test_analyze_success(self, analyzer, mock_llm_client):
        """Test successful selector analysis."""
        mock_llm_client.generate.return_value = json.dumps({
            "analysis": "Class name is dynamic",
            "alternatives": [
                {
                    "selector": "#stable-id",
                    "selector_type": "css",
                    "confidence": 0.9,
                    "reasoning": "Uses stable ID",
                    "robustness_score": 0.85,
                }
            ],
            "recommended_index": 0,
        })
        
        result = await analyzer.analyze(
            original_selector=".dynamic-class-123",
            selector_type="css",
            error_message="Element not found",
            dom_snapshot="<div id='stable-id'>Content</div>",
        )
        
        assert result.analysis == "Class name is dynamic"
        assert len(result.alternatives) == 1
        assert result.recommended.selector == "#stable-id"
    
    @pytest.mark.asyncio
    async def test_analyze_limits_alternatives(self, analyzer, mock_llm_client):
        """Test that alternatives are limited to max."""
        mock_llm_client.generate.return_value = json.dumps({
            "analysis": "Multiple options",
            "alternatives": [
                {"selector": f"#alt{i}", "selector_type": "css", "confidence": 0.8, "reasoning": "", "robustness_score": 0.7}
                for i in range(10)
            ],
            "recommended_index": 0,
        })
        
        result = await analyzer.analyze(
            original_selector=".old",
            selector_type="css",
        )
        
        # Should be limited to max_alternatives (3)
        assert len(result.alternatives) == 3
    
    @pytest.mark.asyncio
    async def test_analyze_with_historical_selectors(self, analyzer, mock_llm_client):
        """Test analysis with historical selectors."""
        mock_llm_client.generate.return_value = json.dumps({
            "analysis": "Found similar historical",
            "alternatives": [],
            "recommended_index": 0,
        })
        
        await analyzer.analyze(
            original_selector="#current",
            historical_selectors=["#old1", "#old2", "#old3"],
        )
        
        # Check prompt contains historical selectors
        call_args = mock_llm_client.generate.call_args
        prompt = call_args[0][0]
        assert "#old1" in prompt or "old" in prompt.lower()
    
    @pytest.mark.asyncio
    async def test_validate_selector_css_valid(self, analyzer):
        """Test CSS selector validation - valid."""
        valid, reason = await analyzer.validate_selector(
            selector="#my-id .class",
            selector_type="css",
            dom_snapshot="<div>test</div>",
        )
        
        assert valid is True
        assert "valid" in reason.lower()
    
    @pytest.mark.asyncio
    async def test_validate_selector_css_unbalanced_brackets(self, analyzer):
        """Test CSS selector validation - unbalanced brackets."""
        valid, reason = await analyzer.validate_selector(
            selector="div[attr='value'",
            selector_type="css",
            dom_snapshot="<div>test</div>",
        )
        
        assert valid is False
        assert "bracket" in reason.lower()
    
    @pytest.mark.asyncio
    async def test_validate_selector_xpath_valid(self, analyzer):
        """Test XPath selector validation - valid."""
        valid, reason = await analyzer.validate_selector(
            selector="//div[@id='test']",
            selector_type="xpath",
            dom_snapshot="<div>test</div>",
        )
        
        assert valid is True
    
    @pytest.mark.asyncio
    async def test_validate_selector_xpath_invalid_start(self, analyzer):
        """Test XPath selector validation - invalid start."""
        valid, reason = await analyzer.validate_selector(
            selector="div/span",
            selector_type="xpath",
            dom_snapshot="<div>test</div>",
        )
        
        assert valid is False
        assert "start" in reason.lower()
    
    @pytest.mark.asyncio
    async def test_validate_selector_empty(self, analyzer):
        """Test validation with empty selector."""
        valid, reason = await analyzer.validate_selector(
            selector="",
            selector_type="css",
            dom_snapshot="<div>test</div>",
        )
        
        assert valid is False
        assert "empty" in reason.lower()
    
    def test_format_historical_selectors_empty(self, analyzer):
        """Test formatting empty historical selectors."""
        result = analyzer._format_historical_selectors([])
        assert result == "No historical data"
    
    def test_format_historical_selectors(self, analyzer):
        """Test formatting historical selectors."""
        result = analyzer._format_historical_selectors(["#sel1", "#sel2"])
        assert "#sel1" in result
        assert "#sel2" in result
