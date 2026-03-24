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
