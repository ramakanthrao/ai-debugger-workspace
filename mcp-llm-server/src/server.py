"""
LLM MCP Server.

Extends BaseMCPServer with LLM operations.
"""

from typing import Any, Dict, Optional
from pathlib import Path
import sys
import structlog

# Add parent paths for cross-project imports during development
base_server_path = Path(__file__).parent.parent.parent / "mcp-base-server"
shared_config_path = Path(__file__).parent.parent.parent / "shared-config"
if base_server_path.exists():
    sys.path.insert(0, str(base_server_path))
if shared_config_path.exists():
    sys.path.insert(0, str(shared_config_path))

from src.base_server import BaseMCPServer
from src.settings import get_settings

from .providers.base import LLMConfig, Message, MessageRole
from .provider_factory import LLMProviderFactory

logger = structlog.get_logger()


class LLMMCPServer(BaseMCPServer):
    """
    MCP Server for LLM operations.
    
    Tools:
    - llm_complete: Send messages to LLM and get completion
    - llm_analyze: Analyze content (code, logs, errors) with LLM
    - llm_generate_code: Generate code based on requirements
    - llm_list_providers: List available LLM providers
    """
    
    def __init__(
        self,
        provider_name: Optional[str] = None,
        provider_config: Optional[Dict[str, Any]] = None,
        config: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(name="llm-mcp-server", version="1.0.0", config=config)
        
        settings = get_settings()
        
        # Use settings if no explicit config provided
        if provider_config is None:
            provider_config = {
                "base_url": settings.LLM_BASE_URL,
                "api_key": settings.LLM_API_KEY,
                "default_model": settings.LLM_MODEL,
                "timeout": settings.LLM_TIMEOUT,
                "max_tokens": settings.LLM_MAX_TOKENS,
                "temperature": settings.LLM_TEMPERATURE,
            }
        
        llm_config = LLMConfig(
            base_url=provider_config.get("base_url", "http://localhost:1234/v1"),
            api_key=provider_config.get("api_key", "not-needed"),
            default_model=provider_config.get("default_model", "local-model"),
            timeout=provider_config.get("timeout", 120),
            max_tokens=provider_config.get("max_tokens", 4096),
            temperature=provider_config.get("temperature", 0.7),
        )
        
        provider = provider_name or settings.LLM_PROVIDER.replace("-", "_")
        self._provider = LLMProviderFactory.create(provider, llm_config)
    
    async def start(self):
        """Start server and initialize provider."""
        await super().start()
        await self._provider.initialize()
        logger.info("LLM provider initialized", provider=self._provider.name)
    
    async def stop(self):
        """Stop server and close provider."""
        await self._provider.close()
        await super().stop()
    
    def _register_tools(self):
        """Register LLM tools."""
        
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
                            },
                            "required": ["role", "content"]
                        },
                        "description": "Chat messages"
                    },
                    "model": {"type": "string", "description": "Model to use (optional)"},
                    "max_tokens": {"type": "integer", "description": "Max tokens in response"},
                    "temperature": {"type": "number", "description": "Temperature (0-2)"}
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
                    "content": {"type": "string", "description": "Content to analyze"},
                    "analysis_type": {
                        "type": "string",
                        "enum": ["error", "code_review", "root_cause", "suggestion"],
                        "description": "Type of analysis"
                    },
                    "context": {"type": "string", "description": "Additional context"}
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
                    "requirements": {"type": "string", "description": "What the code should do"},
                    "language": {"type": "string", "default": "python", "description": "Programming language"},
                    "context": {"type": "string", "description": "Additional context or existing code"}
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
        """Handle LLM completion request."""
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
            "success": True,
            "content": response.content,
            "model": response.model,
            "provider": response.provider,
            "usage": response.usage,
        }
    
    async def _handle_analyze(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle analysis request."""
        analysis_type = args["analysis_type"]
        content = args["content"]
        context = args.get("context", "")
        
        prompts = {
            "error": f"Analyze this error and explain the root cause:\n\n{content}",
            "code_review": f"Review this code for issues, bugs, and improvements:\n\n{content}",
            "root_cause": f"Perform root cause analysis on this issue:\n\n{content}",
            "suggestion": f"Suggest improvements for:\n\n{content}",
        }
        
        messages = [
            Message(role=MessageRole.SYSTEM, content="You are an expert code analyst and debugger."),
        ]
        
        if context:
            messages.append(Message(role=MessageRole.USER, content=f"Context: {context}"))
        
        messages.append(Message(role=MessageRole.USER, content=prompts[analysis_type]))
        
        response = await self._provider.complete(messages=messages)
        
        return {
            "success": True,
            "analysis": response.content,
            "analysis_type": analysis_type,
        }
    
    async def _handle_generate_code(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle code generation request."""
        requirements = args["requirements"]
        language = args.get("language", "python")
        context = args.get("context", "")
        
        prompt = f"Generate {language} code for the following requirements:\n\n{requirements}"
        if context:
            prompt += f"\n\nExisting context/code:\n{context}"
        
        messages = [
            Message(role=MessageRole.SYSTEM, content=f"You are an expert {language} developer. Generate clean, well-documented code."),
            Message(role=MessageRole.USER, content=prompt),
        ]
        
        response = await self._provider.complete(messages=messages)
        
        return {
            "success": True,
            "code": response.content,
            "language": language,
        }
    
    async def _handle_list_providers(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """Handle list providers request."""
        return {
            "success": True,
            "providers": LLMProviderFactory.available_providers(),
            "current": self._provider.name,
        }
