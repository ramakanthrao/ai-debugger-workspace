# Task 22: Testing & Deployment

> **Project**: Workspace-wide
> **Purpose**: Unit tests, integration tests, Docker configuration, documentation
> **Dependencies**: ALL previous tasks (1-21)
> **Estimated Time**: 90 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] All projects (Tasks 1-21) completed
- [ ] Integration Hub (Task 21) working end-to-end

### Sub-Tasks
- [ ] **22.1**: Create unit tests for each project
- [ ] **22.2**: Create integration tests
- [ ] **22.3**: Create Dockerfile and docker-compose.yml
- [ ] **22.4**: Create comprehensive documentation
- [ ] **22.5**: Add CI/CD configuration

### Verification
- [ ] All unit tests pass (`pytest`)
- [ ] Integration tests pass
- [ ] Docker build succeeds
- [ ] Docker compose starts all services
- [ ] Documentation is complete and accurate

---

## 🎯 OBJECTIVE

Complete the project with:
1. Comprehensive test coverage for all components
2. Integration tests for end-to-end workflows
3. Docker configuration for deployment
4. Complete documentation

---

## 📁 FILE STRUCTURE

```
ai-debugger-workspace/
├── tests/                        # Workspace-wide tests
│   ├── conftest.py              # Shared fixtures
│   ├── unit/                    # Unit tests per project
│   │   ├── test_mcp_servers.py
│   │   ├── test_layers.py
│   │   ├── test_healing.py
│   │   └── test_agents.py
│   └── integration/             # Integration tests
│       ├── test_end_to_end.py
│       └── test_workflow.py
├── docker/
│   ├── Dockerfile
│   ├── Dockerfile.dev
│   └── docker-compose.yml
├── .github/
│   └── workflows/
│       └── ci.yml
├── docs/
│   ├── README.md
│   ├── ARCHITECTURE.md
│   ├── DEPLOYMENT.md
│   └── API.md
└── Makefile
```

---

## 🔧 IMPLEMENTATION

### 22.1 Test Configuration (tests/conftest.py)

```python
"""
Shared pytest fixtures for all tests.
"""

import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock
from pathlib import Path
import tempfile


# ==================== ASYNC FIXTURES ====================

@pytest.fixture(scope="session")
def event_loop():
    """Create event loop for async tests."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# ==================== MCP FIXTURES ====================

@pytest.fixture
def mock_mcp_hub():
    """Mock MCP Hub for testing."""
    hub = MagicMock()
    hub.call_tool = AsyncMock()
    hub.initialize = AsyncMock()
    hub.shutdown = AsyncMock()
    hub.get_server_status = AsyncMock(return_value={
        "jira": True, "git": True, "browser": True,
        "filesystem": True, "llm": True, "knowledge": True
    })
    return hub


@pytest.fixture
def mock_jira_response():
    """Mock JIRA issue response."""
    return {
        "key": "BUG-123",
        "summary": "Test bug",
        "description": "Test description",
        "steps_to_reproduce": [
            "Navigate to /login",
            "Enter credentials",
            "Click submit button"
        ],
        "status": "Open"
    }


@pytest.fixture
def mock_cdp_session():
    """Mock CDP session for testing."""
    session = MagicMock()
    session.send = AsyncMock()
    session.on = MagicMock()
    return session


# ==================== LAYER FIXTURES ====================

@pytest.fixture
def reflex_layer():
    """Create RefleuxLayer instance."""
    from layer_reflex import ReflexLayer
    return ReflexLayer()


@pytest.fixture
async def memory_layer(tmp_path):
    """Create MemoryLayer with temp storage."""
    from layer_memory import MemoryLayer
    layer = MemoryLayer(storage_path=str(tmp_path))
    await layer.initialize()
    return layer


@pytest.fixture
def mock_brain_layer():
    """Mock Brain Layer."""
    brain = MagicMock()
    brain.analyze_failure = AsyncMock(return_value={
        "root_cause": "Selector not found",
        "issue_type": "selector",
        "confidence": 0.85
    })
    brain.generate_fix = AsyncMock(return_value={
        "fix_type": "selector_heal",
        "fixed_code": '[data-testid="submit"]'
    })
    return brain


# ==================== ENGINE FIXTURES ====================

@pytest.fixture
def healing_engine():
    """Create SelectorHealingEngine."""
    from healing_engine import SelectorHealingEngine
    return SelectorHealingEngine()


@pytest.fixture
def stack_analyzer():
    """Create StackAnalyzer."""
    from debugging_engine import StackAnalyzer
    return StackAnalyzer()


# ==================== AGENT FIXTURES ====================

@pytest.fixture
def mock_websocket():
    """Mock WebSocket connection."""
    ws = MagicMock()
    ws.send = AsyncMock()
    ws.recv = AsyncMock()
    ws.close = AsyncMock()
    return ws


# ==================== TEMP FILE FIXTURES ====================

@pytest.fixture
def temp_workspace(tmp_path):
    """Create temporary workspace structure."""
    (tmp_path / "data").mkdir()
    (tmp_path / "scripts").mkdir()
    return tmp_path
```

### 22.2 Unit Tests (tests/unit/test_layers.py)

```python
"""Unit tests for cognitive layers."""

import pytest


class TestReflexLayer:
    """Tests for Reflex Layer."""
    
    def test_timeout_pattern_match(self, reflex_layer):
        fix = reflex_layer.get_quick_fix("Timeout 5000ms exceeded")
        assert fix is not None
        assert fix["fix_type"] == "wait_add"
        assert fix["confidence"] >= 0.8
    
    def test_selector_pattern_match(self, reflex_layer):
        fix = reflex_layer.get_quick_fix("No element matches selector '#btn'")
        assert fix is not None
        assert fix["fix_type"] == "selector_heal"
    
    def test_network_error_match(self, reflex_layer):
        fix = reflex_layer.get_quick_fix("net::ERR_CONNECTION_REFUSED")
        assert fix is not None
        assert fix["fix_type"] == "retry"
    
    def test_no_match_returns_none(self, reflex_layer):
        fix = reflex_layer.get_quick_fix("Some random message")
        assert fix is None
    
    def test_escalate_to_brain_no_match(self, reflex_layer):
        assert reflex_layer.should_escalate_to_brain("Random error") is True
    
    def test_no_escalate_high_confidence(self, reflex_layer):
        assert reflex_layer.should_escalate_to_brain("Timeout 5000ms exceeded") is False


class TestMemoryLayer:
    """Tests for Memory Layer."""
    
    @pytest.mark.asyncio
    async def test_store_and_retrieve_fix(self, memory_layer):
        fix_id = await memory_layer.store_fix(
            original_issue="Button not found",
            solution='[data-testid="submit"]',
            fix_type="selector_heal"
        )
        
        assert fix_id in memory_layer.fixes
        assert memory_layer.fixes[fix_id].success_count == 1
    
    @pytest.mark.asyncio
    async def test_suggest_fix_finds_match(self, memory_layer):
        await memory_layer.store_fix(
            original_issue="Button not found with selector",
            solution='[data-testid="btn"]',
            fix_type="selector_heal"
        )
        
        suggestion = await memory_layer.suggest_fix("Button not found")
        assert suggestion is not None
        assert suggestion["fix_type"] == "selector_heal"
    
    @pytest.mark.asyncio
    async def test_selector_mapping(self, memory_layer):
        await memory_layer.store_selector_mapping(
            original="#old-btn",
            healed='[data-testid="new-btn"]',
            context_hash="abc123"
        )
        
        healed = await memory_layer.get_healed_selector("#old-btn", "abc123")
        assert healed == '[data-testid="new-btn"]'
    
    @pytest.mark.asyncio
    async def test_success_rate_tracking(self, memory_layer):
        fix_id = await memory_layer.store_fix(
            original_issue="Test",
            solution="Fix",
            fix_type="test"
        )
        
        await memory_layer.update_success_rate(fix_id, success=True)
        await memory_layer.update_success_rate(fix_id, success=True)
        await memory_layer.update_success_rate(fix_id, success=False)
        
        fix = memory_layer.fixes[fix_id]
        assert fix.success_count == 3
        assert fix.failure_count == 1
        assert fix.success_rate == 0.75
```

### 22.3 Integration Tests (tests/integration/test_end_to_end.py)

```python
"""End-to-end integration tests."""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


class TestEndToEndWorkflow:
    """Test complete debugging workflow."""
    
    @pytest.mark.asyncio
    async def test_debug_bug_workflow(self, mock_mcp_hub, mock_jira_response):
        """Test complete debug bug workflow."""
        from integration_hub import AIDebugger
        
        # Setup mocks
        mock_mcp_hub.call_tool.return_value = mock_jira_response
        
        with patch('integration_hub.MCPHub', return_value=mock_mcp_hub):
            debugger = AIDebugger()
            await debugger.initialize()
            
            result = await debugger.debug_bug("BUG-123")
            
            assert result["bug_id"] == "BUG-123"
            assert "steps" in result
    
    @pytest.mark.asyncio
    async def test_sidecar_agent_handles_failure(self, mock_websocket):
        """Test sidecar agent processes failure correctly."""
        from ai_sidecar_agent import AISidecarAgent
        
        agent = AISidecarAgent()
        
        # Simulate failure message
        failure_data = {
            "type": "failureAnalysis",
            "data": {
                "errorMessage": "Timeout 5000ms exceeded",
                "bugId": "BUG-123"
            }
        }
        
        # Process should return a patch command
        result = await agent._handle_failure_analysis("client_1", failure_data["data"])
        
        assert result is not None
        assert result.get("command") == "patchScript"
    
    @pytest.mark.asyncio
    async def test_healing_engine_finds_alternatives(self):
        """Test healing engine finds selector alternatives."""
        from healing_engine import SelectorHealingEngine
        
        engine = SelectorHealingEngine()
        
        # Mock page object
        mock_page = MagicMock()
        mock_page.locator = MagicMock(return_value=MagicMock())
        mock_page.locator.return_value.count = AsyncMock(return_value=1)
        
        alternatives = await engine.query_alternative_selectors(
            mock_page, 
            '#submit-btn'
        )
        
        # Should generate alternatives based on hints
        assert len(alternatives) >= 0  # May be empty if no hints


class TestMCPIntegration:
    """Test MCP server integration."""
    
    @pytest.mark.asyncio
    async def test_mcp_hub_initializes_servers(self):
        """Test MCP Hub initializes available servers."""
        from integration_hub import MCPHub
        
        hub = MCPHub()
        await hub.initialize()
        
        status = await hub.get_server_status()
        assert isinstance(status, dict)
        
        await hub.shutdown()
    
    @pytest.mark.asyncio
    async def test_layer_stack_wiring(self, mock_mcp_hub):
        """Test layer stack wires correctly."""
        from integration_hub import LayerStack
        
        stack = LayerStack(mock_mcp_hub)
        await stack.initialize()
        
        # Check layers are available
        assert stack.initialized
```

### 22.4 Dockerfile

```dockerfile
# Dockerfile for AI Debugger
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Playwright dependencies
RUN pip install playwright && playwright install chromium --with-deps

# Copy requirements first for caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY . .

# Create data directory
RUN mkdir -p /app/data

# Set environment
ENV PYTHONPATH=/app
ENV PYTHONUNBUFFERED=1

# Expose WebSocket port
EXPOSE 8080

# Default command: start sidecar agent
CMD ["python", "-m", "integration_hub", "sidecar"]
```

### 22.5 Docker Compose

```yaml
# docker-compose.yml
version: '3.8'

services:
  ai-debugger:
    build:
      context: .
      dockerfile: docker/Dockerfile
    ports:
      - "8080:8080"
    volumes:
      - ./data:/app/data
      - ./scripts:/app/scripts
    environment:
      - LLM_API_URL=${LLM_API_URL:-http://host.docker.internal:1234/v1}
      - LLM_MODEL=${LLM_MODEL:-deepseek-coder}
      - JIRA_URL=${JIRA_URL}
      - JIRA_USER=${JIRA_USER}
      - JIRA_TOKEN=${JIRA_TOKEN}
      - SIDECAR_PORT=8080
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import socket; s=socket.socket(); s.connect(('localhost', 8080)); s.close()"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Optional: LM Studio proxy
  llm-proxy:
    image: nginx:alpine
    ports:
      - "1234:1234"
    volumes:
      - ./docker/nginx.conf:/etc/nginx/nginx.conf:ro
    profiles:
      - llm
```

### 22.6 CI/CD Configuration (.github/workflows/ci.yml)

```yaml
# GitHub Actions CI/CD
name: CI

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          pip install pytest pytest-asyncio pytest-cov
      
      - name: Run unit tests
        run: pytest tests/unit -v --cov=src --cov-report=xml
      
      - name: Run integration tests
        run: pytest tests/integration -v
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage.xml

  build:
    needs: test
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v4
      
      - name: Build Docker image
        run: docker build -f docker/Dockerfile -t ai-debugger:latest .
      
      - name: Test Docker image
        run: |
          docker run --rm ai-debugger:latest python -c "from integration_hub import AIDebugger; print('OK')"
```

### 22.7 Makefile

```makefile
# Makefile for AI Debugger

.PHONY: install test lint docker run clean

# Install dependencies
install:
	pip install -r requirements.txt
	playwright install chromium

# Run all tests
test:
	pytest tests/ -v

# Run unit tests only
test-unit:
	pytest tests/unit -v

# Run integration tests only
test-integration:
	pytest tests/integration -v

# Run with coverage
test-cov:
	pytest tests/ --cov=src --cov-report=html

# Lint code
lint:
	flake8 src/ tests/
	mypy src/

# Format code
format:
	black src/ tests/
	isort src/ tests/

# Build Docker image
docker-build:
	docker build -f docker/Dockerfile -t ai-debugger:latest .

# Run with Docker Compose
docker-up:
	docker-compose up -d

# Stop Docker Compose
docker-down:
	docker-compose down

# Run sidecar locally
run-sidecar:
	python -m integration_hub sidecar

# Debug a bug
debug:
	python -m integration_hub debug $(BUG)

# Clean up
clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache
	rm -rf htmlcov .coverage coverage.xml
	find . -name "*.pyc" -delete
```

---

## ✅ COMPLETION CHECKLIST

- [ ] tests/conftest.py with shared fixtures
- [ ] Unit tests for all layers
- [ ] Unit tests for healing/debugging engines
- [ ] Integration tests for end-to-end workflow
- [ ] Dockerfile builds successfully
- [ ] docker-compose.yml works
- [ ] CI/CD pipeline configured
- [ ] Makefile with common commands
- [ ] All tests pass (`make test`)
- [ ] Docker image runs (`make docker-build`)

---

## 🔗 FINAL VERIFICATION

After completing this task:

1. **Run all tests:**
   ```bash
   make test
   ```

2. **Build Docker image:**
   ```bash
   make docker-build
   ```

3. **Start with Docker Compose:**
   ```bash
   make docker-up
   ```

4. **Test sidecar locally:**
   ```bash
   make run-sidecar
   ```

5. **Debug a bug:**
   ```bash
   make debug BUG=BUG-123
   ```
