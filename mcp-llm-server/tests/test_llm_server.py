"""Tests for LLM MCP Server."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from pathlib import Path
import sys

# Add parent paths
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
sys.path.insert(0, str(base_server_path))
sys.path.insert(0, str(shared_config_path))
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.providers.base import BaseLLMProvider, LLMConfig, LLMResponse, Message, MessageRole
from src.providers.lm_studio_provider import LMStudioProvider
from src.provider_factory import LLMProviderFactory
from src.server import LLMMCPServer


class TestLLMConfig:
    """Tests for LLMConfig."""
    
    def test_config_creation(self):
        """Test config creation with defaults."""
        config = LLMConfig(
            base_url="http://localhost:1234/v1",
            api_key="test-key",
            default_model="test-model",
        )
        assert config.base_url == "http://localhost:1234/v1"
        assert config.api_key == "test-key"
        assert config.default_model == "test-model"
        assert config.timeout == 60
        assert config.max_tokens == 4096
        assert config.temperature == 0.7


class TestMessage:
    """Tests for Message."""
    
    def test_message_creation(self):
        """Test message creation."""
        msg = Message(role=MessageRole.USER, content="Hello")
        assert msg.role == MessageRole.USER
        assert msg.content == "Hello"
    
    def test_message_roles(self):
        """Test message role values."""
        assert MessageRole.SYSTEM.value == "system"
        assert MessageRole.USER.value == "user"
        assert MessageRole.ASSISTANT.value == "assistant"


class TestLLMResponse:
    """Tests for LLMResponse."""
    
    def test_response_creation(self):
        """Test response creation."""
        response = LLMResponse(
            content="Hello, world!",
            model="test-model",
            provider="lm_studio",
        )
        assert response.content == "Hello, world!"
        assert response.model == "test-model"
        assert response.provider == "lm_studio"
        assert response.usage == {}


class TestLMStudioProvider:
    """Tests for LMStudioProvider."""
    
    def test_provider_name(self):
        """Test provider name."""
        config = LLMConfig(
            base_url="http://localhost:1234/v1",
            api_key="test",
            default_model="test-model",
        )
        provider = LMStudioProvider(config)
        assert provider.name == "lm_studio"
    
    @pytest.mark.asyncio
    async def test_token_counting(self):
        """Test token estimation."""
        config = LLMConfig(
            base_url="http://localhost:1234/v1",
            api_key="test",
            default_model="test-model",
        )
        provider = LMStudioProvider(config)
        
        # ~4 chars per token
        tokens = await provider.count_tokens("Hello, world!")
        assert tokens == 3  # 13 chars / 4 = 3


class TestLLMProviderFactory:
    """Tests for LLMProviderFactory."""
    
    def test_available_providers(self):
        """Test listing available providers."""
        providers = LLMProviderFactory.available_providers()
        assert "lm_studio" in providers
    
    def test_create_provider(self):
        """Test creating a provider."""
        config = LLMConfig(
            base_url="http://localhost:1234/v1",
            api_key="test",
            default_model="test-model",
        )
        provider = LLMProviderFactory.create("lm_studio", config)
        assert isinstance(provider, LMStudioProvider)
        assert provider.name == "lm_studio"
    
    def test_create_unknown_provider(self):
        """Test creating unknown provider raises error."""
        config = LLMConfig(
            base_url="http://localhost:1234/v1",
            api_key="test",
            default_model="test-model",
        )
        with pytest.raises(ValueError, match="Unknown provider"):
            LLMProviderFactory.create("unknown_provider", config)


class TestLLMMCPServer:
    """Tests for LLMMCPServer."""
    
    def test_server_creation(self):
        """Test server creation."""
        server = LLMMCPServer(
            provider_name="lm_studio",
            provider_config={
                "base_url": "http://localhost:1234/v1",
                "api_key": "test",
                "default_model": "test-model",
            }
        )
        assert server.name == "llm-mcp-server"
        assert server.version == "1.0.0"
    
    @pytest.mark.asyncio
    async def test_server_has_tools(self):
        """Test server has all LLM tools."""
        server = LLMMCPServer(
            provider_name="lm_studio",
            provider_config={
                "base_url": "http://localhost:1234/v1",
                "api_key": "test",
                "default_model": "test-model",
            }
        )
        
        # Mock provider initialization
        server._provider.initialize = AsyncMock()
        await server.start()
        
        expected_tools = [
            "llm_complete",
            "llm_analyze",
            "llm_generate_code",
            "llm_list_providers",
        ]
        
        tool_names = server.get_tool_names()
        for tool in expected_tools:
            assert tool in tool_names, f"Missing tool: {tool}"
        
        server._provider.close = AsyncMock()
        await server.stop()
    
    @pytest.mark.asyncio
    async def test_handle_list_providers(self):
        """Test list providers handler."""
        server = LLMMCPServer(
            provider_name="lm_studio",
            provider_config={
                "base_url": "http://localhost:1234/v1",
                "api_key": "test",
                "default_model": "test-model",
            }
        )
        
        result = await server._handle_list_providers({})
        
        assert result["success"] is True
        assert "lm_studio" in result["providers"]
        assert result["current"] == "lm_studio"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
