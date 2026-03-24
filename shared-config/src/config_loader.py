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
