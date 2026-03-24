"""
Provider Configuration Classes.

Type-safe configuration for various service providers.
Each can be constructed from settings or YAML.
"""

from typing import Optional, Literal
from pydantic import BaseModel, Field


class LLMProviderConfig(BaseModel):
    """LLM provider configuration."""
    
    provider: Literal["openai", "anthropic", "lm_studio", "ollama"] = "lm_studio"
    base_url: str = "http://localhost:1234/v1"
    api_key: str = "lm-studio"
    model: str = "local-model"
    timeout: int = 60
    max_tokens: int = 4096
    temperature: float = 0.7
    
    @classmethod
    def from_settings(cls, settings) -> "LLMProviderConfig":
        """Create from Settings object."""
        return cls(
            provider=settings.LLM_PROVIDER,
            base_url=settings.LLM_BASE_URL,
            api_key=settings.LLM_API_KEY,
            model=settings.LLM_MODEL,
            timeout=settings.LLM_TIMEOUT,
            max_tokens=settings.LLM_MAX_TOKENS,
            temperature=settings.LLM_TEMPERATURE,
        )


class JiraConfig(BaseModel):
    """JIRA configuration."""
    
    url: str = ""
    username: str = ""
    api_token: str = ""
    project_key: str = ""
    
    @classmethod
    def from_settings(cls, settings) -> "JiraConfig":
        """Create from Settings object."""
        return cls(
            url=settings.JIRA_URL,
            username=settings.JIRA_USERNAME,
            api_token=settings.JIRA_API_TOKEN,
            project_key=settings.JIRA_PROJECT_KEY,
        )
    
    def is_configured(self) -> bool:
        """Check if JIRA is configured."""
        return bool(self.url and self.username and self.api_token)


class BrowserConfig(BaseModel):
    """Browser/Playwright configuration."""
    
    browser_type: Literal["chromium", "firefox", "webkit"] = "chromium"
    headless: bool = False
    devtools: bool = True
    slow_mo: int = 0
    timeout: int = 30000
    
    @classmethod
    def from_settings(cls, settings) -> "BrowserConfig":
        """Create from Settings object."""
        return cls(
            browser_type=settings.BROWSER_TYPE,
            headless=settings.BROWSER_HEADLESS,
            devtools=settings.BROWSER_DEVTOOLS,
            slow_mo=settings.BROWSER_SLOW_MO,
            timeout=settings.BROWSER_TIMEOUT,
        )


class WebSocketConfig(BaseModel):
    """WebSocket configuration."""
    
    host: str = "localhost"
    port: int = 8080
    reconnect_attempts: int = 5
    reconnect_delay: float = 1.0
    
    @classmethod
    def from_settings(cls, settings) -> "WebSocketConfig":
        """Create from Settings object."""
        return cls(
            host=settings.WS_HOST,
            port=settings.WS_PORT,
            reconnect_attempts=settings.WS_RECONNECT_ATTEMPTS,
            reconnect_delay=settings.WS_RECONNECT_DELAY,
        )
    
    @property
    def url(self) -> str:
        """Get WebSocket URL."""
        return f"ws://{self.host}:{self.port}"


class CDPConfig(BaseModel):
    """Chrome DevTools Protocol configuration."""
    
    enable_console: bool = True
    enable_network: bool = True
    enable_debugger: bool = True
    max_stack_frames: int = 20
    
    @classmethod
    def from_settings(cls, settings) -> "CDPConfig":
        """Create from Settings object."""
        return cls(
            enable_console=settings.CDP_ENABLE_CONSOLE,
            enable_network=settings.CDP_ENABLE_NETWORK,
            enable_debugger=settings.CDP_ENABLE_DEBUGGER,
            max_stack_frames=settings.CDP_MAX_STACK_FRAMES,
        )


class DebugConfig(BaseModel):
    """Debugging configuration."""
    
    pause_on_failure: int = 5000
    max_fix_attempts: int = 5
    max_reproduction_attempts: int = 3
    breakpoint_count: int = 5
    
    @classmethod
    def from_settings(cls, settings) -> "DebugConfig":
        """Create from Settings object."""
        return cls(
            pause_on_failure=settings.PAUSE_ON_FAILURE,
            max_fix_attempts=settings.MAX_FIX_ATTEMPTS,
            max_reproduction_attempts=settings.MAX_REPRODUCTION_ATTEMPTS,
            breakpoint_count=settings.BREAKPOINT_COUNT,
        )
