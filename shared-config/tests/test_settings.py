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
