# Task 16: Reflex Layer Implementation

> **Project**: `layer-reflex/`
> **Purpose**: Fast pattern-based responses without LLM inference
> **Dependencies**: Task 1 (Config), Task 8 (Knowledge Base)
> **Estimated Time**: 40 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 1 (Shared Config) completed
- [ ] Task 8 (Knowledge Base MCP) completed
- [ ] `layer-reflex/` folder exists

### Sub-Tasks
- [ ] **16.1**: Create reflex rule engine with pattern matching
- [ ] **16.2**: Implement immediate response generation
- [ ] **16.3**: Add rule loading from config/knowledge base
- [ ] **16.4**: Create rule priority system

### Verification
- [ ] Reflexes trigger on known error patterns
- [ ] Can load rules from YAML/JSON config
- [ ] Priority ranking works correctly
- [ ] Fast response time (<10ms for pattern match)

---

## 🎯 OBJECTIVE

Implement a fast pattern-based response system that provides immediate fixes for known patterns without requiring LLM inference. This layer handles:
- Common timeout issues
- Known selector patterns
- Retry strategies
- Network error patterns

---

## 📁 FILE STRUCTURE

```
layer-reflex/
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── layer_reflex/
│       ├── __init__.py
│       ├── reflex_layer.py      # Main reflex layer
│       ├── rule_engine.py       # Pattern matching engine
│       ├── rules/
│       │   ├── __init__.py
│       │   ├── timeout_rules.py
│       │   ├── selector_rules.py
│       │   ├── network_rules.py
│       │   └── assertion_rules.py
│       └── config/
│           └── default_rules.yaml
└── tests/
    ├── __init__.py
    └── test_reflex_layer.py
```

---

## 🔧 IMPLEMENTATION

### 16.1 Reflex Layer (src/layer_reflex/reflex_layer.py)

```python
"""Reflex Layer - Fast pattern-based responses."""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import re
import logging
import yaml
from pathlib import Path

logger = logging.getLogger(__name__)


class ReflexTrigger(Enum):
    """Types of reflex triggers."""
    TIMEOUT = "timeout"
    ELEMENT_NOT_FOUND = "element_not_found"
    NETWORK_ERROR = "network_error"
    ASSERTION_FAILED = "assertion_failed"
    SCRIPT_ERROR = "script_error"
    ELEMENT_NOT_INTERACTABLE = "element_not_interactable"


@dataclass
class ReflexRule:
    """A reflex rule with pattern and response."""
    trigger: ReflexTrigger
    pattern: str  # Regex pattern
    response: Dict[str, Any]  # Pre-defined fix
    confidence: float
    description: str
    priority: int = 0  # Lower = higher priority


@dataclass
class ReflexResult:
    """Result of a reflex check."""
    matched: bool
    rule: Optional[ReflexRule] = None
    fix: Optional[Dict[str, Any]] = None
    confidence: float = 0.0


class ReflexLayer:
    """
    Fast pattern-based response system.
    
    Provides immediate fixes for known patterns without
    requiring LLM inference. Used for:
    - Common timeout issues
    - Known selector patterns
    - Retry strategies
    """
    
    def __init__(self, rules_path: Optional[str] = None):
        self.rules: List[ReflexRule] = []
        self._load_default_rules()
        if rules_path:
            self._load_rules_from_file(rules_path)
    
    def _load_default_rules(self):
        """Load default reflex rules."""
        # Timeout patterns
        self.add_rule(ReflexRule(
            trigger=ReflexTrigger.TIMEOUT,
            pattern=r"Timeout \d+ms exceeded",
            response={
                "fix_type": "wait_add",
                "wait_ms": 5000,
                "retry": True
            },
            confidence=0.9,
            description="Add explicit wait for timeout",
            priority=1
        ))
        
        self.add_rule(ReflexRule(
            trigger=ReflexTrigger.TIMEOUT,
            pattern=r"waiting for selector.*timeout",
            response={
                "fix_type": "selector_wait",
                "strategy": "wait_for_selector",
                "timeout": 10000
            },
            confidence=0.85,
            description="Wait for selector with extended timeout",
            priority=2
        ))
        
        # Element not found patterns
        self.add_rule(ReflexRule(
            trigger=ReflexTrigger.ELEMENT_NOT_FOUND,
            pattern=r"No element.*matches.*selector",
            response={
                "fix_type": "selector_heal",
                "strategy": "find_alternatives"
            },
            confidence=0.8,
            description="Selector needs healing",
            priority=3
        ))
        
        self.add_rule(ReflexRule(
            trigger=ReflexTrigger.ELEMENT_NOT_INTERACTABLE,
            pattern=r"Element is not visible",
            response={
                "fix_type": "scroll_into_view",
                "wait_for_visible": True
            },
            confidence=0.9,
            description="Scroll element into view",
            priority=2
        ))
        
        # Network error patterns
        self.add_rule(ReflexRule(
            trigger=ReflexTrigger.NETWORK_ERROR,
            pattern=r"net::ERR_CONNECTION_REFUSED",
            response={
                "fix_type": "retry",
                "max_retries": 3,
                "delay_ms": 2000
            },
            confidence=0.95,
            description="Retry on connection refused",
            priority=1
        ))
        
        self.add_rule(ReflexRule(
            trigger=ReflexTrigger.NETWORK_ERROR,
            pattern=r"504|502|503",
            response={
                "fix_type": "retry",
                "max_retries": 5,
                "delay_ms": 5000,
                "backoff": "exponential"
            },
            confidence=0.9,
            description="Retry on server error with backoff",
            priority=2
        ))
        
        # Assertion patterns
        self.add_rule(ReflexRule(
            trigger=ReflexTrigger.ASSERTION_FAILED,
            pattern=r"Expected.*to (have|be|contain)",
            response={
                "fix_type": "soft_assertion",
                "screenshot": True,
                "continue_on_fail": False
            },
            confidence=0.7,
            description="Assertion failure - capture state",
            priority=4
        ))
    
    def _load_rules_from_file(self, path: str):
        """Load rules from YAML file."""
        try:
            with open(path, 'r') as f:
                data = yaml.safe_load(f)
                for rule_data in data.get("rules", []):
                    rule = ReflexRule(
                        trigger=ReflexTrigger(rule_data["trigger"]),
                        pattern=rule_data["pattern"],
                        response=rule_data["response"],
                        confidence=rule_data.get("confidence", 0.8),
                        description=rule_data.get("description", ""),
                        priority=rule_data.get("priority", 5)
                    )
                    self.add_rule(rule)
            logger.info(f"Loaded rules from {path}")
        except Exception as e:
            logger.error(f"Failed to load rules from {path}: {e}")
    
    def add_rule(self, rule: ReflexRule):
        """Add a reflex rule."""
        self.rules.append(rule)
        # Keep rules sorted by priority (lower = higher priority)
        self.rules.sort(key=lambda r: (r.priority, -r.confidence))
    
    def check(self, error_message: str) -> ReflexResult:
        """
        Check if error matches any reflex pattern.
        
        Args:
            error_message: The error message to check
        
        Returns:
            ReflexResult with match status and fix if found
        """
        for rule in self.rules:
            if re.search(rule.pattern, error_message, re.IGNORECASE):
                logger.info(f"Reflex match: {rule.description}")
                return ReflexResult(
                    matched=True,
                    rule=rule,
                    fix={
                        **rule.response,
                        "confidence": rule.confidence,
                        "source": "reflex",
                        "rule_description": rule.description
                    },
                    confidence=rule.confidence
                )
        
        return ReflexResult(matched=False)
    
    def get_quick_fix(self, error_message: str) -> Optional[Dict[str, Any]]:
        """Get quick fix for error without LLM."""
        result = self.check(error_message)
        return result.fix if result.matched else None
    
    def should_escalate_to_brain(self, error_message: str, threshold: float = 0.7) -> bool:
        """
        Determine if we should escalate to brain layer.
        
        Returns True if:
        - No reflex pattern matches
        - Pattern matches but confidence below threshold
        """
        result = self.check(error_message)
        if not result.matched:
            return True
        return result.confidence < threshold
    
    def get_all_rules(self) -> List[Dict[str, Any]]:
        """Get all rules as dictionaries."""
        return [
            {
                "trigger": r.trigger.value,
                "pattern": r.pattern,
                "response": r.response,
                "confidence": r.confidence,
                "description": r.description,
                "priority": r.priority
            }
            for r in self.rules
        ]
    
    def load_rules_from_knowledge_base(self, rules: List[Dict[str, Any]]):
        """Load learned rules from knowledge base."""
        for rule_data in rules:
            rule = ReflexRule(
                trigger=ReflexTrigger(rule_data["trigger"]),
                pattern=rule_data["pattern"],
                response=rule_data["response"],
                confidence=rule_data.get("confidence", 0.8),
                description=rule_data.get("description", "Learned rule"),
                priority=rule_data.get("priority", 5)
            )
            self.add_rule(rule)
        logger.info(f"Loaded {len(rules)} rules from knowledge base")
```

### 16.2 Default Rules Config (src/layer_reflex/config/default_rules.yaml)

```yaml
# Default reflex rules configuration
rules:
  - trigger: timeout
    pattern: "Timeout \\d+ms exceeded"
    response:
      fix_type: wait_add
      wait_ms: 5000
      retry: true
    confidence: 0.9
    description: "Add explicit wait for timeout"
    priority: 1

  - trigger: element_not_found
    pattern: "No element.*matches.*selector"
    response:
      fix_type: selector_heal
      strategy: find_alternatives
    confidence: 0.8
    description: "Selector needs healing"
    priority: 3

  - trigger: network_error
    pattern: "net::ERR_CONNECTION_REFUSED"
    response:
      fix_type: retry
      max_retries: 3
      delay_ms: 2000
    confidence: 0.95
    description: "Retry on connection refused"
    priority: 1
```

### 16.3 Unit Tests (tests/test_reflex_layer.py)

```python
"""Unit tests for Reflex Layer."""
import pytest
from layer_reflex.reflex_layer import ReflexLayer, ReflexTrigger


class TestReflexLayer:
    @pytest.fixture
    def reflex(self):
        return ReflexLayer()
    
    def test_timeout_pattern_match(self, reflex):
        fix = reflex.get_quick_fix("Timeout 5000ms exceeded")
        assert fix is not None
        assert fix["fix_type"] == "wait_add"
        assert fix["confidence"] == 0.9
    
    def test_selector_not_found_match(self, reflex):
        fix = reflex.get_quick_fix("No element with selector '#btn' matches")
        assert fix is not None
        assert fix["fix_type"] == "selector_heal"
    
    def test_network_error_match(self, reflex):
        fix = reflex.get_quick_fix("net::ERR_CONNECTION_REFUSED")
        assert fix is not None
        assert fix["fix_type"] == "retry"
    
    def test_no_match_returns_none(self, reflex):
        fix = reflex.get_quick_fix("Some random error message")
        assert fix is None
    
    def test_should_escalate_no_match(self, reflex):
        assert reflex.should_escalate_to_brain("Random error") is True
    
    def test_should_not_escalate_high_confidence(self, reflex):
        assert reflex.should_escalate_to_brain("Timeout 5000ms exceeded") is False
    
    def test_rule_priority_ordering(self, reflex):
        rules = reflex.get_all_rules()
        priorities = [r["priority"] for r in rules]
        assert priorities == sorted(priorities)
```

---

## ✅ COMPLETION CHECKLIST

- [ ] All files created in `layer-reflex/`
- [ ] ReflexLayer class implemented with pattern matching
- [ ] Default rules loaded on initialization
- [ ] YAML config loading works
- [ ] Priority-based rule ordering
- [ ] Unit tests pass
- [ ] Can integrate with Brain Layer for escalation
- [ ] Knowledge base rules can be loaded dynamically

---

## 🔗 INTEGRATION POINTS

**Used By:**
- Task 15 (AI Sidecar Agent) - For fast pattern-based fixes
- Task 14 (Workflow Orchestrator) - Quick responses before LLM

**Uses:**
- Task 1 (Shared Config) - Configuration loading
- Task 8 (Knowledge Base) - Learned rules loading
