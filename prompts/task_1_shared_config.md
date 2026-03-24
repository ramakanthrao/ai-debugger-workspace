# Task 1: Shared Configuration Project

> **Objective**: Create a standalone shared configuration project with dynamic, pluggable settings.
> **Dependencies**: Task 0 (workspace setup)
> **Project Folder**: `shared-config/`
> **Estimated Time**: 30 minutes

---

## 📋 PRE-TASK CHECKLIST

- [ ] Task 0 completed (workspace exists)
- [ ] `shared-config/` folder exists
- [ ] Python 3.11+ available

---

## 🎯 TASK DESCRIPTION

Create a shared configuration project that:
1. Loads settings from `.env` file
2. Supports YAML override files
3. Provides type-safe Pydantic models
4. Is installable as a package for other projects
5. Has NO hard-coded values

---

## 📁 PROJECT STRUCTURE

```
shared-config/
├── prompts/
│   └── task_1_shared_config.md
├── src/
│   ├── __init__.py
│   ├── settings.py              # Main settings class
│   ├── config_loader.py         # Dynamic config loader
│   └── providers.py             # Provider configs (LLM, JIRA, etc.)
├── tests/
│   ├── __init__.py
│   └── test_settings.py
├── pyproject.toml
├── .env.example
├── config.yaml.example
└── README.md
```

---

## 🛠️ IMPLEMENTATION

### File 1: `pyproject.toml`

```toml
[build-system]
requires = ["setuptools>=61.0", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "ai-debugger-shared-config"
version = "0.1.0"
description = "Shared configuration for AI Debugger workspace"
requires-python = ">=3.11"
dependencies = [
    "pydantic>=2.5.0",
    "pydantic-settings>=2.0.0",
    "python-dotenv>=1.0.0",
    "pyyaml>=6.0.0",
    "structlog>=23.2.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-asyncio>=0.21.0",
]

[tool.setuptools.packages.find]
where = ["."]
include = ["src*"]
```

### File 2: `src/__init__.py`

```python
"""
Shared Configuration Package for AI Debugger.

Usage:
    from shared_config import get_settings, get_config
    
    settings = get_settings()
    config = get_config("path/to/config.yaml")
"""

from .settings import Settings, get_settings
from .config_loader import ConfigLoader, get_config
from .providers import (
    LLMProviderConfig,
    JiraConfig,
    BrowserConfig,
    WebSocketConfig,
)

__all__ = [
    "Settings",
    "get_settings",
    "ConfigLoader",
    "get_config",
    "LLMProviderConfig",
    "JiraConfig",
    "BrowserConfig",
    "WebSocketConfig",
]

__version__ = "0.1.0"
```

### File 3: `src/settings.py`

```python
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
```

### File 4: `src/config_loader.py`

```python
"""
Dynamic Configuration Loader - YAML + Environment.

Provides:
- YAML file loading with environment variable substitution
- Cascading configuration (YAML overrides .env)
- Runtime configuration updates
"""

from typing import Any, Dict, Optional
from pathlib import Path
import os
import re
import yaml
import structlog

logger = structlog.get_logger()


class ConfigLoader:
    """
    Dynamic configuration loader with YAML and env support.
    
    Priority (highest to lowest):
    1. Runtime overrides
    2. Environment variables
    3. YAML config file
    4. Default values
    """
    
    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize config loader.
        
        Args:
            config_path: Optional path to YAML config file.
        """
        self._config: Dict[str, Any] = {}
        self._yaml_path = config_path
        self._loaded = False
    
    def load(self, config_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Load configuration from YAML file.
        
        Args:
            config_path: Path to YAML file (overrides constructor path).
        
        Returns:
            Loaded configuration dict.
        """
        path = config_path or self._yaml_path
        
        if path and Path(path).exists():
            with open(path, "r") as f:
                raw_config = yaml.safe_load(f)
            
            # Substitute environment variables
            self._config = self._substitute_env_vars(raw_config)
            logger.info("Configuration loaded", path=path)
        else:
            self._config = {}
            logger.warning("No config file found", path=path)
        
        self._loaded = True
        return self._config
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value.
        
        Args:
            key: Configuration key (supports dot notation: "llm.model").
            default: Default value if key not found.
        
        Returns:
            Configuration value.
        """
        if not self._loaded:
            self.load()
        
        # Support dot notation
        keys = key.split(".")
        value = self._config
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            # Fall back to environment variable
            env_key = key.upper().replace(".", "_")
            return os.environ.get(env_key, default)
    
    def set(self, key: str, value: Any):
        """
        Set configuration value at runtime.
        
        Args:
            key: Configuration key.
            value: Value to set.
        """
        keys = key.split(".")
        config = self._config
        
        for k in keys[:-1]:
            config = config.setdefault(k, {})
        
        config[keys[-1]] = value
    
    def _substitute_env_vars(self, config: Any) -> Any:
        """
        Recursively substitute ${VAR} with environment variables.
        
        Args:
            config: Configuration dict/list/value.
        
        Returns:
            Configuration with substituted values.
        """
        if isinstance(config, dict):
            return {k: self._substitute_env_vars(v) for k, v in config.items()}
        elif isinstance(config, list):
            return [self._substitute_env_vars(v) for v in config]
        elif isinstance(config, str):
            # Match ${VAR} or ${VAR:-default}
            pattern = r"\$\{(\w+)(?::-([^}]*))?\}"
            
            def replacer(match):
                var_name = match.group(1)
                default = match.group(2) or ""
                return os.environ.get(var_name, default)
            
            return re.sub(pattern, replacer, config)
        else:
            return config
    
    def to_dict(self) -> Dict[str, Any]:
        """Get full configuration as dict."""
        if not self._loaded:
            self.load()
        return self._config.copy()


# Global instance
_config_loader: Optional[ConfigLoader] = None


def get_config(config_path: Optional[str] = None) -> ConfigLoader:
    """
    Get global config loader instance.
    
    Args:
        config_path: Optional path to YAML config.
    
    Returns:
        ConfigLoader instance.
    """
    global _config_loader
    
    if _config_loader is None:
        _config_loader = ConfigLoader(config_path)
        _config_loader.load()
    
    return _config_loader


def reset_config():
    """Reset global config loader (for testing)."""
    global _config_loader
    _config_loader = None
```

### File 5: `src/providers.py`

```python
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
```

### File 6: `.env.example`

```bash
# ============================================
# AI Debugger Configuration
# ============================================

# Application
APP_NAME=ai-debugger
APP_ENV=development
DEBUG=true
LOG_LEVEL=INFO

# WebSocket
WS_HOST=localhost
WS_PORT=8080
WS_RECONNECT_ATTEMPTS=5
WS_RECONNECT_DELAY=1.0

# LLM Provider (openai, anthropic, lm_studio, ollama)
LLM_PROVIDER=lm_studio
LLM_BASE_URL=http://localhost:1234/v1
LLM_API_KEY=lm-studio
LLM_MODEL=local-model
LLM_TIMEOUT=60
LLM_MAX_TOKENS=4096
LLM_TEMPERATURE=0.7

# JIRA
JIRA_URL=https://your-jira.atlassian.net
JIRA_USERNAME=your-email@example.com
JIRA_API_TOKEN=your-api-token
JIRA_PROJECT_KEY=BUG

# Git
GIT_DEFAULT_BRANCH=main
GIT_REMOTE_NAME=origin
GIT_CLONE_DEPTH=1

# Browser
BROWSER_TYPE=chromium
BROWSER_HEADLESS=false
BROWSER_DEVTOOLS=true
BROWSER_SLOW_MO=0
BROWSER_TIMEOUT=30000

# CDP
CDP_ENABLE_CONSOLE=true
CDP_ENABLE_NETWORK=true
CDP_ENABLE_DEBUGGER=true
CDP_MAX_STACK_FRAMES=20

# Debugging
PAUSE_ON_FAILURE=5000
MAX_FIX_ATTEMPTS=5
MAX_REPRODUCTION_ATTEMPTS=3
BREAKPOINT_COUNT=5

# Knowledge Base
KNOWLEDGE_BASE_PATH=data/fixes.json
KNOWLEDGE_MIN_CONFIDENCE=0.5

# MCP Server Ports
MCP_JIRA_PORT=8081
MCP_GIT_PORT=8082
MCP_BROWSER_PORT=8083
MCP_FILESYSTEM_PORT=8084
MCP_LLM_PORT=8085
MCP_KNOWLEDGE_PORT=8086
```

### File 7: `config.yaml.example`

```yaml
# AI Debugger Configuration (YAML)
# Environment variables can be referenced with ${VAR} or ${VAR:-default}

app:
  name: ${APP_NAME:-ai-debugger}
  env: ${APP_ENV:-development}
  debug: true

websocket:
  host: ${WS_HOST:-localhost}
  port: ${WS_PORT:-8080}

llm:
  provider: ${LLM_PROVIDER:-lm_studio}
  base_url: ${LLM_BASE_URL:-http://localhost:1234/v1}
  api_key: ${LLM_API_KEY:-lm-studio}
  model: ${LLM_MODEL:-local-model}
  settings:
    timeout: 60
    max_tokens: 4096
    temperature: 0.7

jira:
  url: ${JIRA_URL}
  username: ${JIRA_USERNAME}
  api_token: ${JIRA_API_TOKEN}
  project_key: ${JIRA_PROJECT_KEY:-BUG}

browser:
  type: chromium
  headless: false
  devtools: true
  timeout: 30000

debugging:
  pause_on_failure: 5000
  max_fix_attempts: 5
  breakpoint_count: 5

knowledge_base:
  path: data/fixes.json
  min_confidence: 0.5
```

### File 8: `tests/test_settings.py`

```python
"""Tests for settings module."""

import os
import pytest
from src.settings import Settings, get_settings, reload_settings
from src.config_loader import ConfigLoader, get_config, reset_config


class TestSettings:
    """Test Settings class."""
    
    def test_default_values(self):
        """Test default values are set."""
        settings = Settings()
        
        assert settings.WS_HOST == "localhost"
        assert settings.WS_PORT == 8080
        assert settings.LLM_PROVIDER == "lm_studio"
        assert settings.BROWSER_TYPE == "chromium"
    
    def test_env_override(self, monkeypatch):
        """Test environment variable override."""
        monkeypatch.setenv("WS_PORT", "9090")
        
        settings = reload_settings()
        assert settings.WS_PORT == 9090
    
    def test_get_ws_url(self):
        """Test WebSocket URL generation."""
        settings = Settings()
        assert settings.get_ws_url() == "ws://localhost:8080"
    
    def test_get_llm_config(self):
        """Test LLM config dict."""
        settings = Settings()
        config = settings.get_llm_config()
        
        assert "provider" in config
        assert "base_url" in config
        assert "model" in config


class TestConfigLoader:
    """Test ConfigLoader class."""
    
    def setup_method(self):
        """Reset config before each test."""
        reset_config()
    
    def test_env_substitution(self, tmp_path, monkeypatch):
        """Test environment variable substitution in YAML."""
        monkeypatch.setenv("TEST_VAR", "test_value")
        
        yaml_content = """
        test:
          value: ${TEST_VAR}
          with_default: ${MISSING:-default_value}
        """
        
        config_file = tmp_path / "config.yaml"
        config_file.write_text(yaml_content)
        
        loader = ConfigLoader(str(config_file))
        loader.load()
        
        assert loader.get("test.value") == "test_value"
        assert loader.get("test.with_default") == "default_value"
    
    def test_dot_notation(self, tmp_path):
        """Test dot notation access."""
        yaml_content = """
        level1:
          level2:
            value: nested
        """
        
        config_file = tmp_path / "config.yaml"
        config_file.write_text(yaml_content)
        
        loader = ConfigLoader(str(config_file))
        loader.load()
        
        assert loader.get("level1.level2.value") == "nested"
    
    def test_runtime_override(self):
        """Test runtime value setting."""
        loader = ConfigLoader()
        loader.load()
        
        loader.set("runtime.value", "set_at_runtime")
        assert loader.get("runtime.value") == "set_at_runtime"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
```

### File 9: `README.md`

```markdown
# Shared Configuration

Shared configuration package for AI Debugger workspace.

## Installation

```bash
pip install -e .
```

## Usage

### From Environment Variables

```python
from shared_config import get_settings

settings = get_settings()
print(settings.LLM_PROVIDER)  # "lm_studio"
print(settings.get_ws_url())  # "ws://localhost:8080"
```

### From YAML File

```python
from shared_config import get_config

config = get_config("config.yaml")
llm_model = config.get("llm.model", "default-model")
```

### Provider Configs

```python
from shared_config import get_settings, LLMProviderConfig

settings = get_settings()
llm_config = LLMProviderConfig.from_settings(settings)
```

## Configuration Priority

1. Runtime overrides (highest)
2. Environment variables
3. YAML config file
4. Default values (lowest)

## Testing

```bash
pytest tests/ -v
```
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` created
- [ ] `src/__init__.py` created with exports
- [ ] `src/settings.py` created with all settings
- [ ] `src/config_loader.py` created with YAML support
- [ ] `src/providers.py` created with provider configs
- [ ] `.env.example` created
- [ ] `config.yaml.example` created
- [ ] `tests/test_settings.py` created
- [ ] `README.md` created
- [ ] Package installs with `pip install -e .`
- [ ] All tests pass

---

## 🔍 VERIFICATION STEPS

```bash
cd shared-config

# Install package
pip install -e .

# Run tests
pytest tests/ -v

# Test import
python -c "from shared_config import get_settings; print(get_settings().LLM_PROVIDER)"
```

---

## 📣 COMPLETION NOTIFICATION

When this task is complete:
1. All verification steps pass
2. Package is installable
3. Update `prompts/index.md` - mark Task 1 as complete ✅
4. Proceed to Task 2: Base MCP Server

---

**Next Task**: `task_2_mcp_base_server.md`
