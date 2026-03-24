# Task 10: Brain Layer (LLM Reasoning)

> **Objective**: Create the Brain Layer for AI-powered analysis and decision-making.
> **Dependencies**: Task 7 (mcp-llm-server), Task 8 (mcp-knowledge-server)
> **Project Folder**: `layer-brain/`
> **Estimated Time**: 50 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 7 (LLM MCP Server) completed and verified
- [ ] Task 8 (Knowledge MCP Server) completed and verified
- [ ] `layer-brain/` folder exists in workspace
- [ ] LLM provider configured (OpenAI/Anthropic/LM Studio)

### Sub-Tasks
- [ ] **10.1**: Create brain layer interface (`brain_layer.py`)
- [ ] **10.2**: Implement error analyzer (`error_analyzer.py`)
- [ ] **10.3**: Implement root cause analyzer (`root_cause_analyzer.py`)
- [ ] **10.4**: Implement fix generator (`fix_generator.py`)
- [ ] **10.5**: Create LLM prompt templates (`templates.py`)
- [ ] **10.6**: Add knowledge base consultation

### Verification
- [ ] Can analyze failure and determine error type
- [ ] Can generate fix suggestions with confidence scores
- [ ] Can consult knowledge base for past fixes
- [ ] LLM prompts produce consistent output format
- [ ] Reasoning chain is captured
- [ ] Unit tests pass

### Completion Checklist
- [ ] All analyzers implemented
- [ ] Fix generator working with LLM
- [ ] Prompt templates documented
- [ ] Tests written and passing
- [ ] README.md with usage examples

---

## 🎯 TASK DESCRIPTION

Create the Brain Layer that:
1. Analyzes failures using LLM
2. Generates fix suggestions
3. Prioritizes actions
4. Consults knowledge base for past fixes
5. Provides reasoning chain for decisions

---

## 📁 PROJECT STRUCTURE

```
layer-brain/
├── src/
│   └── layer_brain/
│       ├── __init__.py
│       ├── brain_layer.py
│       ├── analyzers/
│       │   ├── __init__.py
│       │   ├── error_analyzer.py
│       │   ├── selector_analyzer.py
│       │   └── root_cause_analyzer.py
│       ├── generators/
│       │   ├── __init__.py
│       │   ├── fix_generator.py
│       │   └── script_generator.py
│       └── prompts/
│           ├── __init__.py
│           └── templates.py
├── tests/
│   ├── __init__.py
│   ├── test_brain_layer.py
│   └── test_analyzers.py
├── config/
│   └── brain.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/brain.yaml`

```yaml
brain:
  llm:
    provider: "lm_studio"
    model: "local-model"
    temperature: 0.3
    max_tokens: 2048
  
  knowledge:
    consult_first: true
    min_confidence: 0.7
  
  analysis:
    include_stack_trace: true
    include_dom_context: true
    max_context_length: 8000
```

### `src/prompts/templates.py`

```python
"""
Prompt templates for Brain Layer.
"""

ERROR_ANALYSIS_PROMPT = """You are an expert test automation debugger.

Analyze this test failure and provide a structured analysis.

## Error Information
{error_info}

## Console Logs
{console_logs}

## Stack Trace
{stack_trace}

## DOM Context (if available)
{dom_context}

Provide your analysis in the following format:

### Root Cause
[Explain the root cause of the failure]

### Error Type
[One of: selector_not_found, assertion_failed, timeout, network_error, js_error, unknown]

### Suggested Fix
[Describe the recommended fix]

### Confidence
[High/Medium/Low]
"""

SELECTOR_HEALING_PROMPT = """You are an expert at CSS selectors and DOM analysis.

The following selector failed:
```
{failed_selector}
```

Error message:
{error_message}

Here is the current DOM structure:
```html
{dom_snippet}
```

Generate alternative selectors ranked by reliability.

Output as JSON array:
```json
[
  {{"selector": "...", "strategy": "data-testid", "confidence": 0.95}},
  {{"selector": "...", "strategy": "aria-label", "confidence": 0.85}},
  ...
]
```
"""

FIX_GENERATION_PROMPT = """You are an expert Playwright test developer.

Based on this analysis:
{analysis}

Original code:
```javascript
{original_code}
```

Generate the fixed code that resolves the issue.

Requirements:
1. Maintain the same test intent
2. Use reliable selectors
3. Add appropriate waits if needed
4. Include error handling

Output ONLY the fixed code, no explanations.
"""

SCRIPT_FROM_STEPS_PROMPT = """You are an expert Playwright test developer.

Convert these bug reproduction steps into a Playwright test script:

## Steps
{steps}

## Additional Context
{context}

Generate a complete, runnable Playwright test.

Requirements:
1. Use TypeScript/JavaScript
2. Include proper imports
3. Use page.locator() for elements
4. Add appropriate waits
5. Include assertions where applicable

Output ONLY the code, no explanations.
"""
```

### `src/analyzers/error_analyzer.py`

```python
"""
Error Analyzer.

Analyzes test failures using LLM.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import json
import re
import structlog

logger = structlog.get_logger()


@dataclass
class ErrorAnalysis:
    """Result of error analysis."""
    root_cause: str
    error_type: str
    suggested_fix: str
    confidence: str
    raw_response: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "root_cause": self.root_cause,
            "error_type": self.error_type,
            "suggested_fix": self.suggested_fix,
            "confidence": self.confidence,
        }


class ErrorAnalyzer:
    """
    Analyzes errors using LLM.
    
    Uses structured prompts to get actionable analysis.
    """
    
    def __init__(self, llm_client):
        """
        Initialize analyzer.
        
        Args:
            llm_client: LLM MCP client or provider
        """
        self._llm = llm_client
    
    async def analyze(
        self,
        error_info: str,
        console_logs: Optional[str] = None,
        stack_trace: Optional[str] = None,
        dom_context: Optional[str] = None,
    ) -> ErrorAnalysis:
        """
        Analyze an error.
        
        Args:
            error_info: Error message and details
            console_logs: Relevant console logs
            stack_trace: Full stack trace
            dom_context: DOM snippet around failure
        
        Returns:
            Structured error analysis
        """
        from ..prompts.templates import ERROR_ANALYSIS_PROMPT
        
        prompt = ERROR_ANALYSIS_PROMPT.format(
            error_info=error_info,
            console_logs=console_logs or "No console logs captured",
            stack_trace=stack_trace or "No stack trace available",
            dom_context=dom_context or "No DOM context available",
        )
        
        response = await self._llm.complete([
            {"role": "user", "content": prompt}
        ])
        
        return self._parse_analysis(response.content)
    
    def _parse_analysis(self, response: str) -> ErrorAnalysis:
        """Parse LLM response into structured analysis."""
        # Extract sections using regex
        root_cause = self._extract_section(response, "Root Cause")
        error_type = self._extract_section(response, "Error Type")
        suggested_fix = self._extract_section(response, "Suggested Fix")
        confidence = self._extract_section(response, "Confidence")
        
        return ErrorAnalysis(
            root_cause=root_cause,
            error_type=self._normalize_error_type(error_type),
            suggested_fix=suggested_fix,
            confidence=confidence.lower() if confidence else "medium",
            raw_response=response,
        )
    
    def _extract_section(self, text: str, section_name: str) -> str:
        """Extract a section from the response."""
        pattern = rf"###\s*{section_name}\s*\n(.*?)(?=###|\Z)"
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        return match.group(1).strip() if match else ""
    
    def _normalize_error_type(self, error_type: str) -> str:
        """Normalize error type to known values."""
        error_type = error_type.lower()
        known_types = [
            "selector_not_found",
            "assertion_failed",
            "timeout",
            "network_error",
            "js_error",
        ]
        
        for known in known_types:
            if known.replace("_", " ") in error_type or known in error_type:
                return known
        
        return "unknown"
```

### `src/analyzers/selector_analyzer.py`

```python
"""
Selector Analyzer.

Analyzes and heals selectors using LLM and DOM context.
"""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import json
import structlog

logger = structlog.get_logger()


@dataclass
class SelectorAlternative:
    """An alternative selector suggestion."""
    selector: str
    strategy: str
    confidence: float
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "selector": self.selector,
            "strategy": self.strategy,
            "confidence": self.confidence,
        }


class SelectorAnalyzer:
    """
    Analyzes selectors and generates alternatives.
    
    Uses LLM + DOM analysis for intelligent healing.
    """
    
    def __init__(self, llm_client):
        self._llm = llm_client
    
    async def analyze_failure(
        self,
        failed_selector: str,
        error_message: str,
        dom_snippet: str,
    ) -> List[SelectorAlternative]:
        """
        Analyze a selector failure and generate alternatives.
        
        Args:
            failed_selector: The selector that failed
            error_message: Error message from failure
            dom_snippet: DOM HTML around the target element
        
        Returns:
            List of alternative selectors, ranked by confidence
        """
        from ..prompts.templates import SELECTOR_HEALING_PROMPT
        
        prompt = SELECTOR_HEALING_PROMPT.format(
            failed_selector=failed_selector,
            error_message=error_message,
            dom_snippet=dom_snippet[:4000],  # Limit DOM size
        )
        
        response = await self._llm.complete([
            {"role": "user", "content": prompt}
        ])
        
        return self._parse_alternatives(response.content)
    
    def _parse_alternatives(self, response: str) -> List[SelectorAlternative]:
        """Parse LLM response into selector alternatives."""
        try:
            # Extract JSON from response
            import re
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                alternatives = json.loads(json_match.group())
                return [
                    SelectorAlternative(
                        selector=alt["selector"],
                        strategy=alt.get("strategy", "unknown"),
                        confidence=alt.get("confidence", 0.5),
                    )
                    for alt in alternatives
                ]
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse selector alternatives: {e}")
        
        return []
    
    def rank_by_reliability(
        self,
        alternatives: List[SelectorAlternative],
    ) -> List[SelectorAlternative]:
        """Rank alternatives by reliability."""
        # Strategy priority
        strategy_priority = {
            "data-testid": 1.0,
            "aria-label": 0.9,
            "id": 0.85,
            "name": 0.8,
            "class": 0.6,
            "xpath": 0.5,
            "text": 0.4,
        }
        
        def score(alt: SelectorAlternative) -> float:
            strategy_score = strategy_priority.get(alt.strategy, 0.3)
            return alt.confidence * strategy_score
        
        return sorted(alternatives, key=score, reverse=True)
```

### `src/generators/fix_generator.py`

```python
"""
Fix Generator.

Generates code fixes based on analysis.
"""

from dataclasses import dataclass
from typing import Any, Dict, Optional
import structlog

from ..analyzers.error_analyzer import ErrorAnalysis

logger = structlog.get_logger()


@dataclass
class FixResult:
    """Generated fix result."""
    original_code: str
    fixed_code: str
    fix_type: str
    explanation: str
    confidence: float


class FixGenerator:
    """
    Generates code fixes using LLM.
    """
    
    def __init__(self, llm_client):
        self._llm = llm_client
    
    async def generate_fix(
        self,
        analysis: ErrorAnalysis,
        original_code: str,
        context: Optional[str] = None,
    ) -> FixResult:
        """
        Generate a fix based on error analysis.
        
        Args:
            analysis: Error analysis result
            original_code: Original code that failed
            context: Additional context
        
        Returns:
            Generated fix
        """
        from ..prompts.templates import FIX_GENERATION_PROMPT
        
        prompt = FIX_GENERATION_PROMPT.format(
            analysis=analysis.to_dict(),
            original_code=original_code,
        )
        
        response = await self._llm.complete([
            {"role": "user", "content": prompt}
        ])
        
        fixed_code = self._extract_code(response.content)
        
        return FixResult(
            original_code=original_code,
            fixed_code=fixed_code,
            fix_type=analysis.error_type,
            explanation=analysis.suggested_fix,
            confidence=self._confidence_score(analysis.confidence),
        )
    
    def _extract_code(self, response: str) -> str:
        """Extract code from LLM response."""
        import re
        
        # Try to extract code block
        code_match = re.search(r'```(?:javascript|typescript)?\n(.*?)```', response, re.DOTALL)
        if code_match:
            return code_match.group(1).strip()
        
        # Return as-is if no code block
        return response.strip()
    
    def _confidence_score(self, confidence: str) -> float:
        """Convert confidence string to score."""
        mapping = {
            "high": 0.9,
            "medium": 0.7,
            "low": 0.4,
        }
        return mapping.get(confidence, 0.5)
```

### `src/brain_layer.py`

```python
"""
Brain Layer.

Central reasoning and decision-making component.
"""

from typing import Any, Dict, List, Optional
import structlog

from .analyzers.error_analyzer import ErrorAnalyzer, ErrorAnalysis
from .analyzers.selector_analyzer import SelectorAnalyzer, SelectorAlternative
from .generators.fix_generator import FixGenerator, FixResult

logger = structlog.get_logger()


class BrainLayer:
    """
    Brain Layer - AI reasoning component.
    
    Coordinates:
    - Error analysis
    - Selector healing
    - Fix generation
    - Knowledge base consultation
    
    Usage:
        brain = BrainLayer(llm_client, knowledge_client)
        analysis = await brain.analyze_failure(error_info, context)
        fix = await brain.generate_fix(analysis, original_code)
    """
    
    def __init__(
        self,
        llm_client,
        knowledge_client=None,
        config: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize Brain Layer.
        
        Args:
            llm_client: LLM provider or MCP client
            knowledge_client: Knowledge base MCP client
            config: Configuration options
        """
        self._llm = llm_client
        self._knowledge = knowledge_client
        self._config = config or {}
        
        # Initialize components
        self._error_analyzer = ErrorAnalyzer(llm_client)
        self._selector_analyzer = SelectorAnalyzer(llm_client)
        self._fix_generator = FixGenerator(llm_client)
    
    async def analyze_failure(
        self,
        error_info: str,
        console_logs: Optional[str] = None,
        stack_trace: Optional[str] = None,
        dom_context: Optional[str] = None,
    ) -> ErrorAnalysis:
        """
        Analyze a test failure.
        
        First consults knowledge base, then uses LLM if needed.
        """
        # Check knowledge base first
        if self._knowledge and self._config.get("knowledge", {}).get("consult_first", True):
            known_fix = await self._check_knowledge_base(error_info)
            if known_fix:
                logger.info(f"Found known fix with confidence {known_fix['confidence']}")
                if known_fix["confidence"] >= self._config.get("knowledge", {}).get("min_confidence", 0.7):
                    return ErrorAnalysis(
                        root_cause="Known issue from knowledge base",
                        error_type=known_fix.get("fix_type", "unknown"),
                        suggested_fix=str(known_fix.get("fix_content", {})),
                        confidence="high",
                        raw_response="From knowledge base",
                    )
        
        # Use LLM analysis
        return await self._error_analyzer.analyze(
            error_info=error_info,
            console_logs=console_logs,
            stack_trace=stack_trace,
            dom_context=dom_context,
        )
    
    async def _check_knowledge_base(self, error_signature: str) -> Optional[Dict[str, Any]]:
        """Check knowledge base for known fixes."""
        if not self._knowledge:
            return None
        
        try:
            result = await self._knowledge.call_tool("kb_suggest_fix", {
                "error_signature": error_signature,
            })
            if result.get("found"):
                return result
        except Exception as e:
            logger.error(f"Knowledge base check failed: {e}")
        
        return None
    
    async def heal_selector(
        self,
        failed_selector: str,
        error_message: str,
        dom_snippet: str,
    ) -> List[SelectorAlternative]:
        """
        Generate alternative selectors for a failed selector.
        
        Returns ranked list of alternatives.
        """
        # Check knowledge base for known selector fixes
        if self._knowledge:
            try:
                result = await self._knowledge.call_tool("kb_suggest_fix", {
                    "selector": failed_selector,
                })
                if result.get("found") and result.get("confidence", 0) >= 0.8:
                    fixed_selector = result.get("fix_content", {}).get("fixed_selector")
                    if fixed_selector:
                        return [SelectorAlternative(
                            selector=fixed_selector,
                            strategy="knowledge_base",
                            confidence=result["confidence"],
                        )]
            except Exception as e:
                logger.error(f"Knowledge base selector check failed: {e}")
        
        # Use LLM to generate alternatives
        alternatives = await self._selector_analyzer.analyze_failure(
            failed_selector=failed_selector,
            error_message=error_message,
            dom_snippet=dom_snippet,
        )
        
        return self._selector_analyzer.rank_by_reliability(alternatives)
    
    async def generate_fix(
        self,
        analysis: ErrorAnalysis,
        original_code: str,
        context: Optional[str] = None,
    ) -> FixResult:
        """
        Generate a code fix based on analysis.
        """
        return await self._fix_generator.generate_fix(
            analysis=analysis,
            original_code=original_code,
            context=context,
        )
    
    async def record_successful_fix(
        self,
        error_signature: str,
        original_selector: Optional[str],
        fixed_selector: Optional[str],
        fix_type: str,
        fix_content: Dict[str, Any],
    ):
        """Record a successful fix to knowledge base."""
        if not self._knowledge:
            return
        
        try:
            await self._knowledge.call_tool("kb_record_fix", {
                "error_signature": error_signature,
                "original_selector": original_selector,
                "fixed_selector": fixed_selector,
                "fix_type": fix_type,
                "fix_content": fix_content,
            })
            logger.info(f"Recorded fix for: {error_signature[:50]}...")
        except Exception as e:
            logger.error(f"Failed to record fix: {e}")
    
    def get_reasoning_chain(self, analysis: ErrorAnalysis) -> Dict[str, Any]:
        """
        Get the reasoning chain for an analysis.
        
        Useful for debugging and transparency.
        """
        return {
            "steps": [
                {"step": 1, "action": "Parse error", "result": "Extracted error info"},
                {"step": 2, "action": "Check knowledge base", "result": "No match / Match found"},
                {"step": 3, "action": "LLM analysis", "result": analysis.root_cause},
                {"step": 4, "action": "Determine fix", "result": analysis.suggested_fix},
            ],
            "confidence": analysis.confidence,
            "error_type": analysis.error_type,
        }
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `config/brain.yaml` created
- [ ] `src/prompts/templates.py` with all prompts
- [ ] `src/analyzers/error_analyzer.py` implemented
- [ ] `src/analyzers/selector_analyzer.py` implemented
- [ ] `src/generators/fix_generator.py` implemented
- [ ] `src/brain_layer.py` integration
- [ ] Tests passing
- [ ] LLM integration verified

---

## 🔍 VERIFICATION

```bash
cd brain-layer
pip install -e .
pytest tests/ -v
python -c "from brain_layer import BrainLayer; print('OK')"
```

---

**Next Task**: `task_11_action_layer.md`
