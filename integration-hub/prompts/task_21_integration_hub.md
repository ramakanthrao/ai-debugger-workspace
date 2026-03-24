# Task 21: Integration Hub Implementation

> **Project**: `integration-hub/`
> **Purpose**: Wire all MCP servers and components together
> **Dependencies**: ALL previous tasks (16-20)
> **Estimated Time**: 60 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] All MCP servers (Tasks 2-8) completed
- [ ] All layers (Tasks 9-11, 16-17) completed
- [ ] Healing and Debugging engines (Tasks 18-19) completed
- [ ] AI Sidecar Agent (Task 15) completed
- [ ] `integration-hub/` folder exists

### Sub-Tasks
- [ ] **21.1**: Create MCP Hub connector for all servers
- [ ] **21.2**: Wire layers to MCP Hub
- [ ] **21.3**: Create main entry point with CLI
- [ ] **21.4**: Implement end-to-end workflow

### Verification
- [ ] All MCP servers accessible via hub
- [ ] Layers communicate through MCP
- [ ] End-to-end workflow completes successfully
- [ ] CLI provides all necessary commands

---

## 🎯 OBJECTIVE

Create the central integration hub that:
1. Connects all MCP servers into a unified interface
2. Wires layers to use MCP for communication
3. Provides a main entry point for the entire system
4. Orchestrates the end-to-end debugging workflow

---

## 📁 FILE STRUCTURE

```
integration-hub/
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── integration_hub/
│       ├── __init__.py
│       ├── mcp_hub.py          # MCP server hub
│       ├── layer_wiring.py     # Layer integration
│       ├── main.py             # CLI entry point
│       └── workflows/
│           ├── __init__.py
│           ├── debug_bug.py    # Debug bug workflow
│           └── full_cycle.py   # Full 9-phase workflow
└── tests/
    ├── __init__.py
    └── test_integration.py
```

---

## 🔧 IMPLEMENTATION

### 21.1 MCP Hub (src/integration_hub/mcp_hub.py)

```python
"""
MCP Hub - Central coordinator for all MCP servers.

Provides unified access to all MCP servers:
- JIRA MCP Server
- Git MCP Server
- Browser CDP MCP Server
- Filesystem MCP Server
- LLM MCP Server
- Knowledge Base MCP Server
"""

from typing import Any, Dict, Optional
import asyncio
import logging

logger = logging.getLogger(__name__)


class MCPHub:
    """
    Central hub for all MCP server communication.
    
    Usage:
        hub = MCPHub()
        await hub.initialize()
        result = await hub.call_tool("jira", "jira_get_issue", {"issue_key": "BUG-123"})
    """
    
    def __init__(self, config: Optional[Dict] = None):
        self.config = config or {}
        self.servers: Dict[str, Any] = {}
        self.initialized = False
    
    async def initialize(self):
        """Initialize all MCP servers."""
        logger.info("Initializing MCP Hub...")
        
        # Import and initialize each MCP server
        try:
            from mcp_jira_server import JiraMCPServer
            self.servers["jira"] = JiraMCPServer()
            logger.info("  ✓ JIRA MCP Server")
        except ImportError:
            logger.warning("  ✗ JIRA MCP Server not available")
        
        try:
            from mcp_git_server import GitMCPServer
            self.servers["git"] = GitMCPServer()
            logger.info("  ✓ Git MCP Server")
        except ImportError:
            logger.warning("  ✗ Git MCP Server not available")
        
        try:
            from mcp_browser_server import BrowserMCPServer
            self.servers["browser"] = BrowserMCPServer()
            logger.info("  ✓ Browser CDP MCP Server")
        except ImportError:
            logger.warning("  ✗ Browser CDP MCP Server not available")
        
        try:
            from mcp_filesystem_server import FilesystemMCPServer
            self.servers["filesystem"] = FilesystemMCPServer()
            logger.info("  ✓ Filesystem MCP Server")
        except ImportError:
            logger.warning("  ✗ Filesystem MCP Server not available")
        
        try:
            from mcp_llm_server import LLMMCPServer
            self.servers["llm"] = LLMMCPServer()
            logger.info("  ✓ LLM MCP Server")
        except ImportError:
            logger.warning("  ✗ LLM MCP Server not available")
        
        try:
            from mcp_knowledge_server import KnowledgeMCPServer
            self.servers["knowledge"] = KnowledgeMCPServer()
            logger.info("  ✓ Knowledge Base MCP Server")
        except ImportError:
            logger.warning("  ✗ Knowledge Base MCP Server not available")
        
        self.initialized = True
        logger.info(f"MCP Hub initialized with {len(self.servers)} servers")
    
    async def call_tool(
        self, 
        server: str, 
        tool_name: str, 
        arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Call a tool on the specified MCP server.
        
        Args:
            server: Server name (jira, git, browser, etc.)
            tool_name: Tool name to call
            arguments: Tool arguments
        
        Returns:
            Tool result
        """
        if not self.initialized:
            raise RuntimeError("MCP Hub not initialized")
        
        if server not in self.servers:
            raise ValueError(f"Unknown server: {server}")
        
        srv = self.servers[server]
        
        # Build MCP message
        message = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            }
        }
        
        # Send to server
        response = await srv.handle_message(message)
        
        if "error" in response:
            raise Exception(response["error"]["message"])
        
        return response.get("result", {})
    
    async def list_tools(self, server: str) -> list:
        """List available tools on a server."""
        if server not in self.servers:
            raise ValueError(f"Unknown server: {server}")
        
        srv = self.servers[server]
        message = {
            "jsonrpc": "2.0",
            "id": 1,
            "method": "tools/list",
            "params": {}
        }
        
        response = await srv.handle_message(message)
        return response.get("result", {}).get("tools", [])
    
    async def get_server_status(self) -> Dict[str, bool]:
        """Get status of all servers."""
        return {
            name: server is not None
            for name, server in self.servers.items()
        }
    
    async def shutdown(self):
        """Shutdown all servers."""
        logger.info("Shutting down MCP Hub...")
        for name, server in self.servers.items():
            if hasattr(server, "shutdown"):
                await server.shutdown()
            logger.debug(f"  Shutdown: {name}")
        self.servers.clear()
        self.initialized = False
```

### 21.2 Layer Wiring (src/integration_hub/layer_wiring.py)

```python
"""
Layer Wiring - Connects all layers to MCP Hub.

Provides a unified interface to the cognitive architecture:
- Sensory Layer (data collection)
- Brain Layer (LLM reasoning)
- Action Layer (execution)
- Reflex Layer (fast responses)
- Memory Layer (persistence)
"""

from typing import Any, Dict, Optional
import logging

from .mcp_hub import MCPHub

logger = logging.getLogger(__name__)


class LayerStack:
    """
    Integrated stack of all cognitive layers.
    
    Wires layers to use MCP Hub for:
    - Sensory: JIRA, Browser, Git access
    - Brain: LLM reasoning
    - Action: Browser, Filesystem actions
    - Memory: Knowledge base persistence
    """
    
    def __init__(self, mcp_hub: MCPHub):
        self.mcp = mcp_hub
        self.layers: Dict[str, Any] = {}
        self.initialized = False
    
    async def initialize(self):
        """Initialize all layers with MCP hub."""
        logger.info("Initializing Layer Stack...")
        
        # Import and initialize layers
        try:
            from layer_sensory import SensoryLayer
            self.layers["sensory"] = SensoryLayer(self.mcp)
            logger.info("  ✓ Sensory Layer")
        except ImportError:
            logger.warning("  ✗ Sensory Layer not available")
        
        try:
            from layer_brain import BrainLayer
            self.layers["brain"] = BrainLayer()
            logger.info("  ✓ Brain Layer")
        except ImportError:
            logger.warning("  ✗ Brain Layer not available")
        
        try:
            from layer_action import ActionLayer
            self.layers["action"] = ActionLayer(self.mcp)
            logger.info("  ✓ Action Layer")
        except ImportError:
            logger.warning("  ✗ Action Layer not available")
        
        try:
            from layer_reflex import ReflexLayer
            self.layers["reflex"] = ReflexLayer()
            logger.info("  ✓ Reflex Layer")
        except ImportError:
            logger.warning("  ✗ Reflex Layer not available")
        
        try:
            from layer_memory import MemoryLayer
            self.layers["memory"] = MemoryLayer()
            await self.layers["memory"].initialize()
            logger.info("  ✓ Memory Layer")
        except ImportError:
            logger.warning("  ✗ Memory Layer not available")
        
        self.initialized = True
        logger.info(f"Layer Stack initialized with {len(self.layers)} layers")
    
    @property
    def sensory(self):
        return self.layers.get("sensory")
    
    @property
    def brain(self):
        return self.layers.get("brain")
    
    @property
    def action(self):
        return self.layers.get("action")
    
    @property
    def reflex(self):
        return self.layers.get("reflex")
    
    @property
    def memory(self):
        return self.layers.get("memory")
    
    async def sense(self, bug_id: str) -> Dict[str, Any]:
        """Gather all sensory data for a bug."""
        if self.sensory:
            return await self.sensory.gather_all(bug_id)
        return {}
    
    async def think(self, sensory_data: Dict) -> Dict[str, Any]:
        """Analyze data with brain layer."""
        if self.brain:
            return await self.brain.analyze_failure(sensory_data)
        return {}
    
    async def act(self, action_type: str, params: Dict) -> Dict[str, Any]:
        """Execute an action."""
        if self.action:
            return await self.action.execute(action_type, params)
        return {}
    
    async def quick_fix(self, error_message: str) -> Optional[Dict]:
        """Try to get a quick fix from reflex layer."""
        if self.reflex:
            return self.reflex.get_quick_fix(error_message)
        return None
    
    async def remember(
        self, 
        issue: str, 
        solution: str, 
        fix_type: str
    ) -> str:
        """Store a fix in memory."""
        if self.memory:
            return await self.memory.store_fix(issue, solution, fix_type)
        return ""
    
    async def recall(self, error_pattern: str) -> Optional[Dict]:
        """Recall a known fix from memory."""
        if self.memory:
            return await self.memory.suggest_fix(error_pattern)
        return None
```

### 21.3 Main Entry Point (src/integration_hub/main.py)

```python
"""
Main Entry Point - CLI for AI Debugger.

Commands:
- debug <bug_id>: Debug a specific bug
- sidecar: Start the AI sidecar agent
- workflow <bug_id>: Run full 9-phase workflow
- status: Show system status
"""

import asyncio
import argparse
import logging
import sys

from .mcp_hub import MCPHub
from .layer_wiring import LayerStack
from .workflows.debug_bug import debug_bug_workflow
from .workflows.full_cycle import full_cycle_workflow

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)


class AIDebugger:
    """Main AI Debugger orchestrator."""
    
    def __init__(self):
        self.mcp_hub = MCPHub()
        self.layer_stack: Optional[LayerStack] = None
        self.sidecar = None
    
    async def initialize(self):
        """Initialize all components."""
        logger.info("=" * 60)
        logger.info("AI DEBUGGER - Initializing")
        logger.info("=" * 60)
        
        # Initialize MCP Hub
        await self.mcp_hub.initialize()
        
        # Initialize Layer Stack
        self.layer_stack = LayerStack(self.mcp_hub)
        await self.layer_stack.initialize()
        
        logger.info("AI Debugger ready!")
    
    async def debug_bug(self, bug_id: str) -> Dict:
        """Debug a specific bug."""
        logger.info(f"Debugging bug: {bug_id}")
        return await debug_bug_workflow(
            bug_id=bug_id,
            mcp_hub=self.mcp_hub,
            layers=self.layer_stack
        )
    
    async def run_workflow(self, bug_id: str) -> Dict:
        """Run full 9-phase workflow."""
        logger.info(f"Running full workflow for: {bug_id}")
        return await full_cycle_workflow(
            bug_id=bug_id,
            mcp_hub=self.mcp_hub,
            layers=self.layer_stack
        )
    
    async def start_sidecar(self):
        """Start the AI sidecar agent."""
        try:
            from ai_sidecar_agent import AISidecarAgent
            self.sidecar = AISidecarAgent()
            await self.sidecar.start()
        except ImportError:
            # Try debug-aware agent
            from debug_aware_agent import DebugAwareSidecarAgent
            self.sidecar = DebugAwareSidecarAgent()
            await self.sidecar.start()
    
    async def get_status(self) -> Dict:
        """Get system status."""
        return {
            "mcp_hub": await self.mcp_hub.get_server_status(),
            "layers": {
                name: layer is not None
                for name, layer in self.layer_stack.layers.items()
            } if self.layer_stack else {},
            "sidecar": self.sidecar is not None
        }
    
    async def shutdown(self):
        """Shutdown all components."""
        logger.info("Shutting down AI Debugger...")
        await self.mcp_hub.shutdown()


async def main():
    parser = argparse.ArgumentParser(
        description="AI Debugger - Intelligent UI Automation Debugging"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Debug command
    debug_parser = subparsers.add_parser("debug", help="Debug a specific bug")
    debug_parser.add_argument("bug_id", help="Bug ID (e.g., BUG-123)")
    
    # Workflow command
    workflow_parser = subparsers.add_parser("workflow", help="Run full 9-phase workflow")
    workflow_parser.add_argument("bug_id", help="Bug ID (e.g., BUG-123)")
    
    # Sidecar command
    subparsers.add_parser("sidecar", help="Start AI sidecar agent")
    
    # Status command
    subparsers.add_parser("status", help="Show system status")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    debugger = AIDebugger()
    
    try:
        await debugger.initialize()
        
        if args.command == "debug":
            result = await debugger.debug_bug(args.bug_id)
            print(f"\nResult: {result}")
        
        elif args.command == "workflow":
            result = await debugger.run_workflow(args.bug_id)
            print(f"\nResult: {result}")
        
        elif args.command == "sidecar":
            await debugger.start_sidecar()
        
        elif args.command == "status":
            status = await debugger.get_status()
            print("\n=== AI Debugger Status ===")
            print(f"MCP Servers: {status['mcp_hub']}")
            print(f"Layers: {status['layers']}")
            print(f"Sidecar: {'Running' if status['sidecar'] else 'Stopped'}")
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    finally:
        await debugger.shutdown()


def cli():
    """CLI entry point."""
    asyncio.run(main())


if __name__ == "__main__":
    cli()
```

### 21.4 Debug Bug Workflow (src/integration_hub/workflows/debug_bug.py)

```python
"""Debug Bug Workflow - Simple debugging workflow."""

from typing import Any, Dict
import logging

logger = logging.getLogger(__name__)


async def debug_bug_workflow(
    bug_id: str,
    mcp_hub,
    layers
) -> Dict[str, Any]:
    """
    Simple debug workflow for a single bug.
    
    Steps:
    1. Fetch bug from JIRA
    2. Generate Playwright script
    3. Execute with healing
    4. Report results
    """
    logger.info(f"=== DEBUG BUG WORKFLOW: {bug_id} ===")
    
    result = {
        "bug_id": bug_id,
        "success": False,
        "steps": []
    }
    
    try:
        # Step 1: Sense - Get bug info
        logger.info("Step 1: Fetching bug information...")
        sensory_data = await layers.sense(bug_id)
        result["steps"].append({"step": 1, "name": "sense", "success": True})
        
        # Step 2: Quick check - Try reflex fix first
        if sensory_data.get("error_message"):
            quick_fix = await layers.quick_fix(sensory_data["error_message"])
            if quick_fix and quick_fix.get("confidence", 0) > 0.8:
                logger.info("Found high-confidence reflex fix")
                result["quick_fix"] = quick_fix
        
        # Step 3: Think - Analyze with brain
        logger.info("Step 2: Analyzing with LLM...")
        analysis = await layers.think(sensory_data)
        result["steps"].append({"step": 2, "name": "think", "success": True})
        
        # Step 4: Act - Execute test with healing
        logger.info("Step 3: Executing test...")
        # This would call the test runner with healing
        
        result["success"] = True
        result["analysis"] = analysis
        
    except Exception as e:
        logger.error(f"Workflow failed: {e}")
        result["error"] = str(e)
    
    return result
```

---

## ✅ COMPLETION CHECKLIST

- [ ] All files created in `integration-hub/`
- [ ] MCPHub connects to all MCP servers
- [ ] LayerStack wires all cognitive layers
- [ ] CLI provides debug, workflow, sidecar, status commands
- [ ] End-to-end workflow completes
- [ ] Graceful shutdown works

---

## 🔗 INTEGRATION POINTS

**Integrates:**
- Tasks 2-8: All MCP Servers
- Tasks 9-11, 16-17: All Layers
- Task 15: AI Sidecar Agent
- Task 20: Debug-Aware Agent (optional)

**Used By:**
- Task 22 (Testing & Deployment) - Integration tests
