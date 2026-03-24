"""
Script Generator.

Generates Playwright test scripts from bug reports.
"""

from .step_parser import (
    StepType,
    ParsedStep,
    StepParser,
)
from .playwright_builder import (
    BuilderConfig,
    SelectorMapping,
    PlaywrightBuilder,
)
from .jira_parser import (
    JiraIssue,
    ParserConfig,
    JiraParser,
)
from .generator import (
    GeneratorConfig,
    GeneratedScript,
    ScriptGenerator,
)

__all__ = [
    # Step parser
    "StepType",
    "ParsedStep",
    "StepParser",
    # Playwright builder
    "BuilderConfig",
    "SelectorMapping",
    "PlaywrightBuilder",
    # JIRA parser
    "JiraIssue",
    "ParserConfig",
    "JiraParser",
    # Generator
    "GeneratorConfig",
    "GeneratedScript",
    "ScriptGenerator",
]

__version__ = "0.1.0"
