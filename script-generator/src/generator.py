"""
Script Generator.

Main component for generating Playwright scripts from bug reports.
"""

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Protocol
import structlog

from .jira_parser import JiraParser, JiraIssue
from .step_parser import StepParser, ParsedStep, StepType
from .playwright_builder import PlaywrightBuilder, BuilderConfig

logger = structlog.get_logger()


class JiraClient(Protocol):
    """Protocol for JIRA client."""
    async def call_tool(self, tool: str, params: Dict[str, Any]) -> Dict[str, Any]: ...


class LLMClient(Protocol):
    """Protocol for LLM client."""
    async def call_tool(self, tool: str, params: Dict[str, Any]) -> Dict[str, Any]: ...


@dataclass
class GeneratorConfig:
    """Configuration for script generator."""
    output_directory: str = "./generated-tests"
    filename_pattern: str = "test_{issue_key}.spec.js"
    check_syntax: bool = True
    use_llm_enhancement: bool = True
    include_metadata: bool = True
    template_path: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "output_directory": self.output_directory,
            "filename_pattern": self.filename_pattern,
            "check_syntax": self.check_syntax,
            "use_llm_enhancement": self.use_llm_enhancement,
            "include_metadata": self.include_metadata,
            "template_path": self.template_path,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "GeneratorConfig":
        """Create from dictionary."""
        return cls(
            output_directory=data.get("output_directory", "./generated-tests"),
            filename_pattern=data.get("filename_pattern", "test_{issue_key}.spec.js"),
            check_syntax=data.get("check_syntax", True),
            use_llm_enhancement=data.get("use_llm_enhancement", True),
            include_metadata=data.get("include_metadata", True),
            template_path=data.get("template_path"),
        )


@dataclass
class GeneratedScript:
    """Result of script generation."""
    issue_key: str
    content: str
    steps_count: int
    unknown_steps_count: int
    parsed_steps: List[ParsedStep]
    source: str
    timestamp: str
    file_path: Optional[str] = None
    validation_errors: List[str] = field(default_factory=list)
    
    @property
    def is_valid(self) -> bool:
        """Check if script is valid."""
        return len(self.validation_errors) == 0
    
    @property
    def confidence(self) -> float:
        """Calculate generation confidence."""
        if self.steps_count == 0:
            return 0.0
        
        known_steps = self.steps_count - self.unknown_steps_count
        return known_steps / self.steps_count
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "issue_key": self.issue_key,
            "content": self.content,
            "steps_count": self.steps_count,
            "unknown_steps_count": self.unknown_steps_count,
            "source": self.source,
            "timestamp": self.timestamp,
            "file_path": self.file_path,
            "is_valid": self.is_valid,
            "confidence": self.confidence,
            "validation_errors": self.validation_errors,
        }


class ScriptGenerator:
    """
    Generates Playwright test scripts from bug reports.
    
    Workflow:
    1. Fetch bug from JIRA (or use provided data)
    2. Parse reproduction steps
    3. Build Playwright code
    4. Generate test file
    5. Validate generated script
    
    Usage:
        generator = ScriptGenerator(jira_client, llm_client)
        result = await generator.generate_from_jira("BUG-123")
        await generator.save_script(result)
    """
    
    DEFAULT_TEMPLATE = '''// Auto-generated test for {issue_key}
// Generated: {timestamp}
// Source: {source}
// Summary: {summary}

const {{ test, expect }} = require('@playwright/test');

test('{test_name}', async ({{ page }}) => {{
{steps}
}});
'''
    
    TYPESCRIPT_TEMPLATE = '''// Auto-generated test for {issue_key}
// Generated: {timestamp}
// Source: {source}
// Summary: {summary}

import {{ test, expect }} from '@playwright/test';

test('{test_name}', async ({{ page }}) => {{
{steps}
}});
'''
    
    def __init__(
        self,
        jira_client: Optional[JiraClient] = None,
        llm_client: Optional[LLMClient] = None,
        config: Optional[GeneratorConfig] = None,
        builder_config: Optional[BuilderConfig] = None,
    ):
        """
        Initialize script generator.
        
        Args:
            jira_client: JIRA MCP client (optional)
            llm_client: LLM MCP client for enhanced parsing (optional)
            config: Generator configuration
            builder_config: Playwright builder configuration
        """
        self._jira = jira_client
        self._llm = llm_client
        self._config = config or GeneratorConfig()
        
        self._step_parser = StepParser()
        self._builder = PlaywrightBuilder(builder_config)
        self._jira_parser = JiraParser()
        
        # Custom template
        self._custom_template: Optional[str] = None
        if self._config.template_path:
            self._load_template(self._config.template_path)
    
    @property
    def config(self) -> GeneratorConfig:
        """Get generator configuration."""
        return self._config
    
    @property
    def step_parser(self) -> StepParser:
        """Get step parser."""
        return self._step_parser
    
    @property
    def builder(self) -> PlaywrightBuilder:
        """Get Playwright builder."""
        return self._builder
    
    def _load_template(self, path: str) -> None:
        """Load custom template from file."""
        try:
            template_path = Path(path)
            if template_path.exists():
                self._custom_template = template_path.read_text()
                logger.info("loaded_template", path=path)
        except Exception as e:
            logger.warning("failed_to_load_template", path=path, error=str(e))
    
    def _get_template(self) -> str:
        """Get the template to use."""
        if self._custom_template:
            return self._custom_template
        
        if self._builder.config.use_typescript:
            return self.TYPESCRIPT_TEMPLATE
        
        return self.DEFAULT_TEMPLATE
    
    async def generate_from_jira(self, issue_key: str) -> GeneratedScript:
        """
        Generate script from JIRA issue.
        
        Args:
            issue_key: JIRA issue key (e.g., "BUG-123")
        
        Returns:
            Generated script result
        
        Raises:
            ValueError: If JIRA client not configured
        """
        if not self._jira:
            raise ValueError("JIRA client not configured")
        
        logger.info("generating_from_jira", issue_key=issue_key)
        
        # Fetch issue
        issue_data = await self._jira.call_tool(
            "jira_get_issue",
            {"issue_key": issue_key},
        )
        
        # Parse issue
        issue = self._jira_parser.parse(issue_data)
        
        # Generate script
        return await self.generate_from_steps(
            steps_text=issue.steps_to_reproduce,
            issue_key=issue_key,
            source="JIRA",
            summary=issue.summary,
        )
    
    async def generate_from_steps(
        self,
        steps_text: str,
        issue_key: str = "UNKNOWN",
        source: str = "manual",
        summary: str = "",
    ) -> GeneratedScript:
        """
        Generate script from steps text.
        
        Args:
            steps_text: Raw reproduction steps
            issue_key: Issue identifier
            source: Source of the steps
            summary: Issue summary
        
        Returns:
            Generated script result
        """
        logger.info("generating_from_steps", issue_key=issue_key, source=source)
        
        # Parse steps
        parsed_steps = self._step_parser.parse(steps_text)
        
        # Optionally enhance with LLM
        if (
            self._llm
            and self._config.use_llm_enhancement
            and self._has_unknown_steps(parsed_steps)
        ):
            enhanced_steps = await self._enhance_with_llm(steps_text, parsed_steps)
            if enhanced_steps:
                parsed_steps = enhanced_steps
        
        # Build Playwright code
        steps_code = self._builder.build_steps(parsed_steps)
        
        # Generate timestamp
        timestamp = datetime.utcnow().isoformat()
        
        # Generate full script
        template = self._get_template()
        script_content = template.format(
            issue_key=issue_key,
            timestamp=timestamp,
            source=source,
            summary=summary[:100] if summary else "",
            test_name=f"Reproduce {issue_key}",
            steps=steps_code,
        )
        
        # Count unknown steps
        unknown_count = sum(
            1 for s in parsed_steps if s.step_type == StepType.UNKNOWN
        )
        
        # Validate if enabled
        validation_errors = []
        if self._config.check_syntax:
            validation_errors = self._validate_script(script_content)
        
        result = GeneratedScript(
            issue_key=issue_key,
            content=script_content,
            steps_count=len(parsed_steps),
            unknown_steps_count=unknown_count,
            parsed_steps=parsed_steps,
            source=source,
            timestamp=timestamp,
            validation_errors=validation_errors,
        )
        
        logger.info(
            "generated_script",
            issue_key=issue_key,
            steps=len(parsed_steps),
            unknown=unknown_count,
            confidence=result.confidence,
        )
        
        return result
    
    async def generate_from_json(self, bug_data: Dict[str, Any]) -> GeneratedScript:
        """
        Generate script from JSON bug data.
        
        Args:
            bug_data: Bug data with steps
        
        Returns:
            Generated script result
        """
        steps = bug_data.get("steps", [])
        if isinstance(steps, list):
            steps_text = "\n".join(steps)
        else:
            steps_text = str(steps)
        
        return await self.generate_from_steps(
            steps_text=steps_text,
            issue_key=bug_data.get("id", bug_data.get("key", "UNKNOWN")),
            source="JSON",
            summary=bug_data.get("summary", ""),
        )
    
    async def generate_from_issue(self, issue: JiraIssue) -> GeneratedScript:
        """
        Generate script from parsed JIRA issue.
        
        Args:
            issue: Parsed JIRA issue
        
        Returns:
            Generated script result
        """
        return await self.generate_from_steps(
            steps_text=issue.steps_to_reproduce,
            issue_key=issue.key,
            source="JIRA",
            summary=issue.summary,
        )
    
    async def save_script(
        self,
        result: GeneratedScript,
        output_dir: Optional[str] = None,
    ) -> str:
        """
        Save script to file.
        
        Args:
            result: Generated script result
            output_dir: Output directory (optional)
        
        Returns:
            Path to saved file
        """
        output_dir = output_dir or self._config.output_directory
        
        path = Path(output_dir)
        path.mkdir(parents=True, exist_ok=True)
        
        # Generate filename
        issue_key_safe = result.issue_key.replace("-", "_").lower()
        filename = self._config.filename_pattern.format(issue_key=issue_key_safe)
        
        file_path = path / filename
        file_path.write_text(result.content)
        
        # Update result with file path
        result.file_path = str(file_path)
        
        logger.info("saved_script", path=str(file_path))
        return str(file_path)
    
    def _has_unknown_steps(self, steps: List[ParsedStep]) -> bool:
        """Check if there are unknown steps."""
        return any(s.step_type == StepType.UNKNOWN for s in steps)
    
    async def _enhance_with_llm(
        self,
        steps_text: str,
        current_steps: List[ParsedStep],
    ) -> Optional[List[ParsedStep]]:
        """Use LLM to better parse steps."""
        if not self._llm:
            return None
        
        prompt = f"""Parse these bug reproduction steps into structured format.

Steps:
{steps_text}

For each step, identify:
- action: one of [goto, click, fill, press, wait, expect, select, hover, scroll]
- target: element description, URL, or selector
- value: input value if applicable

Return as a JSON array with objects having "action", "target", and "value" fields.
Only include steps that represent actual test actions.
"""
        
        try:
            result = await self._llm.call_tool(
                "llm_complete",
                {"messages": [{"role": "user", "content": prompt}]},
            )
            
            # Parse LLM response
            content = result.get("content", "")
            parsed = self._parse_llm_response(content)
            
            if parsed:
                logger.info("llm_enhancement_success", enhanced_count=len(parsed))
                return parsed
            
        except Exception as e:
            logger.warning("llm_enhancement_failed", error=str(e))
        
        return None
    
    def _parse_llm_response(self, content: str) -> Optional[List[ParsedStep]]:
        """Parse LLM response into steps."""
        import json
        
        # Try to extract JSON from response
        try:
            # Look for JSON array in response
            import re
            json_match = re.search(r'\[.*\]', content, re.DOTALL)
            if json_match:
                data = json.loads(json_match.group())
                
                steps = []
                for item in data:
                    if isinstance(item, dict):
                        action = item.get("action", "unknown")
                        try:
                            step_type = StepType(action)
                        except ValueError:
                            step_type = StepType.UNKNOWN
                        
                        steps.append(ParsedStep(
                            step_type=step_type,
                            target=item.get("target"),
                            value=item.get("value"),
                            raw_text=f"{action}: {item.get('target', '')}",
                            confidence=0.9,
                        ))
                
                return steps if steps else None
        except (json.JSONDecodeError, Exception):
            pass
        
        return None
    
    def _validate_script(self, script: str) -> List[str]:
        """
        Validate generated script.
        
        Args:
            script: Generated script content
        
        Returns:
            List of validation errors
        """
        errors = []
        
        # Check for required imports
        if "require('@playwright/test')" not in script and "from '@playwright/test'" not in script:
            errors.append("Missing Playwright import")
        
        # Check for test definition
        if "test(" not in script:
            errors.append("Missing test definition")
        
        # Check for async page
        if "async ({ page })" not in script and "async ({page})" not in script:
            errors.append("Missing async page parameter")
        
        # Check for balanced braces
        open_braces = script.count("{")
        close_braces = script.count("}")
        if open_braces != close_braces:
            errors.append(f"Unbalanced braces: {open_braces} open, {close_braces} close")
        
        # Check for balanced parentheses
        open_parens = script.count("(")
        close_parens = script.count(")")
        if open_parens != close_parens:
            errors.append(f"Unbalanced parentheses: {open_parens} open, {close_parens} close")
        
        # Check for TODO comments (unknown steps)
        todo_count = script.count("// TODO:")
        if todo_count > 0:
            errors.append(f"Script contains {todo_count} TODO comments (unknown steps)")
        
        return errors
    
    def set_template(self, template: str) -> None:
        """
        Set a custom template.
        
        Args:
            template: Template string with placeholders
        """
        self._custom_template = template
    
    def add_step_pattern(self, step_type: StepType, pattern: str) -> None:
        """
        Add a custom step pattern.
        
        Args:
            step_type: Step type
            pattern: Regex pattern
        """
        self._step_parser.add_pattern(step_type, pattern)
