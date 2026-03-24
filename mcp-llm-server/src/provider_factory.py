"""
LLM Provider Factory.

Creates provider instances based on configuration.
"""

from typing import Dict, Type
import structlog

from .providers.base import BaseLLMProvider, LLMConfig
from .providers.lm_studio_provider import LMStudioProvider

logger = structlog.get_logger()


class LLMProviderFactory:
    """
    Factory for creating LLM providers.
    
    Supports dynamic provider registration.
    """
    
    _providers: Dict[str, Type[BaseLLMProvider]] = {
        "lm_studio": LMStudioProvider,
    }
    
    @classmethod
    def register_provider(cls, name: str, provider_class: Type[BaseLLMProvider]):
        """Register a new provider."""
        cls._providers[name] = provider_class
        logger.info("Provider registered", name=name)
    
    @classmethod
    def create(cls, name: str, config: LLMConfig) -> BaseLLMProvider:
        """Create a provider instance."""
        if name not in cls._providers:
            raise ValueError(f"Unknown provider: {name}. Available: {list(cls._providers.keys())}")
        return cls._providers[name](config)
    
    @classmethod
    def available_providers(cls) -> list:
        """List available providers."""
        return list(cls._providers.keys())
