# Task 7: LLM MCP Server Project

> **Objective**: Create an LLM MCP server for AI/ML model interactions.
> **Dependencies**: Task 2 (mcp-base-server)
> **Project Folder**: `mcp-llm-server/`
> **Estimated Time**: 45 minutes

---

## 🎯 TASK DESCRIPTION

Create an LLM MCP server that:
1. Provides unified interface for multiple LLM providers
2. Supports OpenAI, Anthropic, and LM Studio
3. Handles streaming responses
4. Manages token counting and rate limiting
5. Uses provider factory pattern for pluggability

---

## 📁 PROJECT STRUCTURE

```
mcp-llm-server/
├── src/
│   ├── __init__.py
│   ├── server.py
│   ├── providers/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── openai_provider.py
│   │   ├── anthropic_provider.py
│   │   └── lm_studio_provider.py
│   └── provider_factory.py
├── tests/
├── config/
│   └── llm.yaml
├── pyproject.toml
└── README.md
```

---

## 🛠️ KEY IMPLEMENTATION

### `config/llm.yaml`

```yaml
llm:
  default_provider: "lm_studio"
  
  providers:
    lm_studio:
      base_url: "${LM_STUDIO_URL:-http://localhost:1234/v1}"
      api_key: "${LM_STUDIO_API_KEY:-not-needed}"
      default_model: "local-model"
      timeout: 120
    
    openai:
      base_url: "https://api.openai.com/v1"
      api_key: "${OPENAI_API_KEY}"
      default_model: "gpt-4"
      timeout: 60
    
    anthropic:
      base_url: "https://api.anthropic.com/v1"
      api_key: "${ANTHROPIC_API_KEY}"
      default_model: "claude-3-opus-20240229"
      timeout: 60
  
  rate_limiting:
    enabled: true
    requests_per_minute: 60
    tokens_per_minute: 100000
```

### `src/providers/base.py`

```python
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
```

### `src/providers/lm_studio_provider.py`

```python
"""
LM Studio Provider.

Local LLM provider using LM Studio's OpenAI-compatible API.
"""

from typing import Any, AsyncIterator, Dict, List, Optional
import httpx
import structlog

from .base import BaseLLMProvider, LLMConfig, LLMResponse, Message

logger = structlog.get_logger()


class LMStudioProvider(BaseLLMProvider):
    """
    LM Studio LLM provider.
    
    Uses OpenAI-compatible API at localhost:1234/v1
    """
    
    @property
    def name(self) -> str:
        return "lm_studio"
    
    async def initialize(self):
        self._client = httpx.AsyncClient(
            base_url=self.config.base_url,
            timeout=self.config.timeout,
            headers={"Authorization": f"Bearer {self.config.api_key}"},
        )
        logger.info(f"LM Studio provider initialized: {self.config.base_url}")
    
    async def complete(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> LLMResponse:
        payload = {
            "model": model or self.config.default_model,
            "messages": [{"role": m.role.value, "content": m.content} for m in messages],
            "max_tokens": max_tokens or self.config.max_tokens,
            "temperature": temperature or self.config.temperature,
            **kwargs,
        }
        
        response = await self._client.post("/chat/completions", json=payload)
        response.raise_for_status()
        data = response.json()
        
        return LLMResponse(
            content=data["choices"][0]["message"]["content"],
            model=data.get("model", model),
            provider=self.name,
            usage=data.get("usage", {}),
            finish_reason=data["choices"][0].get("finish_reason"),
            raw_response=data,
        )
    
    async def complete_stream(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        **kwargs,
    ) -> AsyncIterator[str]:
        payload = {
            "model": model or self.config.default_model,
            "messages": [{"role": m.role.value, "content": m.content} for m in messages],
            "stream": True,
            **kwargs,
        }
        
        async with self._client.stream("POST", "/chat/completions", json=payload) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith("data: "):
                    data = line[6:]
                    if data == "[DONE]":
                        break
                    import json
                    chunk = json.loads(data)
                    if chunk["choices"][0].get("delta", {}).get("content"):
                        yield chunk["choices"][0]["delta"]["content"]
    
    async def close(self):
        if self._client:
            await self._client.aclose()
```

### `src/provider_factory.py`

```python
"""
LLM Provider Factory.

Creates provider instances based on configuration.
"""

from typing import Dict, Type
from .providers.base import BaseLLMProvider, LLMConfig
from .providers.lm_studio_provider import LMStudioProvider
# from .providers.openai_provider import OpenAIProvider
# from .providers.anthropic_provider import AnthropicProvider


class LLMProviderFactory:
    """
    Factory for creating LLM providers.
    
    Supports dynamic provider registration.
    """
    
    _providers: Dict[str, Type[BaseLLMProvider]] = {
        "lm_studio": LMStudioProvider,
        # "openai": OpenAIProvider,
        # "anthropic": AnthropicProvider,
    }
    
    @classmethod
    def register_provider(cls, name: str, provider_class: Type[BaseLLMProvider]):
        """Register a new provider."""
        cls._providers[name] = provider_class
    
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
```

### `src/server.py`

```python
"""
LLM MCP Server.
"""

from typing import Any, Dict, List, Optional
import structlog

from mcp_base_server import BaseMCPServer
from .providers.base import LLMConfig, Message, MessageRole
from .provider_factory import LLMProviderFactory

logger = structlog.get_logger()


class LLMMCPServer(BaseMCPServer):
    """
    MCP Server for LLM operations.
    
    Tools: llm_complete, llm_analyze, llm_generate_code, llm_list_providers
    """
    
    def __init__(
        self,
        provider_name: str = "lm_studio",
        provider_config: Optional[Dict[str, Any]] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(name="llm-mcp-server", version="1.0.0", config=config)
        
        # Create provider
        llm_config = LLMConfig(
            base_url=provider_config.get("base_url", "http://localhost:1234/v1"),
            api_key=provider_config.get("api_key", "not-needed"),
            default_model=provider_config.get("default_model", "local-model"),
            timeout=provider_config.get("timeout", 120),
        ) if provider_config else LLMConfig(
            base_url="http://localhost:1234/v1",
            api_key="not-needed",
            default_model="local-model",
        )
        
        self._provider = LLMProviderFactory.create(provider_name, llm_config)
    
    async def start(self):
        await super().start()
        await self._provider.initialize()
    
    async def stop(self):
        await self._provider.close()
        await super().stop()
    
    def _register_tools(self):
        self.add_tool(
            name="llm_complete",
            description="Send messages to LLM and get completion",
            input_schema={
                "type": "object",
                "properties": {
                    "messages": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {
                                "role": {"type": "string", "enum": ["system", "user", "assistant"]},
                                "content": {"type": "string"}
                            }
                        }
                    },
                    "model": {"type": "string"},
                    "max_tokens": {"type": "integer"},
                    "temperature": {"type": "number"}
                },
                "required": ["messages"]
            },
            handler=self._handle_complete,
        )
        
        self.add_tool(
            name="llm_analyze",
            description="Analyze content (code, logs, errors) with LLM",
            input_schema={
                "type": "object",
                "properties": {
                    "content": {"type": "string"},
                    "analysis_type": {
                        "type": "string",
                        "enum": ["error", "code_review", "root_cause", "suggestion"]
                    },
                    "context": {"type": "string"}
                },
                "required": ["content", "analysis_type"]
            },
            handler=self._handle_analyze,
        )
        
        self.add_tool(
            name="llm_generate_code",
            description="Generate code based on requirements",
            input_schema={
                "type": "object",
                "properties": {
                    "requirements": {"type": "string"},
                    "language": {"type": "string", "default": "javascript"},
                    "context": {"type": "string"}
                },
                "required": ["requirements"]
            },
            handler=self._handle_generate_code,
        )
        
        self.add_tool(
            name="llm_list_providers",
            description="List available LLM providers",
            input_schema={"type": "object", "properties": {}},
            handler=self._handle_list_providers,
        )
    
    async def _handle_complete(self, args: Dict[str, Any]) -> Dict[str, Any]:
        messages = [
            Message(role=MessageRole(m["role"]), content=m["content"])
            for m in args["messages"]
        ]
        
        response = await self._provider.complete(
            messages=messages,
            model=args.get("model"),
            max_tokens=args.get("max_tokens"),
            temperature=args.get("temperature"),
        )
        
        return {
            "content": response.content,
            "model": response.model,
            "provider": response.provider,
            "usage": response.usage,
        }
    
    async def _handle_analyze(self, args: Dict[str, Any]) -> Dict[str, Any]:
        analysis_type = args["analysis_type"]
        content = args["content"]
        context = args.get("context", "")
        
        prompts = {
            "error": f"Analyze this error and explain the root cause:\n\n{content}",
            "code_review": f"Review this code for issues:\n\n{content}",
            "root_cause": f"Perform root cause analysis:\n\n{content}",
            "suggestion": f"Suggest improvements:\n\n{content}",
        }
        
        messages = [
            Message(role=MessageRole.SYSTEM, content="You are an expert code analyst."),
            Message(role=MessageRole.USER, content=prompts[analysis_type]),
        ]
        
        if context:
            messages.insert(1, Message(role=MessageRole.USER, content=f"Context: {context}"))
        
        response = await self._provider.complete(messages=messages)
        
        return {
            "analysis": response.content,
            "analysis_type": analysis_type,
        }
    
    async def _handle_generate_code(self, args: Dict[str, Any]) -> Dict[str, Any]:
        requirements = args["requirements"]
        language = args.get("language", "javascript")
        context = args.get("context", "")
        
        messages = [
            Message(role=MessageRole.SYSTEM, content=f"You are an expert {language} developer."),
            Message(role=MessageRole.USER, content=f"Generate {language} code for: {requirements}\n\n{context}"),
        ]
        
        response = await self._provider.complete(messages=messages)
        
        return {
            "code": response.content,
            "language": language,
        }
    
    async def _handle_list_providers(self, args: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "providers": LLMProviderFactory.available_providers(),
            "current": self._provider.name,
        }
```

---

## ✅ COMPLETION CHECKLIST

- [ ] `pyproject.toml` with httpx, structlog dependencies
- [ ] `config/llm.yaml` with provider settings
- [ ] `src/providers/base.py` with abstract provider
- [ ] `src/providers/lm_studio_provider.py` implemented
- [ ] `src/provider_factory.py` with factory pattern
- [ ] `src/server.py` with all tools
- [ ] Tests passing
- [ ] LM Studio connection verified

---

## 🔍 VERIFICATION

```bash
cd mcp-llm-server
pip install -e .
pytest tests/ -v
# Ensure LM Studio is running at localhost:1234
python -c "from mcp_llm_server import LLMMCPServer; print('OK')"
```

---

**Next Task**: `task_8_mcp_knowledge_server.md`
