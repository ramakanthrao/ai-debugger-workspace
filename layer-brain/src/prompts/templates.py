"""Prompt templates for LLM-based analysis and fix generation.

These templates define the structured prompts used by the Brain Layer
to interact with LLM models for error analysis, selector healing,
and fix generation.
"""

# Error Analysis Prompt Template
ERROR_ANALYSIS_PROMPT = '''You are an expert test automation debugger analyzing a test failure.

## Error Information
- **Error Type**: {error_type}
- **Error Message**: {error_message}
- **Failed Selector**: {selector}
- **Step Description**: {step_description}

## Page Context (DOM Snapshot)
```html
{dom_snapshot}
```

## Recent Events
{recent_events}

## Analysis Tasks
1. Identify the root cause of this failure
2. Classify the failure type (selector_stale, timing_issue, element_not_found, assertion_failed, network_error, javascript_error, other)
3. Suggest potential fixes with confidence scores

## Response Format (JSON)
{{
    "root_cause": "Brief explanation of why the test failed",
    "failure_type": "one of: selector_stale, timing_issue, element_not_found, assertion_failed, network_error, javascript_error, other",
    "confidence": 0.0 to 1.0,
    "suggested_fixes": [
        {{
            "description": "What to fix",
            "fix_type": "selector_update | add_wait | retry | assertion_change | other",
            "priority": 1 to 5 (1 = highest),
            "estimated_confidence": 0.0 to 1.0
        }}
    ],
    "additional_context": "Any other relevant observations"
}}'''

# Selector Healing Prompt Template
SELECTOR_HEALING_PROMPT = '''You are an expert at fixing broken CSS/XPath selectors for web automation.

## Failed Selector
- **Original Selector**: `{original_selector}`
- **Selector Type**: {selector_type}
- **Error**: {error_message}

## Target Element Description
{element_description}

## Current Page DOM
```html
{dom_snapshot}
```

## Historical Selectors (Previously Worked)
{historical_selectors}

## Task
Generate alternative selectors that could match the intended element. Consider:
1. Different selector strategies (CSS, XPath, text content, attributes)
2. More robust selectors that are less likely to break
3. Selectors that match the element's semantic purpose

## Response Format (JSON)
{{
    "analysis": "Brief analysis of why the original selector failed",
    "alternatives": [
        {{
            "selector": "the new selector string",
            "selector_type": "css | xpath | text | id | name | class",
            "confidence": 0.0 to 1.0,
            "reasoning": "Why this selector should work",
            "robustness_score": 0.0 to 1.0
        }}
    ],
    "recommended_index": 0
}}'''

# Fix Generation Prompt Template
FIX_GENERATION_PROMPT = '''You are an expert test automation engineer generating fixes for test failures.

## Failure Context
- **Test Name**: {test_name}
- **Step**: {step_description}
- **Error Type**: {error_type}
- **Error Message**: {error_message}

## Root Cause Analysis
{root_cause_analysis}

## Current Code
```{code_language}
{current_code}
```

## Available Fix Strategies
{available_strategies}

## Knowledge Base Suggestions
{kb_suggestions}

## Task
Generate a concrete fix for this test failure. The fix should:
1. Address the root cause identified
2. Be robust against similar future failures
3. Follow best practices for test automation

## Response Format (JSON)
{{
    "fix_type": "selector_update | add_wait | retry_logic | assertion_change | refactor | other",
    "description": "What this fix does",
    "code_changes": [
        {{
            "file": "filename or 'inline'",
            "original": "original code snippet",
            "replacement": "new code snippet",
            "line_hint": "optional line number or context"
        }}
    ],
    "confidence": 0.0 to 1.0,
    "side_effects": ["potential side effects to watch for"],
    "verification_steps": ["how to verify the fix works"]
}}'''

# Script Generation from Steps Prompt Template
SCRIPT_FROM_STEPS_PROMPT = '''You are an expert test automation engineer converting natural language steps into executable test code.

## Test Framework
{test_framework}

## Test Steps (Natural Language)
{test_steps}

## Page Objects Available
{page_objects}

## Configuration
- Base URL: {base_url}
- Browser: {browser}
- Timeout: {timeout}ms

## Task
Convert the natural language test steps into executable test code using the specified framework.

## Requirements
1. Use appropriate waits and error handling
2. Follow page object pattern if page objects are provided
3. Include assertions where implied by the steps
4. Add comments explaining each major action

## Response Format (JSON)
{{
    "test_name": "descriptive test name",
    "test_code": "the full test code as a string",
    "imports_needed": ["list of imports"],
    "setup_required": "any setup code needed",
    "teardown_required": "any teardown code needed",
    "notes": ["implementation notes or caveats"]
}}'''


def format_error_analysis_prompt(
    error_type: str,
    error_message: str,
    selector: str = "",
    step_description: str = "",
    dom_snapshot: str = "",
    recent_events: str = "",
) -> str:
    """Format the error analysis prompt with provided context.
    
    Args:
        error_type: Type of error encountered
        error_message: The error message
        selector: The failed selector (if applicable)
        step_description: Description of the test step
        dom_snapshot: HTML snapshot of the page
        recent_events: Recent CDP events
        
    Returns:
        Formatted prompt string
    """
    return ERROR_ANALYSIS_PROMPT.format(
        error_type=error_type or "Unknown",
        error_message=error_message or "No message",
        selector=selector or "N/A",
        step_description=step_description or "N/A",
        dom_snapshot=dom_snapshot or "<html>No snapshot available</html>",
        recent_events=recent_events or "No recent events",
    )


def format_selector_healing_prompt(
    original_selector: str,
    selector_type: str,
    error_message: str,
    element_description: str = "",
    dom_snapshot: str = "",
    historical_selectors: str = "",
) -> str:
    """Format the selector healing prompt with provided context.
    
    Args:
        original_selector: The selector that failed
        selector_type: Type of selector (css, xpath, etc.)
        error_message: The error message
        element_description: Description of target element
        dom_snapshot: HTML snapshot of the page
        historical_selectors: Previously working selectors
        
    Returns:
        Formatted prompt string
    """
    return SELECTOR_HEALING_PROMPT.format(
        original_selector=original_selector,
        selector_type=selector_type or "css",
        error_message=error_message or "Element not found",
        element_description=element_description or "No description available",
        dom_snapshot=dom_snapshot or "<html>No snapshot available</html>",
        historical_selectors=historical_selectors or "No historical data",
    )


def format_fix_generation_prompt(
    test_name: str,
    step_description: str,
    error_type: str,
    error_message: str,
    root_cause_analysis: str,
    current_code: str = "",
    code_language: str = "python",
    available_strategies: str = "",
    kb_suggestions: str = "",
) -> str:
    """Format the fix generation prompt with provided context.
    
    Args:
        test_name: Name of the failing test
        step_description: Description of the failed step
        error_type: Type of error
        error_message: The error message
        root_cause_analysis: Analysis of the root cause
        current_code: Current test code
        code_language: Programming language
        available_strategies: Available fix strategies
        kb_suggestions: Suggestions from knowledge base
        
    Returns:
        Formatted prompt string
    """
    return FIX_GENERATION_PROMPT.format(
        test_name=test_name or "Unknown Test",
        step_description=step_description or "N/A",
        error_type=error_type or "Unknown",
        error_message=error_message or "No message",
        root_cause_analysis=root_cause_analysis or "No analysis available",
        current_code=current_code or "# No code provided",
        code_language=code_language,
        available_strategies=available_strategies or "All strategies available",
        kb_suggestions=kb_suggestions or "No suggestions from knowledge base",
    )


def format_script_from_steps_prompt(
    test_framework: str,
    test_steps: str,
    page_objects: str = "",
    base_url: str = "",
    browser: str = "chromium",
    timeout: int = 30000,
) -> str:
    """Format the script generation prompt with provided context.
    
    Args:
        test_framework: Target test framework
        test_steps: Natural language test steps
        page_objects: Available page objects
        base_url: Base URL for the application
        browser: Browser to use
        timeout: Default timeout in milliseconds
        
    Returns:
        Formatted prompt string
    """
    return SCRIPT_FROM_STEPS_PROMPT.format(
        test_framework=test_framework or "playwright-python",
        test_steps=test_steps,
        page_objects=page_objects or "No page objects defined",
        base_url=base_url or "http://localhost",
        browser=browser,
        timeout=timeout,
    )
