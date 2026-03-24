"""
LM Studio Provider.

Local LLM provider using LM Studio's OpenAI-compatible API.
"""

from typing import Any, AsyncIterator, Dict, List, Optional
import json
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
        """Initialize the HTTP client."""
        self._client = httpx.AsyncClient(
            base_url=self.config.base_url,
            timeout=self.config.timeout,
            headers={"Authorization": f"Bearer {self.config.api_key}"},
        )
        logger.info("LM Studio provider initialized", base_url=self.config.base_url)
    
    async def complete(
        self,
        messages: List[Message],
        model: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        **kwargs,
    ) -> LLMResponse:
        """Generate a completion."""
        payload = {
            "model": model or self.config.default_model,
            "messages": [{"role": m.role.value, "content": m.content} for m in messages],
            "max_tokens": max_tokens or self.config.max_tokens,
            "temperature": temperature if temperature is not None else self.config.temperature,
            **kwargs,
        }
        
        response = await self._client.post("/chat/completions", json=payload)
        response.raise_for_status()
        data = response.json()
        
        return LLMResponse(
            content=data["choices"][0]["message"]["content"],
            model=data.get("model", model or self.config.default_model),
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
        """Generate a streaming completion."""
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
                    chunk = json.loads(data)
                    delta = chunk["choices"][0].get("delta", {})
                    if delta.get("content"):
                        yield delta["content"]
    
    async def close(self):
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            logger.info("LM Studio provider closed")
