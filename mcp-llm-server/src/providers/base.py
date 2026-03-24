"""
Base LLM Provider.

Abstract interface for LLM providers.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, AsyncIterator, Dict, List, Optional
from enum import Enum


class MessageRole(str, Enum):
    """Message roles."""
    SYSTEM = "system"
    USER = "user"
    ASSISTANT = "assistant"


@dataclass
class Message:
    """A chat message."""
    role: MessageRole
    content: str


@dataclass
class LLMResponse:
    """LLM response."""
    content: str
    model: str
    provider: str
    usage: Dict[str, int] = field(default_factory=dict)
    finish_reason: Optional[str] = None
    raw_response: Optional[Dict[str, Any]] = None


@dataclass
class LLMConfig:
    """LLM configuration."""
    base_url: str
    api_key: str
    default_model: str
    timeout: int = 60
    max_tokens: int = 4096
    temperature: float = 0.7


class BaseLLMProvider(ABC):
    """
    Abstract base class for LLM providers.
    
    All providers must implement:
    - complete(): Single completion
    - complete_stream(): Streaming completion
    - count_tokens(): Token counting
    """
    
    def __init__(self, config: LLMConfig):
        self.config = config
        self._client = None
    
    @property
    @abstractmethod
    def name(self) -> str:
        """Provider name."""
        pass
    
    @abstractmethod
    async def initialize(self):
        """Initialize the provider client."""
        pass
    
    @abstractmethod
    async def complete(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> LLMResponse:
        """Generate a completion."""
        pass
    
    @abstractmethod
    async def complete_stream(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        **kwargs,
    ) -> AsyncIterator[str]:
        """Generate a streaming completion."""
        pass
    
    async def count_tokens(self, text: str) -> int:
        """Estimate token count (approximate)."""
        # Simple estimation: ~4 chars per token
        return len(text) // 4
    
    async def close(self):
        """Cleanup resources."""
        pass
