# Task 13: Script Generator (JIRA to Playwright)

> **Objective**: Create the Script Generator that converts bug reports to Playwright tests.
> **Dependencies**: Task 3 (JIRA MCP), Task 7 (LLM MCP)
> **Project Folder**: `script-generator/`
> **Estimated Time**: 45 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 3 (JIRA MCP Server) completed and verified
- [ ] Task 7 (LLM MCP Server) completed and verified
- [ ] `script-generator/` folder exists in workspace
- [ ] Understand JIRA issue field structure

### Sub-Tasks
- [ ] **13.1**: Create generator orchestrator (`generator.py`)
- [ ] **13.2**: Implement JIRA parser (`jira_parser.py`)
- [ ] **13.3**: Implement step parser with StepType enum (`step_parser.py`)
- [ ] **13.4**: Implement Playwright builder (`playwright_builder.py`)
- [ ] **13.5**: Create test templates (`templates/test_template.js`)
- [ ] **13.6**: Add script validation

### Verification
- [ ] Can fetch bug report from JIRA
- [ ] Steps to reproduce are correctly parsed
- [ ] StepTypes identified: GOTO, CLICK, FILL, PRESS, EXPECT, WAIT
- [ ] Generated Playwright script is syntactically valid
- [ ] Generated script saved to filesystem
- [ ] Unit tests pass

### Completion Checklist
- [ ] All parser components implemented
- [ ] Template system working
- [ ] Script validation integrated
- [ ] Tests written and passing
- [ ] README.md with usage examples

---

## 🎯 TASK DESCRIPTION

Create the Script Generator that:
1. Fetches bug reports from JIRA
2. Parses reproduction steps
3. Generates Playwright test scripts
4. Validates generated scripts
5. Saves scripts to filesystem

---

## 📁 PROJECT STRUCTURE

```
script-generator/
├── src/
│   └── script_generator/
│       ├── __init__.py
│       ├── generator.py
│       ├── jira_parser.py
│       ├── step_parser.py
│       └── playwright_builder.py
├── templates/
│   └── test_template.js
├── tests/
│   ├── __init__.py
│   └── test_generator.py
├── config/
│   └── generator.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/generator.yaml`

```yaml
generator:
  jira:
    step_fields:
      - "Steps to Reproduce"
      - "Reproduction Steps"
      - "description"
    
    expected_behavior_fields:
      - "Expected Result"
      - "Expected Behavior"
  
  output:
    directory: "./generated-tests"
    filename_pattern: "test_{issue_key}.spec.js"
  
  validation:
    check_syntax: true
    check_selectors: false
```

### `templates/test_template.js`

```javascript
// Auto-generated test for {{ISSUE_KEY}}
// Generated: {{TIMESTAMP}}

const { test, expect } = require('@playwright/test');

test('{{TEST_NAME}}', async ({ page }) => {
{{STEPS}}
});
```

### `src/step_parser.py`

```python
"""
Step Parser.

Parses reproduction steps from text.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
from enum import Enum
import re
import structlog

logger = structlog.get_logger()


class StepType(str, Enum):
    """Types of test steps."""
    GOTO = "goto"
    CLICK = "click"
    FILL = "fill"
    PRESS = "press"
    WAIT = "wait"
    EXPECT = "expect"
    SELECT = "select"
    HOVER = "hover"
    SCROLL = "scroll"
    UNKNOWN = "unknown"


@dataclass
class ParsedStep:
    """A parsed step."""
    step_type: StepType
    target: Optional[str]
    value: Optional[str]
    raw_text: str
    confidence: float = 0.8
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "type": self.step_type.value,
            "target": self.target,
            "value": self.value,
            "raw": self.raw_text,
        }


class StepParser:
    """
    Parses reproduction steps into structured format.
    
    Recognizes patterns like:
    - "Go to https://..."
    - "Click on 'Login' button"
    - "Enter 'user@email.com' in the email field"
    - "Press Enter"
    """
    
    PATTERNS = {
        StepType.GOTO: [
            r"(?:go to|navigate to|open|visit)\s+['\"]?([^'\"]+)['\"]?",
            r"url[:\s]+['\"]?([^'\"]+)['\"]?",
        ],
        StepType.CLICK: [
            r"click\s+(?:on\s+)?['\"]?([^'\"]+)['\"]?(?:\s+button|\s+link)?",
            r"(?:press|tap)\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?(?:\s+button)?",
        ],
        StepType.FILL: [
            r"(?:enter|type|input)\s+['\"]?([^'\"]+)['\"]?\s+(?:in|into)\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?",
            r"fill\s+['\"]?([^'\"]+)['\"]?\s+with\s+['\"]?([^'\"]+)['\"]?",
        ],
        StepType.PRESS: [
            r"press\s+(?:the\s+)?(?:key\s+)?['\"]?(\w+)['\"]?(?:\s+key)?$",
        ],
        StepType.WAIT: [
            r"wait\s+(?:for\s+)?(\d+)\s*(?:seconds?|ms|milliseconds?)?",
            r"wait\s+(?:for\s+)?['\"]?([^'\"]+)['\"]?\s+(?:to\s+)?(?:appear|load|visible)",
        ],
        StepType.EXPECT: [
            r"(?:verify|check|expect|assert)\s+(?:that\s+)?['\"]?([^'\"]+)['\"]?(?:\s+is\s+|\s+appears|\s+displays|\s+shows)",
            r"(?:should\s+)?(?:see|display)\s+['\"]?([^'\"]+)['\"]?",
        ],
        StepType.SELECT: [
            r"select\s+['\"]?([^'\"]+)['\"]?\s+from\s+(?:the\s+)?['\"]?([^'\"]+)['\"]?",
        ],
        StepType.HOVER: [
            r"hover\s+(?:over\s+)?['\"]?([^'\"]+)['\"]?",
        ],
    }
    
    def parse(self, text: str) -> List[ParsedStep]:
        """
        Parse text into steps.
        
        Args:
            text: Raw text with steps
        
        Returns:
            List of parsed steps
        """
        steps = []
        
        # Split into lines
        lines = self._extract_lines(text)
        
        for line in lines:
            step = self._parse_line(line)
            if step:
                steps.append(step)
        
        logger.info(f"Parsed {len(steps)} steps from text")
        return steps
    
    def _extract_lines(self, text: str) -> List[str]:
        """Extract step lines from text."""
        lines = []
        
        # Split by newlines
        for line in text.split("\n"):
            line = line.strip()
            
            # Skip empty lines
            if not line:
                continue
            
            # Remove numbered prefixes (1., 2., -, *, etc.)
            line = re.sub(r"^[\d\.\-\*\•]+\s*", "", line)
            
            if line:
                lines.append(line)
        
        return lines
    
    def _parse_line(self, line: str) -> Optional[ParsedStep]:
        """Parse a single line into a step."""
        line_lower = line.lower()
        
        for step_type, patterns in self.PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, line_lower)
                if match:
                    groups = match.groups()
                    
                    # Handle different group structures
                    if step_type == StepType.FILL and len(groups) >= 2:
                        return ParsedStep(
                            step_type=step_type,
                            target=groups[1],  # field name
                            value=groups[0],   # value to enter
                            raw_text=line,
                        )
                    else:
                        return ParsedStep(
                            step_type=step_type,
                            target=groups[0] if groups else None,
                            value=groups[1] if len(groups) > 1 else None,
                            raw_text=line,
                        )
        
        # Unknown step type
        return ParsedStep(
            step_type=StepType.UNKNOWN,
            target=None,
            value=line,
            raw_text=line,
            confidence=0.3,
        )
```

### `src/playwright_builder.py`

```python
"""
Playwright Builder.

Builds Playwright code from parsed steps.
"""

from typing import Any, Dict, List
from .step_parser import ParsedStep, StepType
import structlog

logger = structlog.get_logger()


class PlaywrightBuilder:
    """
    Builds Playwright code from parsed steps.
    
    Generates:
    - page.goto()
    - page.click()
    - page.fill()
    - page.keyboard.press()
    - expect() assertions
    """
    
    def __init__(self, indent: str = "  "):
        self._indent = indent
    
    def build_steps(self, steps: List[ParsedStep]) -> str:
        """
        Build Playwright code from steps.
        
        Args:
            steps: List of parsed steps
        
        Returns:
            Playwright code as string
        """
        code_lines = []
        
        for step in steps:
            code = self._build_step(step)
            if code:
                code_lines.append(f"{self._indent}{code}")
        
        return "\n".join(code_lines)
    
    def _build_step(self, step: ParsedStep) -> str:
        """Build code for a single step."""
        handlers = {
            StepType.GOTO: self._build_goto,
            StepType.CLICK: self._build_click,
            StepType.FILL: self._build_fill,
            StepType.PRESS: self._build_press,
            StepType.WAIT: self._build_wait,
            StepType.EXPECT: self._build_expect,
            StepType.SELECT: self._build_select,
            StepType.HOVER: self._build_hover,
            StepType.UNKNOWN: self._build_comment,
        }
        
        handler = handlers.get(step.step_type, self._build_comment)
        return handler(step)
    
    def _build_goto(self, step: ParsedStep) -> str:
        url = step.target or ""
        if not url.startswith("http"):
            url = f"https://{url}"
        return f"await page.goto('{url}');"
    
    def _build_click(self, step: ParsedStep) -> str:
        target = step.target or ""
        selector = self._infer_selector(target)
        return f"await page.click('{selector}');"
    
    def _build_fill(self, step: ParsedStep) -> str:
        target = step.target or ""
        value = step.value or ""
        selector = self._infer_selector(target)
        return f"await page.fill('{selector}', '{value}');"
    
    def _build_press(self, step: ParsedStep) -> str:
        key = step.target or "Enter"
        key = key.capitalize()
        return f"await page.keyboard.press('{key}');"
    
    def _build_wait(self, step: ParsedStep) -> str:
        target = step.target or ""
        
        # Check if it's a numeric wait
        if target.isdigit():
            ms = int(target) * 1000  # Assume seconds
            return f"await page.waitForTimeout({ms});"
        
        # Wait for selector
        selector = self._infer_selector(target)
        return f"await page.waitForSelector('{selector}');"
    
    def _build_expect(self, step: ParsedStep) -> str:
        target = step.target or ""
        selector = self._infer_selector(target)
        return f"await expect(page.locator('{selector}')).toBeVisible();"
    
    def _build_select(self, step: ParsedStep) -> str:
        target = step.target or ""
        value = step.value or ""
        selector = self._infer_selector(value)
        return f"await page.selectOption('{selector}', '{target}');"
    
    def _build_hover(self, step: ParsedStep) -> str:
        target = step.target or ""
        selector = self._infer_selector(target)
        return f"await page.hover('{selector}');"
    
    def _build_comment(self, step: ParsedStep) -> str:
        return f"// TODO: {step.raw_text}"
    
    def _infer_selector(self, text: str) -> str:
        """Infer a selector from descriptive text."""
        text = text.lower().strip()
        
        # Common patterns
        patterns = {
            "login": "button:has-text('Login')",
            "submit": "button[type='submit']",
            "email": "input[type='email'], input[name='email']",
            "password": "input[type='password']",
            "username": "input[name='username']",
            "search": "input[type='search'], input[name='search']",
        }
        
        for key, selector in patterns.items():
            if key in text:
                return selector
        
        # Return text-based selector
        return f"text={text}"
```

### `src/generator.py`

```python
"""
Script Generator.

Main component for generating Playwright scripts.
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional
import structlog

from .jira_parser import JiraParser
from .step_parser import StepParser
from .playwright_builder import PlaywrightBuilder

logger = structlog.get_logger()


class ScriptGenerator:
    """
    Generates Playwright test scripts from bug reports.
    
    Workflow:
    1. Fetch bug from JIRA (or use provided data)
    2. Parse reproduction steps
    3. Build Playwright code
    4. Generate test file
    
    Usage:
        generator = ScriptGenerator(jira_client, llm_client)
        script = await generator.generate_from_jira("BUG-123")
        await generator.save_script(script, "BUG-123")
    """
    
    TEMPLATE = '''// Auto-generated test for {issue_key}
// Generated: {timestamp}
// Source: {source}

const {{ test, expect }} = require('@playwright/test');

test('{test_name}', async ({{ page }}) => {{
{steps}
}});
'''
    
    def __init__(
        self,
        jira_client=None,
        llm_client=None,
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize script generator.
        
        Args:
            jira_client: JIRA MCP client (optional)
            llm_client: LLM MCP client for enhanced parsing (optional)
            config: Configuration options
        """
        self._jira = jira_client
        self._llm = llm_client
        self._config = config or {}
        
        self._step_parser = StepParser()
        self._builder = PlaywrightBuilder()
        self._jira_parser = JiraParser()
    
    async def generate_from_jira(self, issue_key: str) -> str:
        """
        Generate script from JIRA issue.
        
        Args:
            issue_key: JIRA issue key (e.g., "BUG-123")
        
        Returns:
            Generated Playwright script
        """
        if not self._jira:
            raise ValueError("JIRA client not configured")
        
        # Fetch issue
        issue = await self._jira.call_tool("jira_get_issue", {"issue_key": issue_key})
        
        # Extract steps
        steps_text = self._jira_parser.extract_steps(issue)
        
        # Generate script
        return await self.generate_from_steps(
            steps_text=steps_text,
            issue_key=issue_key,
            source="JIRA",
        )
    
    async def generate_from_steps(
        self,
        steps_text: str,
        issue_key: str = "UNKNOWN",
        source: str = "manual",
    ) -> str:
        """
        Generate script from steps text.
        
        Args:
            steps_text: Raw reproduction steps
            issue_key: Issue identifier
            source: Source of the steps
        
        Returns:
            Generated Playwright script
        """
        # Parse steps
        parsed_steps = self._step_parser.parse(steps_text)
        
        # Optionally enhance with LLM
        if self._llm and self._has_unknown_steps(parsed_steps):
            parsed_steps = await self._enhance_with_llm(steps_text)
        
        # Build Playwright code
        steps_code = self._builder.build_steps(parsed_steps)
        
        # Generate full script
        script = self.TEMPLATE.format(
            issue_key=issue_key,
            timestamp=datetime.utcnow().isoformat(),
            source=source,
            test_name=f"Reproduce {issue_key}",
            steps=steps_code,
        )
        
        logger.info(f"Generated script for {issue_key}")
        return script
    
    async def generate_from_json(self, bug_data: Dict[str, Any]) -> str:
        """
        Generate script from JSON bug data.
        
        Args:
            bug_data: Bug data with steps
        
        Returns:
            Generated Playwright script
        """
        steps_text = "\n".join(bug_data.get("steps", []))
        return await self.generate_from_steps(
            steps_text=steps_text,
            issue_key=bug_data.get("id", "UNKNOWN"),
            source="JSON",
        )
    
    async def save_script(
        self,
        script: str,
        issue_key: str,
        output_dir: Optional[str] = None,
    ) -> str:
        """
        Save script to file.
        
        Args:
            script: Generated script content
            issue_key: Issue key for filename
            output_dir: Output directory (optional)
        
        Returns:
            Path to saved file
        """
        output_dir = output_dir or self._config.get("output", {}).get(
            "directory", "./generated-tests"
        )
        
        path = Path(output_dir)
        path.mkdir(parents=True, exist_ok=True)
        
        filename = f"test_{issue_key.replace('-', '_').lower()}.spec.js"
        file_path = path / filename
        
        file_path.write_text(script)
        logger.info(f"Saved script: {file_path}")
        
        return str(file_path)
    
    def _has_unknown_steps(self, steps) -> bool:
        """Check if there are unknown steps."""
        from .step_parser import StepType
        return any(s.step_type == StepType.UNKNOWN for s in steps)
    
    async def _enhance_with_llm(self, steps_text: str):
        """Use LLM to better parse steps."""
        prompt = f"""Parse these bug reproduction steps into structured format.
        
Steps:
{steps_text}

For each step, identify:
- action: goto, click, fill, press, wait, expect
- target: element description or URL
- value: input value if applicable

Return as JSON array.
"""
        
        result = await self._llm.call_tool("llm_complete", {
            "messages": [{"role": "user", "content": prompt}]
        })
        
        # Parse LLM response into steps
        # (simplified - would need proper JSON parsing)
        return self._step_parser.parse(steps_text)
```

### `src/jira_parser.py`

```python
"""
JIRA Parser.

Extracts reproduction steps from JIRA issues.
"""

from typing import Any, Dict, List, Optional
import re
import structlog

logger = structlog.get_logger()


class JiraParser:
    """
    Parses JIRA issues to extract reproduction steps.
    """
    
    STEP_FIELDS = [
        "Steps to Reproduce",
        "Reproduction Steps",
        "STR",
        "Repro Steps",
    ]
    
    def extract_steps(self, issue: Dict[str, Any]) -> str:
        """
        Extract reproduction steps from JIRA issue.
        
        Args:
            issue: JIRA issue data
        
        Returns:
            Steps as text
        """
        fields = issue.get("fields", {})
        
        # Check custom fields first
        for field_name in self.STEP_FIELDS:
            value = self._find_field(fields, field_name)
            if value:
                return value
        
        # Fall back to description
        description = fields.get("description", "")
        steps = self._extract_from_description(description)
        
        return steps or description
    
    def _find_field(self, fields: Dict[str, Any], name: str) -> Optional[str]:
        """Find a field by name (handles custom fields)."""
        # Check direct match
        if name in fields:
            return fields[name]
        
        # Check custom fields
        for key, value in fields.items():
            if key.startswith("customfield_"):
                # Check if the value contains our field name
                if isinstance(value, str) and value:
                    return value
        
        return None
    
    def _extract_from_description(self, description: str) -> str:
        """Extract steps section from description."""
        # Look for common section headers
        patterns = [
            r"(?:Steps to Reproduce|STR|Reproduction Steps)[:\s]*\n(.*?)(?:\n\n|\n[A-Z]|\Z)",
            r"(?:How to reproduce|To reproduce)[:\s]*\n(.*?)(?:\n\n|\n[A-Z]|\Z)",
        ]
        
        for pattern in patterns:
            match = re.search(pattern, description, re.DOTALL | re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return ""
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `config/generator.yaml` created
- [ ] `src/step_parser.py` with step patterns
- [ ] `src/playwright_builder.py` with code generation
- [ ] `src/jira_parser.py` with field extraction
- [ ] `src/generator.py` integration
- [ ] Tests passing
- [ ] Can generate scripts from steps

---

## 🔍 VERIFICATION

```bash
cd script-generator
pip install -e .
pytest tests/ -v
python -c "from script_generator import ScriptGenerator; print('OK')"
```

---

**Next Task**: `task_14_workflow_orchestrator.md`
