"""Brain Layer package for AI Debugger.

The Brain Layer provides LLM-powered analysis and decision-making
for test failure diagnosis and fix generation.
"""

from .brain_layer import (
    BrainLayer,
    AnalysisContext,
    BrainResult,
)
from .analyzers import (
    ErrorAnalyzer,
    ErrorAnalysis,
    SelectorAnalyzer,
    SelectorAlternative,
)
from .analyzers.error_analyzer import FailureType, SuggestedFix
from .analyzers.selector_analyzer import SelectorType, SelectorAnalysisResult
from .generators import (
    FixGenerator,
    FixResult,
    CodeChange,
)
from .generators.fix_generator import FixType
from .prompts import (
    ERROR_ANALYSIS_PROMPT,
    SELECTOR_HEALING_PROMPT,
    FIX_GENERATION_PROMPT,
    SCRIPT_FROM_STEPS_PROMPT,
    format_error_analysis_prompt,
    format_selector_healing_prompt,
    format_fix_generation_prompt,
    format_script_from_steps_prompt,
)

__version__ = "0.1.0"

__all__ = [
    # Main classes
    "BrainLayer",
    "AnalysisContext",
    "BrainResult",
    # Analyzers
    "ErrorAnalyzer",
    "ErrorAnalysis",
    "FailureType",
    "SuggestedFix",
    "SelectorAnalyzer",
    "SelectorAlternative",
    "SelectorType",
    "SelectorAnalysisResult",
    # Generators
    "FixGenerator",
    "FixResult",
    "FixType",
    "CodeChange",
    # Prompts
    "ERROR_ANALYSIS_PROMPT",
    "SELECTOR_HEALING_PROMPT",
    "FIX_GENERATION_PROMPT",
    "SCRIPT_FROM_STEPS_PROMPT",
    "format_error_analysis_prompt",
    "format_selector_healing_prompt",
    "format_fix_generation_prompt",
    "format_script_from_steps_prompt",
]
