"""Tests for prompt templates."""

import pytest
from src.prompts.templates import (
    ERROR_ANALYSIS_PROMPT,
    SELECTOR_HEALING_PROMPT,
    FIX_GENERATION_PROMPT,
    SCRIPT_FROM_STEPS_PROMPT,
    format_error_analysis_prompt,
    format_selector_healing_prompt,
    format_fix_generation_prompt,
    format_script_from_steps_prompt,
)


class TestErrorAnalysisPrompt:
    """Tests for error analysis prompt template."""
    
    def test_prompt_contains_required_sections(self):
        """Test that prompt template has required sections."""
        assert "Error Information" in ERROR_ANALYSIS_PROMPT
        assert "Page Context" in ERROR_ANALYSIS_PROMPT
        assert "Analysis Tasks" in ERROR_ANALYSIS_PROMPT
        assert "Response Format" in ERROR_ANALYSIS_PROMPT
    
    def test_prompt_has_json_format(self):
        """Test that prompt expects JSON response."""
        assert '"root_cause"' in ERROR_ANALYSIS_PROMPT
        assert '"failure_type"' in ERROR_ANALYSIS_PROMPT
        assert '"suggested_fixes"' in ERROR_ANALYSIS_PROMPT
    
    def test_format_error_analysis_prompt(self):
        """Test formatting error analysis prompt."""
        prompt = format_error_analysis_prompt(
            error_type="TimeoutError",
            error_message="Element not found: #login-btn",
            selector="#login-btn",
            step_description="Click login button",
            dom_snapshot="<html><body></body></html>",
            recent_events="- [12:00] click: button",
        )
        
        assert "TimeoutError" in prompt
        assert "Element not found: #login-btn" in prompt
        assert "#login-btn" in prompt
        assert "Click login button" in prompt
        assert "<html><body></body></html>" in prompt
    
    def test_format_with_empty_values(self):
        """Test formatting with empty values uses defaults."""
        prompt = format_error_analysis_prompt(
            error_type="",
            error_message="",
        )
        
        assert "Unknown" in prompt
        assert "No message" in prompt
        assert "N/A" in prompt


class TestSelectorHealingPrompt:
    """Tests for selector healing prompt template."""
    
    def test_prompt_contains_required_sections(self):
        """Test that prompt template has required sections."""
        assert "Failed Selector" in SELECTOR_HEALING_PROMPT
        assert "Target Element Description" in SELECTOR_HEALING_PROMPT
        assert "Current Page DOM" in SELECTOR_HEALING_PROMPT
        assert "Response Format" in SELECTOR_HEALING_PROMPT
    
    def test_prompt_has_json_format(self):
        """Test that prompt expects JSON response."""
        assert '"analysis"' in SELECTOR_HEALING_PROMPT
        assert '"alternatives"' in SELECTOR_HEALING_PROMPT
        assert '"selector"' in SELECTOR_HEALING_PROMPT
    
    def test_format_selector_healing_prompt(self):
        """Test formatting selector healing prompt."""
        prompt = format_selector_healing_prompt(
            original_selector="#old-btn",
            selector_type="css",
            error_message="Element not found",
            element_description="Submit button",
            dom_snapshot="<button id='new-btn'>Submit</button>",
            historical_selectors=".submit-btn, button.submit",
        )
        
        assert "#old-btn" in prompt
        assert "css" in prompt
        assert "Element not found" in prompt
        assert "Submit button" in prompt
    
    def test_format_with_defaults(self):
        """Test formatting uses reasonable defaults."""
        prompt = format_selector_healing_prompt(
            original_selector=".btn",
            selector_type="",
            error_message="",
        )
        
        assert ".btn" in prompt
        assert "css" in prompt  # Default selector type


class TestFixGenerationPrompt:
    """Tests for fix generation prompt template."""
    
    def test_prompt_contains_required_sections(self):
        """Test that prompt template has required sections."""
        assert "Failure Context" in FIX_GENERATION_PROMPT
        assert "Root Cause Analysis" in FIX_GENERATION_PROMPT
        assert "Current Code" in FIX_GENERATION_PROMPT
        assert "Response Format" in FIX_GENERATION_PROMPT
    
    def test_prompt_has_json_format(self):
        """Test that prompt expects JSON response."""
        assert '"fix_type"' in FIX_GENERATION_PROMPT
        assert '"code_changes"' in FIX_GENERATION_PROMPT
        assert '"confidence"' in FIX_GENERATION_PROMPT
    
    def test_format_fix_generation_prompt(self):
        """Test formatting fix generation prompt."""
        prompt = format_fix_generation_prompt(
            test_name="test_login",
            step_description="Click submit",
            error_type="TimeoutError",
            error_message="Timeout waiting for element",
            root_cause_analysis="Element takes time to appear",
            current_code="page.click('#btn')",
            code_language="python",
        )
        
        assert "test_login" in prompt
        assert "Click submit" in prompt
        assert "TimeoutError" in prompt
        assert "page.click('#btn')" in prompt
        assert "python" in prompt


class TestScriptFromStepsPrompt:
    """Tests for script from steps prompt template."""
    
    def test_prompt_contains_required_sections(self):
        """Test that prompt template has required sections."""
        assert "Test Framework" in SCRIPT_FROM_STEPS_PROMPT
        assert "Test Steps" in SCRIPT_FROM_STEPS_PROMPT
        assert "Configuration" in SCRIPT_FROM_STEPS_PROMPT
        assert "Response Format" in SCRIPT_FROM_STEPS_PROMPT
    
    def test_format_script_from_steps_prompt(self):
        """Test formatting script generation prompt."""
        prompt = format_script_from_steps_prompt(
            test_framework="playwright-python",
            test_steps="1. Navigate to login\n2. Enter credentials\n3. Click submit",
            page_objects="LoginPage",
            base_url="http://localhost:3000",
            browser="chromium",
            timeout=30000,
        )
        
        assert "playwright-python" in prompt
        assert "Navigate to login" in prompt
        assert "LoginPage" in prompt
        assert "http://localhost:3000" in prompt
