"""
Main Settings Module - Pydantic-based configuration.

All settings are loaded from environment variables with sensible defaults.
NO hard-coded values - everything is configurable.
"""

from typing import Optional, Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
import os


class Settings(BaseSettings):
    """
    Global settings loaded from environment variables.
    
    Environment Variables:
        - Loaded from .env file automatically
        - Can be overridden by actual environment variables
        - All have sensible defaults
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    
    # ============================================
    # Application Settings
    # ============================================
    APP_NAME: str = Field(default="ai-debugger", description="Application name")
    APP_ENV: Literal["development", "staging", "production"] = Field(
        default="development", description="Application environment"
    )
    DEBUG: bool = Field(default=True, description="Enable debug mode")
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO", description="Logging level"
    )
    
    # ============================================
    # WebSocket Configuration
    # ============================================
    WS_HOST: str = Field(default="localhost", description="WebSocket host")
    WS_PORT: int = Field(default=8080, description="WebSocket port")
    WS_RECONNECT_ATTEMPTS: int = Field(default=5, description="Reconnect attempts")
    WS_RECONNECT_DELAY: float = Field(default=1.0, description="Reconnect delay (seconds)")
    
    # ============================================
    # LLM Configuration
    # ============================================
    LLM_PROVIDER: Literal["openai", "anthropic", "lm_studio", "ollama"] = Field(
        default="lm_studio", description="LLM provider"
    )
    LLM_BASE_URL: str = Field(
        default="http://localhost:1234/v1", description="LLM API base URL"
    )
    LLM_API_KEY: str = Field(default="lm-studio", description="LLM API key")
    LLM_MODEL: str = Field(default="local-model", description="LLM model name")
    LLM_TIMEOUT: int = Field(default=60, description="LLM request timeout (seconds)")
    LLM_MAX_TOKENS: int = Field(default=4096, description="Max tokens per request")
    LLM_TEMPERATURE: float = Field(default=0.7, description="LLM temperature")
    
    # ============================================
    # JIRA Configuration
    # ============================================
    JIRA_URL: str = Field(default="", description="JIRA base URL")
    JIRA_USERNAME: str = Field(default="", description="JIRA username")
    JIRA_API_TOKEN: str = Field(default="", description="JIRA API token")
    JIRA_PROJECT_KEY: str = Field(default="", description="Default JIRA project key")
    
    # ============================================
    # Git Configuration
    # ============================================
    GIT_DEFAULT_BRANCH: str = Field(default="main", description="Default git branch")
    GIT_REMOTE_NAME: str = Field(default="origin", description="Default git remote")
    GIT_CLONE_DEPTH: int = Field(default=1, description="Shallow clone depth")
    
    # ============================================
    # Browser/Playwright Configuration
    # ============================================
    BROWSER_TYPE: Literal["chromium", "firefox", "webkit"] = Field(
        default="chromium", description="Browser type"
    )
    BROWSER_HEADLESS: bool = Field(default=False, description="Run browser headless")
    BROWSER_DEVTOOLS: bool = Field(default=True, description="Open DevTools")
    BROWSER_SLOW_MO: int = Field(default=0, description="Slow down actions (ms)")
    BROWSER_TIMEOUT: int = Field(default=30000, description="Default timeout (ms)")
    
    # ============================================
    # CDP (Chrome DevTools Protocol) Configuration
    # ============================================
    CDP_ENABLE_CONSOLE: bool = Field(default=True, description="Capture console logs")
    CDP_ENABLE_NETWORK: bool = Field(default=True, description="Capture network")
    CDP_ENABLE_DEBUGGER: bool = Field(default=True, description="Enable debugger")
    CDP_MAX_STACK_FRAMES: int = Field(default=20, description="Max stack frames to capture")
    
    # ============================================
    # Debugging Configuration
    # ============================================
    PAUSE_ON_FAILURE: int = Field(default=5000, description="Pause on failure (ms)")
    MAX_FIX_ATTEMPTS: int = Field(default=5, description="Max fix retry attempts")
    MAX_REPRODUCTION_ATTEMPTS: int = Field(default=3, description="Max bug reproduction attempts")
    BREAKPOINT_COUNT: int = Field(default=5, description="Breakpoints around critical line")
    
    # ============================================
    # Knowledge Base Configuration
    # ============================================
    KNOWLEDGE_BASE_PATH: str = Field(
        default="data/fixes.json", description="Path to knowledge base file"
    )
    KNOWLEDGE_MIN_CONFIDENCE: float = Field(
        default=0.5, description="Minimum fix confidence"
    )
    
    # ============================================
    # MCP Server Ports (each server gets unique port)
    # ============================================
    MCP_JIRA_PORT: int = Field(default=8081, description="JIRA MCP server port")
    MCP_GIT_PORT: int = Field(default=8082, description="Git MCP server port")
    MCP_BROWSER_PORT: int = Field(default=8083, description="Browser MCP server port")
    MCP_FILESYSTEM_PORT: int = Field(default=8084, description="Filesystem MCP server port")
    MCP_LLM_PORT: int = Field(default=8085, description="LLM MCP server port")
    MCP_KNOWLEDGE_PORT: int = Field(default=8086, description="Knowledge MCP server port")
    
    def get_ws_url(self) -> str:
        """Get WebSocket URL."""
        return f"ws://{self.WS_HOST}:{self.WS_PORT}"
    
    def get_llm_config(self) -> dict:
        """Get LLM configuration as dict."""
        return {
            "provider": self.LLM_PROVIDER,
            "base_url": self.LLM_BASE_URL,
            "api_key": self.LLM_API_KEY,
            "model": self.LLM_MODEL,
            "timeout": self.LLM_TIMEOUT,
            "max_tokens": self.LLM_MAX_TOKENS,
            "temperature": self.LLM_TEMPERATURE,
        }
    
    def get_jira_config(self) -> dict:
        """Get JIRA configuration as dict."""
        return {
            "url": self.JIRA_URL,
            "username": self.JIRA_USERNAME,
            "api_token": self.JIRA_API_TOKEN,
            "project_key": self.JIRA_PROJECT_KEY,
        }


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Returns:
        Settings: Cached settings loaded from environment.
    """
    return Settings()


# Convenience function to reload settings (for testing)
def reload_settings() -> Settings:
    """Force reload settings (clears cache)."""
    get_settings.cache_clear()
    return get_settings()
