"""Runtime Injector.

Injects fixes at runtime via CDP (Chrome DevTools Protocol).
"""

from __future__ import annotations

import json
from typing import Any, Dict, Optional, Protocol
import structlog

logger = structlog.get_logger(__name__)


class CDPSession(Protocol):
    """Protocol for CDP session interface."""
    
    async def send(self, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Send a CDP command.
        
        Args:
            method: CDP method name
            params: Method parameters
            
        Returns:
            Response from CDP
        """
        ...


class Page(Protocol):
    """Protocol for Playwright page interface."""
    
    async def wait_for_selector(self, selector: str, timeout: int = 30000) -> Any:
        """Wait for a selector to appear.
        
        Args:
            selector: CSS/XPath selector
            timeout: Timeout in milliseconds
            
        Returns:
            Element handle
        """
        ...
    
    async def evaluate(self, expression: str) -> Any:
        """Evaluate JavaScript in the page context.
        
        Args:
            expression: JavaScript expression
            
        Returns:
            Evaluation result
        """
        ...


class RuntimeInjector:
    """Injects fixes at runtime via CDP.
    
    Used for:
    - Selector substitution
    - Script injection
    - Variable modification
    
    Example:
        ```python
        injector = RuntimeInjector(cdp_session, page)
        
        # Override a selector
        await injector.inject_selector_override("#old-btn", "#new-btn")
        
        # Inject custom script
        result = await injector.inject_script("return document.title")
        ```
    """
    
    def __init__(
        self,
        cdp_session: Optional[CDPSession] = None,
        page: Optional[Page] = None,
    ) -> None:
        """Initialize injector.
        
        Args:
            cdp_session: CDP session for injection
            page: Playwright page object
        """
        self._cdp = cdp_session
        self._page = page
        self._logger = structlog.get_logger(__name__)
        self._injected_overrides: Dict[str, str] = {}
    
    async def inject_selector_override(
        self,
        original_selector: str,
        new_selector: str,
    ) -> bool:
        """Override a selector at runtime.
        
        Intercepts querySelector/querySelectorAll calls and
        substitutes the selector.
        
        Args:
            original_selector: Selector to intercept
            new_selector: Selector to use instead
            
        Returns:
            True if injection succeeded
        """
        # Escape selectors for JavaScript
        original_escaped = self._escape_js_string(original_selector)
        new_escaped = self._escape_js_string(new_selector)
        
        script = f"""
        (function() {{
            // Store original if not already stored
            if (!window.__aiDebugOriginalQuerySelector) {{
                window.__aiDebugOriginalQuerySelector = document.querySelector.bind(document);
                window.__aiDebugOriginalQuerySelectorAll = document.querySelectorAll.bind(document);
                window.__aiDebugSelectorOverrides = {{}};
            }}
            
            // Add this override
            window.__aiDebugSelectorOverrides['{original_escaped}'] = '{new_escaped}';
            
            // Override querySelector
            document.querySelector = function(selector) {{
                const override = window.__aiDebugSelectorOverrides[selector];
                if (override) {{
                    console.log('[AI-Debug] Selector override:', selector, '->', override);
                    selector = override;
                }}
                return window.__aiDebugOriginalQuerySelector(selector);
            }};
            
            // Override querySelectorAll
            document.querySelectorAll = function(selector) {{
                const override = window.__aiDebugSelectorOverrides[selector];
                if (override) {{
                    console.log('[AI-Debug] Selector override:', selector, '->', override);
                    selector = override;
                }}
                return window.__aiDebugOriginalQuerySelectorAll(selector);
            }};
            
            return true;
        }})();
        """
        
        result = await self.inject_script(script)
        
        if result.get("success"):
            self._injected_overrides[original_selector] = new_selector
            self._logger.info(
                "Injected selector override",
                original=original_selector,
                new=new_selector,
            )
            return True
        
        self._logger.error(
            "Failed to inject selector override",
            error=result.get("error"),
        )
        return False
    
    async def inject_script(self, script: str) -> Dict[str, Any]:
        """Inject and execute a script.
        
        Args:
            script: JavaScript to execute
            
        Returns:
            Script execution result with 'success' and 'result' or 'error'
        """
        try:
            if self._cdp:
                result = await self._cdp.send("Runtime.evaluate", {
                    "expression": script,
                    "returnByValue": True,
                    "awaitPromise": True,
                })
                return {
                    "success": True,
                    "result": result.get("result", {}).get("value"),
                }
            elif self._page:
                result = await self._page.evaluate(script)
                return {
                    "success": True,
                    "result": result,
                }
            else:
                return {
                    "success": False,
                    "error": "No CDP session or page available",
                }
        except Exception as e:
            self._logger.error("Script injection failed", error=str(e))
            return {"success": False, "error": str(e)}
    
    async def modify_variable(
        self,
        variable_name: str,
        new_value: Any,
        scope: str = "window",
    ) -> bool:
        """Modify a variable at runtime.
        
        Args:
            variable_name: Name of the variable
            new_value: New value to set
            scope: Scope (window, local, etc.)
            
        Returns:
            True if modification succeeded
        """
        value_str = json.dumps(new_value)
        script = f"{scope}.{variable_name} = {value_str};"
        
        result = await self.inject_script(script)
        return result.get("success", False)
    
    async def wait_for_selector(
        self,
        selector: str,
        timeout_ms: int = 5000,
    ) -> bool:
        """Wait for a selector to appear.
        
        Args:
            selector: CSS selector to wait for
            timeout_ms: Timeout in milliseconds
            
        Returns:
            True if element found within timeout
        """
        if self._page:
            try:
                await self._page.wait_for_selector(selector, timeout=timeout_ms)
                return True
            except Exception:
                return False
        
        # Fallback to CDP polling
        escaped_selector = self._escape_js_string(selector)
        script = f"""
        new Promise((resolve) => {{
            const startTime = Date.now();
            const check = () => {{
                if (document.querySelector('{escaped_selector}')) {{
                    resolve(true);
                }} else if (Date.now() - startTime >= {timeout_ms}) {{
                    resolve(false);
                }} else {{
                    setTimeout(check, 100);
                }}
            }};
            check();
        }})
        """
        
        result = await self.inject_script(script)
        return result.get("result", False)
    
    async def get_element_info(self, selector: str) -> Optional[Dict[str, Any]]:
        """Get information about an element.
        
        Args:
            selector: CSS selector
            
        Returns:
            Element info dict or None
        """
        escaped_selector = self._escape_js_string(selector)
        script = f"""
        (function() {{
            const el = document.querySelector('{escaped_selector}');
            if (!el) return null;
            
            const rect = el.getBoundingClientRect();
            return {{
                tagName: el.tagName.toLowerCase(),
                id: el.id || null,
                className: el.className || null,
                textContent: (el.textContent || '').slice(0, 100),
                visible: rect.width > 0 && rect.height > 0,
                rect: {{
                    x: rect.x,
                    y: rect.y,
                    width: rect.width,
                    height: rect.height,
                }},
                attributes: Array.from(el.attributes).reduce((acc, attr) => {{
                    acc[attr.name] = attr.value;
                    return acc;
                }}, {{}})
            }};
        }})()
        """
        
        result = await self.inject_script(script)
        if result.get("success"):
            return result.get("result")
        return None
    
    async def clear_overrides(self) -> bool:
        """Clear all selector overrides.
        
        Returns:
            True if cleared successfully
        """
        script = """
        (function() {
            if (window.__aiDebugOriginalQuerySelector) {
                document.querySelector = window.__aiDebugOriginalQuerySelector;
                document.querySelectorAll = window.__aiDebugOriginalQuerySelectorAll;
                window.__aiDebugSelectorOverrides = {};
            }
            return true;
        })()
        """
        
        result = await self.inject_script(script)
        if result.get("success"):
            self._injected_overrides.clear()
            self._logger.info("Cleared all selector overrides")
            return True
        return False
    
    def get_active_overrides(self) -> Dict[str, str]:
        """Get currently active selector overrides.
        
        Returns:
            Dict mapping original selectors to new selectors
        """
        return self._injected_overrides.copy()
    
    def _escape_js_string(self, s: str) -> str:
        """Escape a string for JavaScript.
        
        Args:
            s: String to escape
            
        Returns:
            Escaped string
        """
        return s.replace("\\", "\\\\").replace("'", "\\'").replace("\n", "\\n").replace("\r", "\\r")
