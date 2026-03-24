# Task 18: Healing Engine Implementation

> **Project**: `healing-engine/`
> **Purpose**: Selector healing, wait strategies, and patch generation
> **Dependencies**: Task 1 (Config), Task 5 (Browser CDP), Task 17 (Memory Layer)
> **Estimated Time**: 60 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 1 (Shared Config) completed
- [ ] Task 5 (Browser CDP MCP) completed
- [ ] Task 17 (Memory Layer) completed
- [ ] `healing-engine/` folder exists

### Sub-Tasks
- [ ] **18.1**: Implement SelectorHealingEngine with DOM attribute ranking
- [ ] **18.2**: Implement WaitStrategies for timing fixes
- [ ] **18.3**: Implement PatchGenerator for code fixes
- [ ] **18.4**: Create healing coordinator

### Verification
- [ ] Can heal broken selectors with priority ranking
- [ ] Wait strategies generate correct code
- [ ] Patch generator produces executable code
- [ ] Integration with Memory Layer for learned mappings

---

## 🎯 OBJECTIVE

Implement the self-healing engine that:
1. Detects and heals broken selectors with DOM attribute ranking
2. Generates wait strategies for timing issues
3. Creates code patches for various fix types

**Priority Ranking for Selectors:**
1. data-testid (most stable)
2. aria-label
3. id
4. placeholder
5. name
6. class (least stable)

---

## 📁 FILE STRUCTURE

```
healing-engine/
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── healing_engine/
│       ├── __init__.py
│       ├── selector_healing.py   # Main selector healer
│       ├── wait_strategies.py    # Wait/retry strategies
│       ├── patch_generator.py    # Code patch generation
│       └── coordinator.py        # Healing coordinator
└── tests/
    ├── __init__.py
    ├── test_selector_healing.py
    ├── test_wait_strategies.py
    └── test_patch_generator.py
```

---

## 🔧 IMPLEMENTATION

### 18.1 Selector Healing Engine (src/healing_engine/selector_healing.py)

```python
"""
Selector Healing Engine.

Detects broken selectors and generates alternatives ranked by stability.

Priority ranking:
1. data-testid (most stable)
2. aria-label
3. id
4. placeholder
5. name
6. class (least stable)
"""

from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass
import re
import logging

logger = logging.getLogger(__name__)


@dataclass
class SelectorAlternative:
    """A selector alternative with priority ranking."""
    selector: str
    priority: int  # 1 = highest priority (data-testid)
    source: str    # What attribute it came from
    confidence: float
    verified: bool = False


class SelectorHealingEngine:
    """
    Heals broken selectors by finding alternatives.
    
    Strategies:
    1. Parse failed selector to extract field hints
    2. Query DOM for elements with similar attributes
    3. Rank alternatives by stability
    4. Return best match
    """
    
    # Priority ranking (lower = more stable)
    PRIORITY_MAP = {
        "data-testid": 1,
        "aria-label": 2,
        "id": 3,
        "placeholder": 4,
        "name": 5,
        "class": 6,
        "text": 7,
        "role": 8,
        "generic": 9
    }
    
    def __init__(self, memory_layer=None):
        self.memory = memory_layer
        self.healing_history: Dict[str, str] = {}  # original -> healed mapping
    
    async def heal_selector(
        self, 
        page, 
        original_selector: str,
        context_hash: Optional[str] = None
    ) -> Optional[str]:
        """
        Heal a broken selector.
        
        Args:
            page: Playwright page object
            original_selector: The selector that failed
            context_hash: Optional hash of DOM context
        
        Returns:
            Healed selector or None if no alternative found
        """
        # Check memory for known mapping
        if self.memory and context_hash:
            known = await self.memory.get_healed_selector(original_selector, context_hash)
            if known:
                logger.info(f"Found known mapping: {original_selector} -> {known}")
                return known
        
        # Check local cache
        if original_selector in self.healing_history:
            return self.healing_history[original_selector]
        
        # Find alternatives
        alternatives = await self.query_alternative_selectors(page, original_selector)
        
        if not alternatives:
            return None
        
        # Get best alternative
        best = alternatives[0]
        
        # Store in cache and memory
        self.healing_history[original_selector] = best.selector
        if self.memory and context_hash:
            await self.memory.store_selector_mapping(
                original_selector, best.selector, context_hash
            )
        
        logger.info(f"Healed selector: {original_selector} -> {best.selector}")
        return best.selector
    
    async def query_alternative_selectors(
        self, 
        page, 
        original_selector: str
    ) -> List[SelectorAlternative]:
        """
        Query DOM for alternative selectors.
        
        Args:
            page: Playwright page object
            original_selector: The selector that failed
        
        Returns:
            List of alternatives ranked by priority
        """
        logger.info(f"Finding alternatives for: {original_selector}")
        
        # Extract hints from original selector
        hints = self._extract_hints(original_selector)
        
        # Query DOM for matching elements
        alternatives = []
        
        for hint_type, hint_value in hints.items():
            found = await self._find_by_hint(page, hint_type, hint_value)
            alternatives.extend(found)
        
        # If no hints found, generate generic alternatives
        if not alternatives:
            alternatives = self._generate_generic_alternatives(original_selector)
        
        # Sort by priority (lower = better)
        alternatives.sort(key=lambda a: (a.priority, -a.confidence))
        
        return alternatives
    
    def _extract_hints(self, selector: str) -> Dict[str, str]:
        """Extract identifying hints from selector."""
        hints = {}
        
        # Extract data-testid
        testid_match = re.search(r'data-testid[=~\^][\"\']?([\w-]+)', selector, re.I)
        if testid_match:
            hints["data-testid"] = testid_match.group(1)
        
        # Extract name attribute
        name_match = re.search(r'name[=~\^][\"\']?(\w+)[\"\']?', selector, re.I)
        if name_match:
            hints["name"] = name_match.group(1)
        
        # Extract id
        id_match = re.search(r'#([\w-]+)', selector)
        if id_match:
            hints["id"] = id_match.group(1)
        
        # Extract class
        class_match = re.search(r'\.([\w-]+)', selector)
        if class_match:
            hints["class"] = class_match.group(1)
        
        # Extract placeholder
        placeholder_match = re.search(r'placeholder[=~\^][\"\']?([^\"\']+)', selector, re.I)
        if placeholder_match:
            hints["placeholder"] = placeholder_match.group(1)
        
        # Extract aria-label
        aria_match = re.search(r'aria-label[=~\^][\"\']?([^\"\']+)', selector, re.I)
        if aria_match:
            hints["aria-label"] = aria_match.group(1)
        
        return hints
    
    async def _find_by_hint(
        self, 
        page, 
        hint_type: str, 
        hint_value: str
    ) -> List[SelectorAlternative]:
        """Find elements by hint type and value."""
        alternatives = []
        
        # Generate potential selectors based on hint
        potential_selectors = self._generate_selectors_for_hint(hint_type, hint_value)
        
        # Verify each selector exists on page
        for selector, source in potential_selectors:
            try:
                count = await page.locator(selector).count()
                if count > 0:
                    alternatives.append(SelectorAlternative(
                        selector=selector,
                        priority=self.PRIORITY_MAP.get(source, 9),
                        source=source,
                        confidence=self._calculate_confidence(source, count),
                        verified=True
                    ))
            except Exception:
                pass
        
        return alternatives
    
    def _generate_selectors_for_hint(
        self, 
        hint_type: str, 
        hint_value: str
    ) -> List[Tuple[str, str]]:
        """Generate potential selectors from a hint."""
        selectors = []
        
        if hint_type == "name":
            selectors.extend([
                (f'[data-testid="{hint_value}"]', "data-testid"),
                (f'[aria-label*="{hint_value}"]', "aria-label"),
                (f'[name="{hint_value}"]', "name"),
                (f'input[name="{hint_value}"]', "name"),
                (f'[placeholder*="{hint_value}"]', "placeholder"),
            ])
        elif hint_type == "id":
            selectors.extend([
                (f'[data-testid="{hint_value}"]', "data-testid"),
                (f'#{hint_value}', "id"),
                (f'[id="{hint_value}"]', "id"),
            ])
        elif hint_type == "data-testid":
            selectors.extend([
                (f'[data-testid="{hint_value}"]', "data-testid"),
                (f'[data-testid*="{hint_value}"]', "data-testid"),
            ])
        elif hint_type == "placeholder":
            selectors.extend([
                (f'[placeholder="{hint_value}"]', "placeholder"),
                (f'[placeholder*="{hint_value}"]', "placeholder"),
            ])
        elif hint_type == "aria-label":
            selectors.extend([
                (f'[aria-label="{hint_value}"]', "aria-label"),
                (f'[aria-label*="{hint_value}"]', "aria-label"),
            ])
        
        return selectors
    
    def _calculate_confidence(self, source: str, count: int) -> float:
        """Calculate confidence based on source and match count."""
        base_confidence = {
            "data-testid": 0.95,
            "aria-label": 0.9,
            "id": 0.85,
            "placeholder": 0.8,
            "name": 0.75,
            "class": 0.6,
            "text": 0.5,
            "role": 0.5,
            "generic": 0.3
        }.get(source, 0.5)
        
        # Reduce confidence if multiple matches
        if count > 1:
            base_confidence *= 0.8
        
        return base_confidence
    
    def _generate_generic_alternatives(self, selector: str) -> List[SelectorAlternative]:
        """Generate generic fallback alternatives."""
        return [
            SelectorAlternative(
                selector='input:visible',
                priority=9,
                source="generic",
                confidence=0.3
            ),
            SelectorAlternative(
                selector='button:visible',
                priority=9,
                source="generic",
                confidence=0.3
            ),
            SelectorAlternative(
                selector='[role="textbox"]',
                priority=8,
                source="role",
                confidence=0.4
            ),
            SelectorAlternative(
                selector='[role="button"]',
                priority=8,
                source="role",
                confidence=0.4
            )
        ]
    
    def generate_healing_patch(
        self, 
        original_selector: str, 
        alternatives: List[SelectorAlternative]
    ) -> Dict[str, Any]:
        """Generate a healing patch for the broken selector."""
        if not alternatives:
            return {"error": "No alternatives found"}
        
        best = alternatives[0]
        
        return {
            "fix_type": "selector_heal",
            "original_code": original_selector,
            "fixed_code": best.selector,
            "confidence": best.confidence,
            "source": best.source,
            "alternatives_count": len(alternatives),
            "explanation": f"Replaced with {best.source}-based selector"
        }
```

### 18.2 Wait Strategies (src/healing_engine/wait_strategies.py)

```python
"""Wait Strategies for timing-related fixes."""

from typing import Any, Dict, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class WaitStrategy(Enum):
    """Types of wait strategies."""
    EXPLICIT_WAIT = "explicit_wait"
    POLLING_WAIT = "polling_wait"
    NETWORK_IDLE = "network_idle"
    SELECTOR_WAIT = "selector_wait"
    ANIMATION_WAIT = "animation_wait"


@dataclass
class WaitConfig:
    """Configuration for a wait strategy."""
    strategy: WaitStrategy
    timeout_ms: int = 5000
    interval_ms: int = 100
    selector: Optional[str] = None


class WaitStrategies:
    """
    Generates wait strategies for timing issues.
    """
    
    @staticmethod
    def generate_explicit_wait(wait_ms: int = 1000) -> str:
        """Generate explicit wait code."""
        return f"await page.waitForTimeout({wait_ms})"
    
    @staticmethod
    def generate_selector_wait(
        selector: str, 
        timeout_ms: int = 10000,
        state: str = "visible"
    ) -> str:
        """Generate wait for selector code."""
        return f'await page.waitForSelector("{selector}", {{state: "{state}", timeout: {timeout_ms}}})'
    
    @staticmethod
    def generate_network_idle(timeout_ms: int = 30000) -> str:
        """Generate wait for network idle code."""
        return f'await page.waitForLoadState("networkidle", {{timeout: {timeout_ms}}})'
    
    @staticmethod
    def generate_polling_wait(
        condition: str,
        timeout_ms: int = 10000,
        interval_ms: int = 100
    ) -> str:
        """Generate polling wait with condition."""
        return f"""
await page.waitForFunction(
    () => {condition},
    {{timeout: {timeout_ms}, polling: {interval_ms}}}
)"""
    
    @staticmethod
    def generate_retry_with_wait(
        action_code: str,
        max_retries: int = 3,
        delay_ms: int = 1000
    ) -> str:
        """Generate retry with wait pattern."""
        return f"""
for attempt in range({max_retries}):
    try:
        {action_code}
        break
    except Exception as e:
        if attempt == {max_retries - 1}:
            raise
        await page.waitForTimeout({delay_ms})
"""
    
    @staticmethod
    def suggest_strategy(error_message: str) -> WaitConfig:
        """Suggest a wait strategy based on error."""
        error_lower = error_message.lower()
        
        if "timeout" in error_lower and "selector" in error_lower:
            return WaitConfig(
                strategy=WaitStrategy.SELECTOR_WAIT,
                timeout_ms=15000
            )
        elif "network" in error_lower:
            return WaitConfig(
                strategy=WaitStrategy.NETWORK_IDLE,
                timeout_ms=30000
            )
        elif "animation" in error_lower or "transition" in error_lower:
            return WaitConfig(
                strategy=WaitStrategy.ANIMATION_WAIT,
                timeout_ms=2000
            )
        else:
            return WaitConfig(
                strategy=WaitStrategy.EXPLICIT_WAIT,
                timeout_ms=5000
            )
```

### 18.3 Patch Generator (src/healing_engine/patch_generator.py)

```python
"""Patch Generator for code fixes."""

from typing import Any, Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class PatchGenerator:
    """
    Generates code patches for various fix types.
    """
    
    @staticmethod
    def generate_selector_healing(
        original_selector: str,
        alternatives: List[str]
    ) -> str:
        """Generate selector healing patch with fallbacks."""
        if not alternatives:
            return ""
        
        if len(alternatives) == 1:
            return f'await page.locator("{alternatives[0]}").click()'
        
        # Generate try-catch chain for multiple alternatives
        code_lines = ["# Healed selector with fallbacks"]
        code_lines.append("selectors = [")
        for alt in alternatives[:5]:  # Max 5 alternatives
            code_lines.append(f'    "{alt}",')
        code_lines.append("]")
        code_lines.append("")
        code_lines.append("for selector in selectors:")
        code_lines.append("    try:")
        code_lines.append("        await page.locator(selector).click()")
        code_lines.append("        break")
        code_lines.append("    except:")
        code_lines.append("        continue")
        
        return "\n".join(code_lines)
    
    @staticmethod
    def generate_wait_retry(
        action: str,
        max_retries: int = 3,
        delay: float = 1.0
    ) -> str:
        """Generate wait and retry logic."""
        return f"""
# Wait and retry pattern
for attempt in range({max_retries}):
    try:
        {action}
        break
    except Exception as e:
        if attempt == {max_retries - 1}:
            raise
        await asyncio.sleep({delay})
        await page.waitForLoadState('networkidle')
"""
    
    @staticmethod
    def generate_navigation_retry(url: str, max_retries: int = 3) -> str:
        """Generate navigation retry with reload."""
        return f"""
# Navigation retry with reload
for attempt in range({max_retries}):
    try:
        await page.goto("{url}", wait_until="networkidle")
        break
    except Exception as e:
        if attempt == {max_retries - 1}:
            raise
        await page.reload()
        await asyncio.sleep(2)
"""
    
    @staticmethod
    def generate_exponential_retry(
        action: str = "action()",
        max_retries: int = 3,
        base_delay: float = 1.0
    ) -> str:
        """Generate exponential backoff retry."""
        return f"""
# Exponential backoff retry
import asyncio

delay = {base_delay}
for attempt in range({max_retries}):
    try:
        {action}
        break
    except Exception as e:
        if attempt == {max_retries - 1}:
            raise
        await asyncio.sleep(delay)
        delay *= 2  # Exponential backoff
"""
    
    @staticmethod
    def generate_scroll_into_view(selector: str) -> str:
        """Generate scroll into view code."""
        return f"""
# Scroll element into view
element = page.locator("{selector}")
await element.scroll_into_view_if_needed()
await element.wait_for(state="visible")
await element.click()
"""
    
    @staticmethod
    def generate_fallback(error_message: str) -> str:
        """Generate generic fallback patch."""
        return f"""
# Fallback: capture state and continue
try:
    # Original action that failed
    pass
except Exception as e:
    await page.screenshot(path="failure.png")
    print(f"Captured failure state: {{e}}")
    raise
"""
    
    def generate_patch(
        self,
        fix_type: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a patch based on fix type and context.
        
        Args:
            fix_type: Type of fix (selector_heal, wait_add, etc.)
            context: Context with original_code, error_message, etc.
        
        Returns:
            Patch dict with code and metadata
        """
        if fix_type == "selector_heal":
            code = self.generate_selector_healing(
                context.get("original_selector", ""),
                context.get("alternatives", [])
            )
        elif fix_type == "wait_add":
            code = self.generate_wait_retry(
                context.get("action", ""),
                context.get("max_retries", 3),
                context.get("delay", 1.0)
            )
        elif fix_type == "navigation_retry":
            code = self.generate_navigation_retry(
                context.get("url", "")
            )
        elif fix_type == "scroll_into_view":
            code = self.generate_scroll_into_view(
                context.get("selector", "")
            )
        else:
            code = self.generate_fallback(
                context.get("error_message", "")
            )
        
        return {
            "fix_type": fix_type,
            "code": code,
            "original": context.get("original_code", ""),
            "ai_assisted": False
        }
```

---

## ✅ COMPLETION CHECKLIST

- [ ] All files created in `healing-engine/`
- [ ] SelectorHealingEngine with priority ranking works
- [ ] WaitStrategies generates correct wait code
- [ ] PatchGenerator creates executable patches
- [ ] Integration with Memory Layer for mappings
- [ ] Unit tests pass

---

## 🔗 INTEGRATION POINTS

**Used By:**
- Task 15 (AI Sidecar Agent) - Primary healing engine
- Task 19 (Debugging Engine) - Fix generation

**Uses:**
- Task 5 (Browser CDP MCP) - DOM queries
- Task 17 (Memory Layer) - Learned mappings
