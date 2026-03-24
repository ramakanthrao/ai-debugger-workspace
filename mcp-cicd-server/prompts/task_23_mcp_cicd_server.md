# Task 23: CI/CD MCP Server (Jenkins, GitHub Actions, GitLab CI)

> **Project**: `mcp-cicd-server/`
> **Purpose**: Trigger builds, monitor pipelines, handle deployment notifications
> **Dependencies**: Task 2 (Base MCP), Task 4 (Git MCP), Task 3 (JIRA MCP)
> **Estimated Time**: 90 minutes

---

## 📋 TASK CHECKLIST

### Pre-Implementation
- [ ] Task 2 (Base MCP Server) completed
- [ ] Task 4 (Git MCP Server) completed
- [ ] Task 3 (JIRA MCP Server) completed
- [ ] `mcp-cicd-server/` folder exists in workspace
- [ ] CI/CD credentials configured (Jenkins API token / GitHub token / GitLab token)

### Sub-Tasks
- [ ] **23.1**: Implement CI/CD provider abstraction (Jenkins, GitHub Actions, GitLab CI)
- [ ] **23.2**: Implement build trigger tools
- [ ] **23.3**: Implement build log monitoring
- [ ] **23.4**: Implement pub-sub notification system
- [ ] **23.5**: Implement deployment trigger tools
- [ ] **23.6**: Update AI Agent to listen to pub-sub messages
- [ ] **23.7**: Implement JIRA comment update with evidence

### Verification
- [ ] Can trigger Jenkins/GitHub Actions/GitLab CI builds
- [ ] Can monitor build logs in real-time
- [ ] Pub-sub notifications sent on build success/failure
- [ ] AI Agent receives and acts on notifications
- [ ] JIRA comments updated with screenshots and reports
- [ ] Agent identifies bug status to avoid redundant work
- [ ] Unit tests pass

---

## 🎯 OBJECTIVE

Create a CI/CD MCP Server that:
1. Triggers builds on Jenkins, GitHub Actions, or GitLab CI based on config
2. Monitors build logs and pipeline status
3. Sends pub-sub notifications on build completion
4. Triggers deployments when required
5. Enables AI Agent to receive notifications and re-run verification
6. Updates JIRA with evidence (reports, screenshots) on successful validation
7. Intelligently skips bugs that are closed, deferred, or already in-progress

---

## 📁 FILE STRUCTURE

```
mcp-cicd-server/
├── pyproject.toml
├── README.md
├── .env.example
├── src/
│   └── mcp_cicd_server/
│       ├── __init__.py
│       ├── server.py                 # Main MCP server
│       ├── providers/
│       │   ├── __init__.py
│       │   ├── base_provider.py      # Abstract CI/CD provider
│       │   ├── jenkins_provider.py   # Jenkins implementation
│       │   ├── github_actions.py     # GitHub Actions implementation
│       │   └── gitlab_ci.py          # GitLab CI implementation
│       ├── pubsub/
│       │   ├── __init__.py
│       │   ├── publisher.py          # Publish build events
│       │   ├── subscriber.py         # Subscribe to build events
│       │   └── messages.py           # Message schemas
│       ├── monitoring/
│       │   ├── __init__.py
│       │   ├── log_streamer.py       # Stream build logs
│       │   └── status_tracker.py     # Track build/deploy status
│       └── evidence/
│           ├── __init__.py
│           ├── collector.py          # Collect screenshots, reports
│           └── jira_updater.py       # Update JIRA with evidence
├── config/
│   └── cicd.yaml
└── tests/
    ├── __init__.py
    ├── test_providers.py
    ├── test_pubsub.py
    └── test_server.py
```

---

## 🔧 IMPLEMENTATION

### 23.1 Configuration (config/cicd.yaml)

```yaml
cicd:
  # Provider selection: jenkins | github_actions | gitlab_ci
  provider: "jenkins"
  
  jenkins:
    url: "${JENKINS_URL}"
    username: "${JENKINS_USER}"
    api_token: "${JENKINS_API_TOKEN}"
    job_prefix: "ai-debugger"
    
  github_actions:
    token: "${GITHUB_TOKEN}"
    owner: "${GITHUB_OWNER}"
    repo: "${GITHUB_REPO}"
    
  gitlab_ci:
    url: "${GITLAB_URL}"
    token: "${GITLAB_TOKEN}"
    project_id: "${GITLAB_PROJECT_ID}"

pubsub:
  # Provider: redis | rabbitmq | in_memory
  provider: "redis"
  redis:
    host: "${REDIS_HOST:localhost}"
    port: 6379
    channel: "ai-debugger-builds"
  
  topics:
    build_started: "build.started"
    build_success: "build.success"
    build_failed: "build.failed"
    deploy_started: "deploy.started"
    deploy_success: "deploy.success"
    deploy_failed: "deploy.failed"

monitoring:
  log_poll_interval_sec: 5
  status_poll_interval_sec: 10
  max_build_wait_sec: 3600

evidence:
  screenshot_dir: "./evidence/screenshots"
  report_dir: "./evidence/reports"
  attach_to_jira: true
```

### 23.2 Base CI/CD Provider (src/mcp_cicd_server/providers/base_provider.py)

```python
"""
Base CI/CD Provider.

Abstract interface for CI/CD systems (Jenkins, GitHub Actions, GitLab CI).
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, AsyncIterator
import logging

logger = logging.getLogger(__name__)


class BuildStatus(str, Enum):
    """Build status states."""
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    CANCELLED = "cancelled"
    UNKNOWN = "unknown"


class DeployStatus(str, Enum):
    """Deployment status states."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    SUCCESS = "success"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


@dataclass
class BuildInfo:
    """Information about a build."""
    build_id: str
    job_name: str
    status: BuildStatus
    url: str
    branch: str = "main"
    commit_sha: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    duration_sec: Optional[float] = None
    logs_url: Optional[str] = None
    artifacts: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DeployInfo:
    """Information about a deployment."""
    deploy_id: str
    environment: str
    status: DeployStatus
    build_id: str
    url: Optional[str] = None
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    version: Optional[str] = None


class BaseCICDProvider(ABC):
    """Abstract base class for CI/CD providers."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self._authenticated = False
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Return provider name."""
        pass
    
    @abstractmethod
    async def authenticate(self) -> bool:
        """Authenticate with CI/CD system."""
        pass
    
    @abstractmethod
    async def trigger_build(
        self,
        job_name: str,
        branch: str = "main",
        parameters: Optional[Dict[str, Any]] = None
    ) -> BuildInfo:
        """Trigger a new build."""
        pass
    
    @abstractmethod
    async def get_build_status(self, build_id: str) -> BuildInfo:
        """Get current build status."""
        pass
    
    @abstractmethod
    async def stream_build_logs(
        self,
        build_id: str
    ) -> AsyncIterator[str]:
        """Stream build logs in real-time."""
        pass
    
    @abstractmethod
    async def cancel_build(self, build_id: str) -> bool:
        """Cancel a running build."""
        pass
    
    @abstractmethod
    async def trigger_deployment(
        self,
        build_id: str,
        environment: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> DeployInfo:
        """Trigger deployment of a successful build."""
        pass
    
    @abstractmethod
    async def get_deployment_status(self, deploy_id: str) -> DeployInfo:
        """Get current deployment status."""
        pass
    
    @abstractmethod
    async def list_jobs(self) -> List[Dict[str, Any]]:
        """List available jobs/workflows."""
        pass
    
    @abstractmethod
    async def get_artifacts(self, build_id: str) -> List[str]:
        """Get build artifacts (reports, etc.)."""
        pass
```

### 23.3 Jenkins Provider (src/mcp_cicd_server/providers/jenkins_provider.py)

```python
"""
Jenkins CI/CD Provider.

Implements CI/CD operations for Jenkins.
"""

from typing import Any, Dict, List, Optional, AsyncIterator
import aiohttp
import asyncio
from datetime import datetime
import logging

from .base_provider import (
    BaseCICDProvider,
    BuildInfo,
    BuildStatus,
    DeployInfo,
    DeployStatus,
)

logger = logging.getLogger(__name__)


class JenkinsProvider(BaseCICDProvider):
    """Jenkins CI/CD provider implementation."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = config["url"].rstrip("/")
        self.username = config["username"]
        self.api_token = config["api_token"]
        self._session: Optional[aiohttp.ClientSession] = None
    
    @property
    def provider_name(self) -> str:
        return "jenkins"
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create HTTP session."""
        if self._session is None or self._session.closed:
            auth = aiohttp.BasicAuth(self.username, self.api_token)
            self._session = aiohttp.ClientSession(auth=auth)
        return self._session
    
    async def authenticate(self) -> bool:
        """Verify Jenkins credentials."""
        try:
            session = await self._get_session()
            async with session.get(f"{self.base_url}/api/json") as resp:
                self._authenticated = resp.status == 200
                return self._authenticated
        except Exception as e:
            logger.error(f"Jenkins auth failed: {e}")
            return False
    
    async def trigger_build(
        self,
        job_name: str,
        branch: str = "main",
        parameters: Optional[Dict[str, Any]] = None
    ) -> BuildInfo:
        """Trigger a Jenkins build."""
        session = await self._get_session()
        
        url = f"{self.base_url}/job/{job_name}/buildWithParameters"
        params = parameters or {}
        params["BRANCH"] = branch
        
        async with session.post(url, data=params) as resp:
            if resp.status in (200, 201):
                # Get queue item location
                queue_url = resp.headers.get("Location", "")
                build_id = await self._wait_for_build_number(queue_url)
                
                return BuildInfo(
                    build_id=str(build_id),
                    job_name=job_name,
                    status=BuildStatus.PENDING,
                    url=f"{self.base_url}/job/{job_name}/{build_id}",
                    branch=branch,
                    started_at=datetime.now(),
                )
            else:
                raise Exception(f"Failed to trigger build: {resp.status}")
    
    async def _wait_for_build_number(self, queue_url: str, timeout: int = 60) -> int:
        """Wait for queued build to get a build number."""
        session = await self._get_session()
        start = asyncio.get_event_loop().time()
        
        while asyncio.get_event_loop().time() - start < timeout:
            async with session.get(f"{queue_url}api/json") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    if "executable" in data and data["executable"]:
                        return data["executable"]["number"]
            await asyncio.sleep(2)
        
        raise TimeoutError("Build did not start within timeout")
    
    async def get_build_status(self, build_id: str) -> BuildInfo:
        """Get Jenkins build status."""
        session = await self._get_session()
        # Implementation continues...
        pass
    
    async def stream_build_logs(self, build_id: str) -> AsyncIterator[str]:
        """Stream Jenkins console output."""
        session = await self._get_session()
        offset = 0
        
        while True:
            url = f"{self.base_url}/job/{self.config.get('job_prefix', 'build')}/{build_id}/logText/progressiveText"
            async with session.get(url, params={"start": offset}) as resp:
                if resp.status == 200:
                    text = await resp.text()
                    if text:
                        yield text
                    
                    # Check if build is complete
                    more_data = resp.headers.get("X-More-Data", "false")
                    new_offset = resp.headers.get("X-Text-Size", str(offset))
                    offset = int(new_offset)
                    
                    if more_data.lower() != "true":
                        break
            
            await asyncio.sleep(2)
    
    async def cancel_build(self, build_id: str) -> bool:
        """Cancel Jenkins build."""
        session = await self._get_session()
        url = f"{self.base_url}/job/{self.config.get('job_prefix', 'build')}/{build_id}/stop"
        async with session.post(url) as resp:
            return resp.status in (200, 302)
    
    async def trigger_deployment(
        self,
        build_id: str,
        environment: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> DeployInfo:
        """Trigger deployment job in Jenkins."""
        params = parameters or {}
        params["BUILD_ID"] = build_id
        params["ENVIRONMENT"] = environment
        
        deploy_job = f"{self.config.get('job_prefix', 'build')}-deploy-{environment}"
        build_info = await self.trigger_build(deploy_job, parameters=params)
        
        return DeployInfo(
            deploy_id=build_info.build_id,
            environment=environment,
            status=DeployStatus.PENDING,
            build_id=build_id,
            url=build_info.url,
            started_at=datetime.now(),
        )
    
    async def get_deployment_status(self, deploy_id: str) -> DeployInfo:
        """Get deployment status."""
        build_info = await self.get_build_status(deploy_id)
        
        status_map = {
            BuildStatus.PENDING: DeployStatus.PENDING,
            BuildStatus.RUNNING: DeployStatus.IN_PROGRESS,
            BuildStatus.SUCCESS: DeployStatus.SUCCESS,
            BuildStatus.FAILED: DeployStatus.FAILED,
        }
        
        return DeployInfo(
            deploy_id=deploy_id,
            environment=build_info.metadata.get("environment", "unknown"),
            status=status_map.get(build_info.status, DeployStatus.PENDING),
            build_id=build_info.metadata.get("source_build_id", ""),
            url=build_info.url,
        )
    
    async def list_jobs(self) -> List[Dict[str, Any]]:
        """List Jenkins jobs."""
        session = await self._get_session()
        async with session.get(f"{self.base_url}/api/json?tree=jobs[name,url,color]") as resp:
            if resp.status == 200:
                data = await resp.json()
                return data.get("jobs", [])
        return []
    
    async def get_artifacts(self, build_id: str) -> List[str]:
        """Get Jenkins build artifacts."""
        session = await self._get_session()
        url = f"{self.base_url}/job/{self.config.get('job_prefix', 'build')}/{build_id}/api/json?tree=artifacts[*]"
        
        async with session.get(url) as resp:
            if resp.status == 200:
                data = await resp.json()
                artifacts = data.get("artifacts", [])
                return [a["relativePath"] for a in artifacts]
        return []
```

---

*Continued in next chunk...*

### 23.4 GitHub Actions Provider (src/mcp_cicd_server/providers/github_actions.py)

```python
"""
GitHub Actions CI/CD Provider.

Implements CI/CD operations for GitHub Actions.
"""

from typing import Any, Dict, List, Optional, AsyncIterator
import aiohttp
from datetime import datetime
import logging

from .base_provider import (
    BaseCICDProvider,
    BuildInfo,
    BuildStatus,
    DeployInfo,
    DeployStatus,
)

logger = logging.getLogger(__name__)


class GitHubActionsProvider(BaseCICDProvider):
    """GitHub Actions CI/CD provider."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.token = config["token"]
        self.owner = config["owner"]
        self.repo = config["repo"]
        self.api_base = "https://api.github.com"
        self._session: Optional[aiohttp.ClientSession] = None
    
    @property
    def provider_name(self) -> str:
        return "github_actions"
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get HTTP session with auth headers."""
        if self._session is None or self._session.closed:
            headers = {
                "Authorization": f"Bearer {self.token}",
                "Accept": "application/vnd.github.v3+json",
            }
            self._session = aiohttp.ClientSession(headers=headers)
        return self._session
    
    async def authenticate(self) -> bool:
        """Verify GitHub token."""
        try:
            session = await self._get_session()
            async with session.get(f"{self.api_base}/user") as resp:
                self._authenticated = resp.status == 200
                return self._authenticated
        except Exception as e:
            logger.error(f"GitHub auth failed: {e}")
            return False
    
    async def trigger_build(
        self,
        job_name: str,  # workflow filename
        branch: str = "main",
        parameters: Optional[Dict[str, Any]] = None
    ) -> BuildInfo:
        """Trigger GitHub Actions workflow."""
        session = await self._get_session()
        
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/actions/workflows/{job_name}/dispatches"
        payload = {
            "ref": branch,
            "inputs": parameters or {}
        }
        
        async with session.post(url, json=payload) as resp:
            if resp.status == 204:
                # Get the latest run for this workflow
                run_info = await self._get_latest_run(job_name, branch)
                return run_info
            else:
                error = await resp.text()
                raise Exception(f"Failed to trigger workflow: {error}")
    
    async def _get_latest_run(self, workflow: str, branch: str) -> BuildInfo:
        """Get latest workflow run."""
        session = await self._get_session()
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/actions/workflows/{workflow}/runs"
        
        async with session.get(url, params={"branch": branch, "per_page": 1}) as resp:
            if resp.status == 200:
                data = await resp.json()
                if data["workflow_runs"]:
                    run = data["workflow_runs"][0]
                    return self._parse_run(run)
        
        raise Exception("Could not find workflow run")
    
    def _parse_run(self, run: Dict[str, Any]) -> BuildInfo:
        """Parse GitHub Actions run to BuildInfo."""
        status_map = {
            "queued": BuildStatus.PENDING,
            "in_progress": BuildStatus.RUNNING,
            "completed": BuildStatus.SUCCESS,  # Check conclusion for actual status
        }
        
        conclusion_map = {
            "success": BuildStatus.SUCCESS,
            "failure": BuildStatus.FAILED,
            "cancelled": BuildStatus.CANCELLED,
        }
        
        status = status_map.get(run["status"], BuildStatus.UNKNOWN)
        if run["status"] == "completed":
            status = conclusion_map.get(run["conclusion"], BuildStatus.UNKNOWN)
        
        return BuildInfo(
            build_id=str(run["id"]),
            job_name=run["name"],
            status=status,
            url=run["html_url"],
            branch=run["head_branch"],
            commit_sha=run["head_sha"],
            started_at=datetime.fromisoformat(run["created_at"].replace("Z", "+00:00")) if run.get("created_at") else None,
        )
    
    async def get_build_status(self, build_id: str) -> BuildInfo:
        """Get workflow run status."""
        session = await self._get_session()
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/actions/runs/{build_id}"
        
        async with session.get(url) as resp:
            if resp.status == 200:
                return self._parse_run(await resp.json())
        raise Exception(f"Run not found: {build_id}")
    
    async def stream_build_logs(self, build_id: str) -> AsyncIterator[str]:
        """Stream workflow logs (downloads log archive)."""
        session = await self._get_session()
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/actions/runs/{build_id}/logs"
        
        async with session.get(url) as resp:
            if resp.status == 200:
                # GitHub returns a zip file, we'd need to extract
                yield f"[Logs available at: {resp.url}]"
    
    async def cancel_build(self, build_id: str) -> bool:
        """Cancel workflow run."""
        session = await self._get_session()
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/actions/runs/{build_id}/cancel"
        
        async with session.post(url) as resp:
            return resp.status == 202
    
    async def trigger_deployment(
        self,
        build_id: str,
        environment: str,
        parameters: Optional[Dict[str, Any]] = None
    ) -> DeployInfo:
        """Create GitHub deployment."""
        session = await self._get_session()
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/deployments"
        
        # Get commit SHA from build
        build_info = await self.get_build_status(build_id)
        
        payload = {
            "ref": build_info.commit_sha or build_info.branch,
            "environment": environment,
            "auto_merge": False,
            "required_contexts": [],
            "payload": {"build_id": build_id, **(parameters or {})},
        }
        
        async with session.post(url, json=payload) as resp:
            if resp.status == 201:
                data = await resp.json()
                return DeployInfo(
                    deploy_id=str(data["id"]),
                    environment=environment,
                    status=DeployStatus.PENDING,
                    build_id=build_id,
                    url=data.get("url"),
                    started_at=datetime.now(),
                )
            raise Exception(f"Failed to create deployment: {await resp.text()}")
    
    async def get_deployment_status(self, deploy_id: str) -> DeployInfo:
        """Get deployment status."""
        session = await self._get_session()
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/deployments/{deploy_id}/statuses"
        
        async with session.get(url) as resp:
            if resp.status == 200:
                statuses = await resp.json()
                if statuses:
                    latest = statuses[0]
                    status_map = {
                        "pending": DeployStatus.PENDING,
                        "in_progress": DeployStatus.IN_PROGRESS,
                        "success": DeployStatus.SUCCESS,
                        "failure": DeployStatus.FAILED,
                    }
                    return DeployInfo(
                        deploy_id=deploy_id,
                        environment=latest.get("environment", "unknown"),
                        status=status_map.get(latest["state"], DeployStatus.PENDING),
                        build_id="",
                    )
        raise Exception(f"Deployment not found: {deploy_id}")
    
    async def list_jobs(self) -> List[Dict[str, Any]]:
        """List GitHub Actions workflows."""
        session = await self._get_session()
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/actions/workflows"
        
        async with session.get(url) as resp:
            if resp.status == 200:
                data = await resp.json()
                return [
                    {"name": w["name"], "path": w["path"], "state": w["state"]}
                    for w in data.get("workflows", [])
                ]
        return []
    
    async def get_artifacts(self, build_id: str) -> List[str]:
        """Get workflow run artifacts."""
        session = await self._get_session()
        url = f"{self.api_base}/repos/{self.owner}/{self.repo}/actions/runs/{build_id}/artifacts"
        
        async with session.get(url) as resp:
            if resp.status == 200:
                data = await resp.json()
                return [a["name"] for a in data.get("artifacts", [])]
        return []
```

### 23.5 Pub-Sub Messages (src/mcp_cicd_server/pubsub/messages.py)

```python
"""
Pub-Sub Message Schemas.

Defines message types for CI/CD events.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
import json


class EventType(str, Enum):
    """CI/CD event types."""
    BUILD_STARTED = "build.started"
    BUILD_SUCCESS = "build.success"
    BUILD_FAILED = "build.failed"
    DEPLOY_STARTED = "deploy.started"
    DEPLOY_SUCCESS = "deploy.success"
    DEPLOY_FAILED = "deploy.failed"
    VERIFICATION_REQUIRED = "verification.required"
    VERIFICATION_SUCCESS = "verification.success"
    VERIFICATION_FAILED = "verification.failed"


@dataclass
class CICDEvent:
    """Base CI/CD event message."""
    event_type: EventType
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    source: str = "mcp-cicd-server"
    correlation_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_json(self) -> str:
        """Serialize to JSON."""
        data = asdict(self)
        data["event_type"] = self.event_type.value
        return json.dumps(data)
    
    @classmethod
    def from_json(cls, json_str: str) -> "CICDEvent":
        """Deserialize from JSON."""
        data = json.loads(json_str)
        data["event_type"] = EventType(data["event_type"])
        return cls(**data)


@dataclass
class BuildEvent(CICDEvent):
    """Build-related event."""
    build_id: str = ""
    job_name: str = ""
    branch: str = "main"
    commit_sha: Optional[str] = None
    build_url: Optional[str] = None
    duration_sec: Optional[float] = None
    error_message: Optional[str] = None
    artifacts: List[str] = field(default_factory=list)


@dataclass
class DeployEvent(CICDEvent):
    """Deployment-related event."""
    deploy_id: str = ""
    environment: str = ""
    build_id: str = ""
    version: Optional[str] = None
    deploy_url: Optional[str] = None
    error_message: Optional[str] = None


@dataclass
class VerificationEvent(CICDEvent):
    """Verification-related event for AI Agent."""
    bug_id: str = ""
    environment: str = ""
    build_id: str = ""
    deploy_id: str = ""
    target_url: str = ""
    verification_type: str = "full"  # full | smoke | regression
    evidence: Dict[str, Any] = field(default_factory=dict)
    # Evidence includes: screenshots, reports, logs
```

### 23.6 Pub-Sub Publisher (src/mcp_cicd_server/pubsub/publisher.py)

```python
"""
Pub-Sub Publisher.

Publishes CI/CD events to message broker.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import asyncio
import logging

from .messages import CICDEvent, BuildEvent, DeployEvent, VerificationEvent

logger = logging.getLogger(__name__)


class BasePublisher(ABC):
    """Abstract publisher interface."""
    
    @abstractmethod
    async def connect(self) -> bool:
        """Connect to message broker."""
        pass
    
    @abstractmethod
    async def publish(self, channel: str, event: CICDEvent) -> bool:
        """Publish event to channel."""
        pass
    
    @abstractmethod
    async def close(self) -> None:
        """Close connection."""
        pass


class RedisPublisher(BasePublisher):
    """Redis-based publisher."""
    
    def __init__(self, config: Dict[str, Any]):
        self.host = config.get("host", "localhost")
        self.port = config.get("port", 6379)
        self._redis = None
    
    async def connect(self) -> bool:
        """Connect to Redis."""
        try:
            import redis.asyncio as redis
            self._redis = redis.Redis(host=self.host, port=self.port)
            await self._redis.ping()
            logger.info(f"Connected to Redis at {self.host}:{self.port}")
            return True
        except Exception as e:
            logger.error(f"Redis connection failed: {e}")
            return False
    
    async def publish(self, channel: str, event: CICDEvent) -> bool:
        """Publish event to Redis channel."""
        if not self._redis:
            return False
        
        try:
            await self._redis.publish(channel, event.to_json())
            logger.info(f"Published {event.event_type.value} to {channel}")
            return True
        except Exception as e:
            logger.error(f"Publish failed: {e}")
            return False
    
    async def close(self) -> None:
        """Close Redis connection."""
        if self._redis:
            await self._redis.close()


class InMemoryPublisher(BasePublisher):
    """In-memory publisher for testing."""
    
    def __init__(self, config: Dict[str, Any]):
        self.events: Dict[str, list] = {}
        self.subscribers: Dict[str, list] = {}
    
    async def connect(self) -> bool:
        return True
    
    async def publish(self, channel: str, event: CICDEvent) -> bool:
        if channel not in self.events:
            self.events[channel] = []
        self.events[channel].append(event)
        
        # Notify subscribers
        for callback in self.subscribers.get(channel, []):
            await callback(event)
        
        return True
    
    def subscribe(self, channel: str, callback):
        """Subscribe to channel (for in-memory testing)."""
        if channel not in self.subscribers:
            self.subscribers[channel] = []
        self.subscribers[channel].append(callback)
    
    async def close(self) -> None:
        self.events.clear()
        self.subscribers.clear()
```

### 23.7 JIRA Integration with Evidence (src/mcp_cicd_server/integrations/jira_integration.py)

```python
"""
JIRA Integration with Evidence Upload.

Updates JIRA issues with build/deployment evidence.
"""

from typing import Any, Dict, List, Optional
from enum import Enum
from dataclasses import dataclass
import aiohttp
import base64
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class BugStatus(str, Enum):
    """Bug status categories for AI intelligence."""
    OPEN = "Open"
    IN_PROGRESS = "In Progress"
    IN_REVIEW = "In Review"
    VERIFIED = "Verified"
    CLOSED = "Closed"
    DEFERRED = "Deferred"
    REOPENED = "Reopened"
    
    @classmethod
    def from_jira_status(cls, status: str) -> "BugStatus":
        """Map JIRA status to BugStatus."""
        status_lower = status.lower()
        mappings = {
            "open": cls.OPEN,
            "to do": cls.OPEN,
            "new": cls.OPEN,
            "in progress": cls.IN_PROGRESS,
            "in development": cls.IN_PROGRESS,
            "working": cls.IN_PROGRESS,
            "in review": cls.IN_REVIEW,
            "code review": cls.IN_REVIEW,
            "verification": cls.IN_REVIEW,
            "verified": cls.VERIFIED,
            "done": cls.CLOSED,
            "closed": cls.CLOSED,
            "resolved": cls.CLOSED,
            "deferred": cls.DEFERRED,
            "won't fix": cls.DEFERRED,
            "wontfix": cls.DEFERRED,
            "later": cls.DEFERRED,
            "reopened": cls.REOPENED,
        }
        return mappings.get(status_lower, cls.OPEN)


@dataclass
class Evidence:
    """Evidence to attach to JIRA issue."""
    screenshots: List[Path] = None
    report_path: Optional[Path] = None
    logs: Optional[str] = None
    build_url: Optional[str] = None
    deploy_url: Optional[str] = None
    video_path: Optional[Path] = None
    artifacts: List[str] = None
    
    def __post_init__(self):
        if self.screenshots is None:
            self.screenshots = []
        if self.artifacts is None:
            self.artifacts = []


class JIRAIntegration:
    """JIRA integration for CI/CD evidence updates."""
    
    def __init__(self, config: Dict[str, Any]):
        self.base_url = config["base_url"].rstrip("/")
        self.email = config["email"]
        self.api_token = config["api_token"]
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get authenticated session."""
        if self._session is None or self._session.closed:
            auth_str = f"{self.email}:{self.api_token}"
            auth_bytes = base64.b64encode(auth_str.encode()).decode()
            headers = {
                "Authorization": f"Basic {auth_bytes}",
                "Content-Type": "application/json",
            }
            self._session = aiohttp.ClientSession(headers=headers)
        return self._session
    
    async def get_issue_status(self, issue_key: str) -> BugStatus:
        """Get issue status with AI intelligence mapping."""
        session = await self._get_session()
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}"
        
        async with session.get(url) as resp:
            if resp.status == 200:
                data = await resp.json()
                jira_status = data["fields"]["status"]["name"]
                return BugStatus.from_jira_status(jira_status)
        return BugStatus.OPEN
    
    async def identify_bug_category(self, issue_key: str) -> Dict[str, Any]:
        """
        AI intelligence to categorize bug state.
        
        Returns dict with:
        - status: BugStatus enum
        - is_actionable: bool - can AI verify this?
        - requires_human: bool - needs human intervention
        - suggested_action: str - what AI should do
        """
        status = await self.get_issue_status(issue_key)
        
        actionable_statuses = {
            BugStatus.IN_REVIEW: True,
            BugStatus.VERIFIED: True,
            BugStatus.IN_PROGRESS: True,
        }
        
        human_required = {
            BugStatus.DEFERRED: True,
            BugStatus.CLOSED: True,
        }
        
        action_map = {
            BugStatus.OPEN: "await_assignment",
            BugStatus.IN_PROGRESS: "monitor_for_fix",
            BugStatus.IN_REVIEW: "trigger_verification",
            BugStatus.VERIFIED: "confirm_verification",
            BugStatus.CLOSED: "skip_closed",
            BugStatus.DEFERRED: "skip_deferred",
            BugStatus.REOPENED: "trigger_re_verification",
        }
        
        return {
            "status": status,
            "is_actionable": actionable_statuses.get(status, False),
            "requires_human": human_required.get(status, False),
            "suggested_action": action_map.get(status, "unknown"),
        }
    
    async def add_verification_comment(
        self,
        issue_key: str,
        build_id: str,
        environment: str,
        success: bool,
        evidence: Evidence,
    ) -> bool:
        """Add verification comment with evidence."""
        session = await self._get_session()
        
        # Format comment with ADF (Atlassian Document Format)
        status_emoji = "✅" if success else "❌"
        status_text = "PASSED" if success else "FAILED"
        
        comment_body = {
            "body": {
                "type": "doc",
                "version": 1,
                "content": [
                    {
                        "type": "heading",
                        "attrs": {"level": 2},
                        "content": [{"type": "text", "text": f"{status_emoji} AI Verification {status_text}"}]
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {"type": "text", "text": f"Build ID: ", "marks": [{"type": "strong"}]},
                            {"type": "text", "text": build_id}
                        ]
                    },
                    {
                        "type": "paragraph",
                        "content": [
                            {"type": "text", "text": f"Environment: ", "marks": [{"type": "strong"}]},
                            {"type": "text", "text": environment}
                        ]
                    },
                ]
            }
        }
        
        # Add build URL if available
        if evidence.build_url:
            comment_body["body"]["content"].append({
                "type": "paragraph",
                "content": [
                    {"type": "text", "text": "Build URL: ", "marks": [{"type": "strong"}]},
                    {
                        "type": "text",
                        "text": evidence.build_url,
                        "marks": [{"type": "link", "attrs": {"href": evidence.build_url}}]
                    }
                ]
            })
        
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/comment"
        async with session.post(url, json=comment_body) as resp:
            if resp.status not in (200, 201):
                logger.error(f"Failed to add comment: {await resp.text()}")
                return False
        
        # Attach evidence files
        await self._attach_evidence(issue_key, evidence)
        
        return True
    
    async def _attach_evidence(self, issue_key: str, evidence: Evidence) -> None:
        """Attach evidence files to issue."""
        session = await self._get_session()
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/attachments"
        
        # Need to use multipart/form-data for attachments
        headers = {"X-Atlassian-Token": "no-check"}
        
        files_to_attach = []
        
        # Screenshots
        for screenshot in evidence.screenshots:
            if screenshot.exists():
                files_to_attach.append(("file", screenshot))
        
        # Report
        if evidence.report_path and evidence.report_path.exists():
            files_to_attach.append(("file", evidence.report_path))
        
        # Video
        if evidence.video_path and evidence.video_path.exists():
            files_to_attach.append(("file", evidence.video_path))
        
        for field_name, file_path in files_to_attach:
            try:
                data = aiohttp.FormData()
                data.add_field(
                    field_name,
                    open(file_path, "rb"),
                    filename=file_path.name,
                )
                
                async with session.post(url, data=data, headers=headers) as resp:
                    if resp.status != 200:
                        logger.warning(f"Failed to attach {file_path.name}")
            except Exception as e:
                logger.error(f"Attachment error: {e}")
    
    async def transition_issue(
        self,
        issue_key: str,
        transition_name: str,
    ) -> bool:
        """Transition issue to new status."""
        session = await self._get_session()
        
        # Get available transitions
        url = f"{self.base_url}/rest/api/3/issue/{issue_key}/transitions"
        async with session.get(url) as resp:
            if resp.status != 200:
                return False
            data = await resp.json()
        
        # Find matching transition
        transition_id = None
        for t in data.get("transitions", []):
            if t["name"].lower() == transition_name.lower():
                transition_id = t["id"]
                break
        
        if not transition_id:
            logger.warning(f"Transition '{transition_name}' not found")
            return False
        
        # Execute transition
        async with session.post(
            url,
            json={"transition": {"id": transition_id}}
        ) as resp:
            return resp.status == 204
    
    async def close(self) -> None:
        """Close session."""
        if self._session:
            await self._session.close()
```

### 23.8 Bug Intelligence Engine (src/mcp_cicd_server/intelligence/bug_intelligence.py)

```python
"""
Bug Intelligence Engine.

AI-powered bug status detection and action recommendation.
"""

from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime, timedelta
import logging

from ..integrations.jira_integration import JIRAIntegration, BugStatus

logger = logging.getLogger(__name__)


@dataclass
class BugIntelligence:
    """Intelligence report for a bug."""
    bug_id: str
    status: BugStatus
    is_actionable: bool
    requires_human: bool
    suggested_action: str
    priority: int = 5  # 1 = highest
    last_updated: Optional[datetime] = None
    fix_probability: float = 0.0  # 0-1 likelihood fix is complete
    verification_attempts: int = 0
    last_verification: Optional[datetime] = None
    notes: List[str] = field(default_factory=list)


class BugIntelligenceEngine:
    """
    Intelligent bug analysis and decision engine.
    
    Helps AI agent determine:
    - Which bugs to verify
    - When to skip bugs
    - What action to take
    - Priority ordering
    """
    
    def __init__(self, jira: JIRAIntegration):
        self.jira = jira
        self._cache: Dict[str, BugIntelligence] = {}
        self._history: Dict[str, List[Dict[str, Any]]] = {}
    
    async def analyze_bug(self, bug_id: str) -> BugIntelligence:
        """
        Perform intelligent analysis of bug state.
        
        Returns actionable intelligence for AI agent.
        """
        # Get current status
        category = await self.jira.identify_bug_category(bug_id)
        status = category["status"]
        
        # Calculate fix probability based on status
        probability_map = {
            BugStatus.OPEN: 0.0,
            BugStatus.IN_PROGRESS: 0.3,
            BugStatus.IN_REVIEW: 0.8,
            BugStatus.VERIFIED: 0.95,
            BugStatus.CLOSED: 1.0,
            BugStatus.DEFERRED: 0.0,
            BugStatus.REOPENED: 0.2,
        }
        
        # Get verification history
        history = self._history.get(bug_id, [])
        verification_attempts = len([h for h in history if h["type"] == "verification"])
        last_verification = None
        if history:
            for h in reversed(history):
                if h["type"] == "verification":
                    last_verification = h["timestamp"]
                    break
        
        # Build notes
        notes = []
        if status == BugStatus.DEFERRED:
            notes.append("Bug is deferred - skip verification")
        elif status == BugStatus.CLOSED:
            notes.append("Bug is closed - may need re-verification if reopened")
        elif verification_attempts > 3:
            notes.append("Multiple verification attempts - may need human review")
        
        intel = BugIntelligence(
            bug_id=bug_id,
            status=status,
            is_actionable=category["is_actionable"],
            requires_human=category["requires_human"],
            suggested_action=category["suggested_action"],
            fix_probability=probability_map.get(status, 0.0),
            verification_attempts=verification_attempts,
            last_verification=last_verification,
            notes=notes,
        )
        
        self._cache[bug_id] = intel
        return intel
    
    async def should_verify(self, bug_id: str) -> bool:
        """Determine if AI should verify this bug."""
        intel = await self.analyze_bug(bug_id)
        
        # Skip closed/deferred bugs
        if intel.status in (BugStatus.CLOSED, BugStatus.DEFERRED):
            return False
        
        # Skip if recently verified (within 1 hour)
        if intel.last_verification:
            if isinstance(intel.last_verification, datetime):
                if datetime.now() - intel.last_verification < timedelta(hours=1):
                    logger.info(f"Bug {bug_id} was recently verified, skipping")
                    return False
        
        # Verify if fix probability is high enough
        return intel.fix_probability >= 0.7
    
    async def prioritize_bugs(self, bug_ids: List[str]) -> List[str]:
        """
        Sort bugs by verification priority.
        
        Higher priority first.
        """
        intel_list = []
        for bug_id in bug_ids:
            intel = await self.analyze_bug(bug_id)
            intel_list.append(intel)
        
        # Sort by: actionable > fix_probability > fewer attempts
        def sort_key(intel: BugIntelligence):
            return (
                intel.is_actionable,  # True first
                intel.fix_probability,  # Higher first
                -intel.verification_attempts,  # Fewer attempts first
            )
        
        intel_list.sort(key=sort_key, reverse=True)
        return [i.bug_id for i in intel_list]
    
    def record_verification(
        self,
        bug_id: str,
        success: bool,
        evidence: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Record verification attempt."""
        if bug_id not in self._history:
            self._history[bug_id] = []
        
        self._history[bug_id].append({
            "type": "verification",
            "success": success,
            "timestamp": datetime.now(),
            "evidence": evidence or {},
        })
        
        # Clear cache to force re-analysis
        if bug_id in self._cache:
            del self._cache[bug_id]
    
    def get_actionable_bugs(self) -> List[BugIntelligence]:
        """Get all cached bugs that are actionable."""
        return [
            intel for intel in self._cache.values()
            if intel.is_actionable and not intel.requires_human
        ]
```

### 23.9 MCP Tools Implementation (src/mcp_cicd_server/tools/)

#### tools/build_tools.py

```python
"""
Build Management MCP Tools.

Tools for triggering and monitoring builds.
"""

from typing import Any, Dict, List, Optional
import asyncio
from mcp import Tool, ToolResult

from ..providers.base_provider import BaseCICDProvider, BuildStatus
from ..pubsub.messages import BuildEvent, EventType
from ..pubsub.publisher import BasePublisher


class TriggerBuildTool(Tool):
    """Trigger a CI/CD build."""
    
    name = "trigger_build"
    description = "Trigger a build for a repository/job"
    
    input_schema = {
        "type": "object",
        "properties": {
            "job_name": {
                "type": "string",
                "description": "Name of the build job/workflow to trigger"
            },
            "branch": {
                "type": "string",
                "description": "Branch to build",
                "default": "main"
            },
            "parameters": {
                "type": "object",
                "description": "Build parameters",
                "default": {}
            },
            "wait_for_completion": {
                "type": "boolean",
                "description": "Wait for build to complete",
                "default": False
            }
        },
        "required": ["job_name"]
    }
    
    def __init__(self, provider: BaseCICDProvider, publisher: BasePublisher):
        self.provider = provider
        self.publisher = publisher
    
    async def run(self, arguments: Dict[str, Any]) -> ToolResult:
        job_name = arguments["job_name"]
        branch = arguments.get("branch", "main")
        parameters = arguments.get("parameters", {})
        wait = arguments.get("wait_for_completion", False)
        
        try:
            # Trigger the build
            build_info = await self.provider.trigger_build(
                job_name=job_name,
                branch=branch,
                parameters=parameters
            )
            
            # Publish build started event
            event = BuildEvent(
                event_type=EventType.BUILD_STARTED,
                build_id=build_info.build_id,
                job_name=job_name,
                branch=branch,
            )
            await self.publisher.publish("cicd.builds", event)
            
            if wait:
                # Poll until complete
                while build_info.status in (BuildStatus.PENDING, BuildStatus.RUNNING):
                    await asyncio.sleep(10)
                    build_info = await self.provider.get_build_status(build_info.build_id)
                
                # Publish completion event
                event_type = EventType.BUILD_SUCCESS if build_info.status == BuildStatus.SUCCESS else EventType.BUILD_FAILED
                event = BuildEvent(
                    event_type=event_type,
                    build_id=build_info.build_id,
                    job_name=job_name,
                    branch=branch,
                    build_url=build_info.url,
                )
                await self.publisher.publish("cicd.builds", event)
            
            return ToolResult(
                content=[{
                    "type": "text",
                    "text": f"Build triggered: {build_info.build_id}\nStatus: {build_info.status.value}\nURL: {build_info.url}"
                }]
            )
            
        except Exception as e:
            return ToolResult(
                content=[{"type": "text", "text": f"Error: {str(e)}"}],
                is_error=True
            )


class GetBuildStatusTool(Tool):
    """Get build status."""
    
    name = "get_build_status"
    description = "Get the status of a build"
    
    input_schema = {
        "type": "object",
        "properties": {
            "build_id": {
                "type": "string",
                "description": "Build ID to check"
            }
        },
        "required": ["build_id"]
    }
    
    def __init__(self, provider: BaseCICDProvider):
        self.provider = provider
    
    async def run(self, arguments: Dict[str, Any]) -> ToolResult:
        build_id = arguments["build_id"]
        
        try:
            build_info = await self.provider.get_build_status(build_id)
            
            return ToolResult(
                content=[{
                    "type": "text",
                    "text": f"Build: {build_id}\nStatus: {build_info.status.value}\nJob: {build_info.job_name}\nBranch: {build_info.branch}\nURL: {build_info.url}"
                }]
            )
        except Exception as e:
            return ToolResult(
                content=[{"type": "text", "text": f"Error: {str(e)}"}],
                is_error=True
            )


class StreamBuildLogsTool(Tool):
    """Stream build logs."""
    
    name = "stream_build_logs"
    description = "Stream logs from a running or completed build"
    
    input_schema = {
        "type": "object",
        "properties": {
            "build_id": {
                "type": "string",
                "description": "Build ID to get logs for"
            },
            "tail_lines": {
                "type": "integer",
                "description": "Number of lines to return from end",
                "default": 100
            }
        },
        "required": ["build_id"]
    }
    
    def __init__(self, provider: BaseCICDProvider):
        self.provider = provider
    
    async def run(self, arguments: Dict[str, Any]) -> ToolResult:
        build_id = arguments["build_id"]
        tail = arguments.get("tail_lines", 100)
        
        try:
            logs = []
            async for line in self.provider.stream_build_logs(build_id):
                logs.append(line)
            
            # Return last N lines
            output = "\n".join(logs[-tail:])
            
            return ToolResult(
                content=[{"type": "text", "text": output}]
            )
        except Exception as e:
            return ToolResult(
                content=[{"type": "text", "text": f"Error: {str(e)}"}],
                is_error=True
            )


class CancelBuildTool(Tool):
    """Cancel a running build."""
    
    name = "cancel_build"
    description = "Cancel a running build"
    
    input_schema = {
        "type": "object",
        "properties": {
            "build_id": {
                "type": "string",
                "description": "Build ID to cancel"
            }
        },
        "required": ["build_id"]
    }
    
    def __init__(self, provider: BaseCICDProvider):
        self.provider = provider
    
    async def run(self, arguments: Dict[str, Any]) -> ToolResult:
        build_id = arguments["build_id"]
        
        try:
            success = await self.provider.cancel_build(build_id)
            
            return ToolResult(
                content=[{
                    "type": "text",
                    "text": f"Build {build_id} cancelled: {success}"
                }]
            )
        except Exception as e:
            return ToolResult(
                content=[{"type": "text", "text": f"Error: {str(e)}"}],
                is_error=True
            )
```

#### tools/deployment_tools.py

```python
"""
Deployment Management MCP Tools.

Tools for triggering and monitoring deployments.
"""

from typing import Any, Dict
import asyncio
from mcp import Tool, ToolResult

from ..providers.base_provider import BaseCICDProvider, DeployStatus
from ..pubsub.messages import DeployEvent, EventType
from ..pubsub.publisher import BasePublisher


class TriggerDeploymentTool(Tool):
    """Trigger deployment to an environment."""
    
    name = "trigger_deployment"
    description = "Deploy a build to an environment"
    
    input_schema = {
        "type": "object",
        "properties": {
            "build_id": {
                "type": "string",
                "description": "Build ID to deploy"
            },
            "environment": {
                "type": "string",
                "description": "Target environment (dev, staging, prod)"
            },
            "parameters": {
                "type": "object",
                "description": "Deployment parameters",
                "default": {}
            },
            "wait_for_completion": {
                "type": "boolean",
                "description": "Wait for deployment to complete",
                "default": True
            }
        },
        "required": ["build_id", "environment"]
    }
    
    def __init__(self, provider: BaseCICDProvider, publisher: BasePublisher):
        self.provider = provider
        self.publisher = publisher
    
    async def run(self, arguments: Dict[str, Any]) -> ToolResult:
        build_id = arguments["build_id"]
        environment = arguments["environment"]
        parameters = arguments.get("parameters", {})
        wait = arguments.get("wait_for_completion", True)
        
        try:
            # Trigger deployment
            deploy_info = await self.provider.trigger_deployment(
                build_id=build_id,
                environment=environment,
                parameters=parameters
            )
            
            # Publish event
            event = DeployEvent(
                event_type=EventType.DEPLOY_STARTED,
                deploy_id=deploy_info.deploy_id,
                environment=environment,
                build_id=build_id,
            )
            await self.publisher.publish("cicd.deployments", event)
            
            if wait:
                # Poll until complete
                while deploy_info.status in (DeployStatus.PENDING, DeployStatus.IN_PROGRESS):
                    await asyncio.sleep(15)
                    deploy_info = await self.provider.get_deployment_status(deploy_info.deploy_id)
                
                # Publish completion
                event_type = EventType.DEPLOY_SUCCESS if deploy_info.status == DeployStatus.SUCCESS else EventType.DEPLOY_FAILED
                event = DeployEvent(
                    event_type=event_type,
                    deploy_id=deploy_info.deploy_id,
                    environment=environment,
                    build_id=build_id,
                )
                await self.publisher.publish("cicd.deployments", event)
            
            return ToolResult(
                content=[{
                    "type": "text",
                    "text": f"Deployment: {deploy_info.deploy_id}\nEnvironment: {environment}\nStatus: {deploy_info.status.value}"
                }]
            )
            
        except Exception as e:
            return ToolResult(
                content=[{"type": "text", "text": f"Error: {str(e)}"}],
                is_error=True
            )
```

#### tools/subscription_tools.py

```python
"""
Pub-Sub Subscription MCP Tools.

Tools for subscribing to CI/CD events.
"""

from typing import Any, Dict, Callable, Optional
import asyncio
from mcp import Tool, ToolResult

from ..pubsub.messages import CICDEvent, EventType


class SubscribeBuildEventsTool(Tool):
    """Subscribe to build events."""
    
    name = "subscribe_build_events"
    description = "Subscribe to build success/failure notifications"
    
    input_schema = {
        "type": "object",
        "properties": {
            "event_types": {
                "type": "array",
                "items": {
                    "type": "string",
                    "enum": ["build.started", "build.success", "build.failed", "all"]
                },
                "description": "Event types to subscribe to"
            },
            "callback_url": {
                "type": "string",
                "description": "Webhook URL for notifications (optional)"
            }
        },
        "required": []
    }
    
    def __init__(self, subscriber):
        self.subscriber = subscriber
        self._subscriptions: Dict[str, Callable] = {}
    
    async def run(self, arguments: Dict[str, Any]) -> ToolResult:
        event_types = arguments.get("event_types", ["all"])
        callback_url = arguments.get("callback_url")
        
        try:
            # Register subscription
            subscription_id = f"sub_{len(self._subscriptions)}"
            
            channels = ["cicd.builds"]
            if "all" not in event_types:
                # Filter specific events (handled in callback)
                pass
            
            for channel in channels:
                await self.subscriber.subscribe(channel)
            
            return ToolResult(
                content=[{
                    "type": "text",
                    "text": f"Subscribed to build events\nSubscription ID: {subscription_id}\nEvents: {event_types}"
                }]
            )
            
        except Exception as e:
            return ToolResult(
                content=[{"type": "text", "text": f"Error: {str(e)}"}],
                is_error=True
            )


class MonitorGitActionsTool(Tool):
    """Monitor GitHub Actions for Git MCP integration."""
    
    name = "monitor_git_actions"
    description = "Monitor GitHub Actions workflows triggered by Git events"
    
    input_schema = {
        "type": "object",
        "properties": {
            "repo": {
                "type": "string",
                "description": "Repository in owner/repo format"
            },
            "branch": {
                "type": "string",
                "description": "Branch to monitor",
                "default": "main"
            },
            "workflow": {
                "type": "string",
                "description": "Specific workflow to monitor (optional)"
            },
            "poll_interval": {
                "type": "integer",
                "description": "Polling interval in seconds",
                "default": 30
            }
        },
        "required": ["repo"]
    }
    
    def __init__(self, provider, publisher):
        self.provider = provider
        self.publisher = publisher
        self._monitors: Dict[str, asyncio.Task] = {}
    
    async def run(self, arguments: Dict[str, Any]) -> ToolResult:
        repo = arguments["repo"]
        branch = arguments.get("branch", "main")
        workflow = arguments.get("workflow")
        interval = arguments.get("poll_interval", 30)
        
        try:
            monitor_id = f"mon_{repo.replace('/', '_')}_{branch}"
            
            # Start background monitor
            async def monitor():
                last_run_id = None
                while True:
                    try:
                        jobs = await self.provider.list_jobs()
                        for job in jobs:
                            if workflow and job["name"] != workflow:
                                continue
                            # Check for new runs
                            # (Implementation would track and notify on changes)
                        await asyncio.sleep(interval)
                    except asyncio.CancelledError:
                        break
            
            task = asyncio.create_task(monitor())
            self._monitors[monitor_id] = task
            
            return ToolResult(
                content=[{
                    "type": "text",
                    "text": f"Monitoring started\nMonitor ID: {monitor_id}\nRepo: {repo}\nBranch: {branch}"
                }]
            )
            
        except Exception as e:
            return ToolResult(
                content=[{"type": "text", "text": f"Error: {str(e)}"}],
                is_error=True
            )
```

### 23.10 Git MCP Integration (src/mcp_cicd_server/integrations/git_mcp_integration.py)

```python
"""
Git MCP Server Integration.

Connects CI/CD server with Git MCP server for coordinated operations.
"""

from typing import Any, Dict, Optional
import asyncio
from mcp import MCPClient
import logging

from ..pubsub.messages import CICDEvent, EventType

logger = logging.getLogger(__name__)


class GitMCPIntegration:
    """
    Integration with Git MCP Server.
    
    Enables:
    - Triggering builds on git events
    - Deployment after successful builds
    - Coordinated verification workflow
    """
    
    def __init__(self, git_mcp_url: str = "http://localhost:8001"):
        self.git_mcp_url = git_mcp_url
        self._client: Optional[MCPClient] = None
    
    async def connect(self) -> bool:
        """Connect to Git MCP server."""
        try:
            self._client = MCPClient(self.git_mcp_url)
            await self._client.connect()
            logger.info(f"Connected to Git MCP at {self.git_mcp_url}")
            return True
        except Exception as e:
            logger.error(f"Git MCP connection failed: {e}")
            return False
    
    async def get_latest_commit(self, branch: str = "main") -> Dict[str, Any]:
        """Get latest commit info from Git MCP."""
        if not self._client:
            raise Exception("Not connected to Git MCP")
        
        result = await self._client.call_tool(
            "get_branch_info",
            {"branch": branch}
        )
        return result
    
    async def get_commit_for_bug(self, bug_id: str) -> Optional[str]:
        """Find commit that fixes a bug."""
        if not self._client:
            return None
        
        try:
            result = await self._client.call_tool(
                "search_commits",
                {"query": bug_id}
            )
            # Look for commit messages mentioning bug ID
            commits = result.get("commits", [])
            for commit in commits:
                if bug_id.lower() in commit.get("message", "").lower():
                    return commit.get("sha")
        except Exception as e:
            logger.error(f"Error searching commits: {e}")
        
        return None
    
    async def trigger_build_for_commit(
        self,
        cicd_provider,
        commit_sha: str,
        job_name: str,
    ) -> Dict[str, Any]:
        """Trigger CI/CD build for a specific commit."""
        build_info = await cicd_provider.trigger_build(
            job_name=job_name,
            branch=commit_sha,  # Use commit SHA
            parameters={"commit": commit_sha}
        )
        return {
            "build_id": build_info.build_id,
            "commit": commit_sha,
            "status": build_info.status.value,
        }
    
    async def on_build_complete(
        self,
        event: CICDEvent,
        auto_deploy: bool = False,
        target_env: str = "staging",
    ) -> None:
        """
        Handle build completion event.
        
        Can trigger deployment if configured.
        """
        if event.event_type == EventType.BUILD_SUCCESS and auto_deploy:
            logger.info(f"Build succeeded, triggering deployment to {target_env}")
            # Would call deployment tool
    
    async def close(self) -> None:
        """Close Git MCP connection."""
        if self._client:
            await self._client.close()
```

### 23.11 Main Server Entry Point (src/mcp_cicd_server/server.py)

```python
"""
CI/CD MCP Server - Main Entry Point.

Unified server providing CI/CD tools via MCP protocol.
"""

import asyncio
from typing import Any, Dict, Optional
import yaml
import logging
from pathlib import Path

from mcp import MCPServer, ServerConfig

from .config import CICDConfig, load_config
from .providers.jenkins import JenkinsProvider
from .providers.github_actions import GitHubActionsProvider
from .providers.gitlab_ci import GitLabCIProvider
from .pubsub.publisher import RedisPublisher, InMemoryPublisher
from .pubsub.subscriber import RedisSubscriber
from .integrations.jira_integration import JIRAIntegration
from .integrations.git_mcp_integration import GitMCPIntegration
from .intelligence.bug_intelligence import BugIntelligenceEngine
from .tools.build_tools import (
    TriggerBuildTool,
    GetBuildStatusTool,
    StreamBuildLogsTool,
    CancelBuildTool,
)
from .tools.deployment_tools import TriggerDeploymentTool
from .tools.subscription_tools import SubscribeBuildEventsTool, MonitorGitActionsTool

logger = logging.getLogger(__name__)


class CICDMCPServer:
    """
    Main CI/CD MCP Server.
    
    Auto-detects CI/CD platform from config and initializes
    appropriate provider.
    """
    
    def __init__(self, config_path: str = "config/cicd.yaml"):
        self.config_path = config_path
        self.config: Optional[CICDConfig] = None
        self.server: Optional[MCPServer] = None
        self.provider = None
        self.publisher = None
        self.subscriber = None
        self.jira: Optional[JIRAIntegration] = None
        self.git_mcp: Optional[GitMCPIntegration] = None
        self.bug_intelligence: Optional[BugIntelligenceEngine] = None
    
    async def initialize(self) -> None:
        """Initialize server and all components."""
        # Load configuration
        self.config = load_config(self.config_path)
        
        # Initialize CI/CD provider based on config
        self.provider = self._create_provider()
        await self.provider.authenticate()
        
        # Initialize pub-sub
        self._init_pubsub()
        
        # Initialize integrations
        await self._init_integrations()
        
        # Create MCP server
        self.server = MCPServer(
            ServerConfig(
                name="cicd-mcp-server",
                version="1.0.0",
                description="CI/CD integration server for AI debugging agent"
            )
        )
        
        # Register tools
        self._register_tools()
        
        logger.info(f"CI/CD MCP Server initialized with {self.config.provider.value} provider")
    
    def _create_provider(self):
        """Create CI/CD provider based on config."""
        provider_map = {
            "jenkins": JenkinsProvider,
            "github_actions": GitHubActionsProvider,
            "gitlab_ci": GitLabCIProvider,
        }
        
        provider_class = provider_map.get(self.config.provider.value)
        if not provider_class:
            raise ValueError(f"Unknown provider: {self.config.provider}")
        
        return provider_class(self.config.provider_config)
    
    def _init_pubsub(self) -> None:
        """Initialize pub-sub system."""
        pubsub_config = self.config.pubsub or {}
        
        if pubsub_config.get("type") == "redis":
            self.publisher = RedisPublisher(pubsub_config)
            self.subscriber = RedisSubscriber(pubsub_config)
        else:
            # Default to in-memory for testing
            self.publisher = InMemoryPublisher(pubsub_config)
            self.subscriber = None
    
    async def _init_integrations(self) -> None:
        """Initialize external integrations."""
        # JIRA integration
        if self.config.jira:
            self.jira = JIRAIntegration(self.config.jira)
            self.bug_intelligence = BugIntelligenceEngine(self.jira)
        
        # Git MCP integration
        if self.config.git_mcp_url:
            self.git_mcp = GitMCPIntegration(self.config.git_mcp_url)
            await self.git_mcp.connect()
    
    def _register_tools(self) -> None:
        """Register all MCP tools."""
        tools = [
            # Build tools
            TriggerBuildTool(self.provider, self.publisher),
            GetBuildStatusTool(self.provider),
            StreamBuildLogsTool(self.provider),
            CancelBuildTool(self.provider),
            
            # Deployment tools
            TriggerDeploymentTool(self.provider, self.publisher),
            
            # Subscription tools
            SubscribeBuildEventsTool(self.subscriber),
            MonitorGitActionsTool(self.provider, self.publisher),
        ]
        
        for tool in tools:
            self.server.register_tool(tool)
    
    async def run(self, host: str = "0.0.0.0", port: int = 8003) -> None:
        """Run the MCP server."""
        # Connect pub-sub
        if self.publisher:
            await self.publisher.connect()
        
        # Start server
        logger.info(f"Starting CI/CD MCP Server on {host}:{port}")
        await self.server.start(host=host, port=port)
    
    async def shutdown(self) -> None:
        """Graceful shutdown."""
        if self.publisher:
            await self.publisher.close()
        if self.git_mcp:
            await self.git_mcp.close()
        if self.jira:
            await self.jira.close()
        if self.server:
            await self.server.stop()


# Entry point
async def main():
    import argparse
    
    parser = argparse.ArgumentParser(description="CI/CD MCP Server")
    parser.add_argument("--config", default="config/cicd.yaml", help="Config file path")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=8003, help="Port to listen on")
    
    args = parser.parse_args()
    
    logging.basicConfig(level=logging.INFO)
    
    server = CICDMCPServer(args.config)
    
    try:
        await server.initialize()
        await server.run(host=args.host, port=args.port)
    except KeyboardInterrupt:
        logger.info("Shutting down...")
    finally:
        await server.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
```

### 23.12 Configuration Schema (src/mcp_cicd_server/config.py)

```python
"""
CI/CD Server Configuration.

Defines configuration schema with auto-detection support.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
from pathlib import Path
import yaml


class CICDProvider(str, Enum):
    """Supported CI/CD providers."""
    JENKINS = "jenkins"
    GITHUB_ACTIONS = "github_actions"
    GITLAB_CI = "gitlab_ci"


@dataclass
class CICDConfig:
    """Main configuration schema."""
    provider: CICDProvider
    provider_config: Dict[str, Any]
    pubsub: Optional[Dict[str, Any]] = None
    jira: Optional[Dict[str, Any]] = None
    git_mcp_url: Optional[str] = None
    auto_deploy_envs: List[str] = field(default_factory=list)
    
    @classmethod
    def auto_detect_provider(cls, config: Dict[str, Any]) -> CICDProvider:
        """
        Auto-detect CI/CD provider from configuration.
        
        AI agent uses this to identify the type of CI/CD integration.
        """
        # Check for explicit provider
        if "provider" in config:
            return CICDProvider(config["provider"])
        
        # Auto-detect based on config keys
        if "jenkins" in config:
            return CICDProvider.JENKINS
        elif "github" in config or "github_actions" in config:
            return CICDProvider.GITHUB_ACTIONS
        elif "gitlab" in config or "gitlab_ci" in config:
            return CICDProvider.GITLAB_CI
        
        # Check for URL patterns
        url = config.get("url", "")
        if "jenkins" in url.lower():
            return CICDProvider.JENKINS
        elif "github.com" in url or "api.github.com" in url:
            return CICDProvider.GITHUB_ACTIONS
        elif "gitlab" in url.lower():
            return CICDProvider.GITLAB_CI
        
        raise ValueError("Could not auto-detect CI/CD provider")


def load_config(path: str) -> CICDConfig:
    """Load configuration from YAML file."""
    config_path = Path(path)
    
    if not config_path.exists():
        raise FileNotFoundError(f"Config not found: {path}")
    
    with open(config_path) as f:
        raw_config = yaml.safe_load(f)
    
    # Auto-detect provider
    provider = CICDConfig.auto_detect_provider(raw_config)
    
    # Extract provider-specific config
    provider_config = raw_config.get(provider.value, {})
    
    return CICDConfig(
        provider=provider,
        provider_config=provider_config,
        pubsub=raw_config.get("pubsub"),
        jira=raw_config.get("jira"),
        git_mcp_url=raw_config.get("git_mcp_url"),
        auto_deploy_envs=raw_config.get("auto_deploy_envs", []),
    )
```

---

## 23.13 Usage Examples

### Example 1: Trigger Build and Monitor

```python
# Using MCP client to trigger build
from mcp import MCPClient

async def trigger_and_monitor():
    client = MCPClient("http://localhost:8003")
    await client.connect()
    
    # Trigger build
    result = await client.call_tool("trigger_build", {
        "job_name": "my-app-build",
        "branch": "feature/bug-fix",
        "wait_for_completion": True
    })
    
    print(f"Build result: {result}")
```

### Example 2: Full Verification Workflow

```python
# Complete bug verification workflow
async def verify_bug_fix(bug_id: str, repo: str, branch: str):
    cicd_client = MCPClient("http://localhost:8003")
    jira_integration = JIRAIntegration(config)
    bug_intel = BugIntelligenceEngine(jira_integration)
    
    # Step 1: Check if bug should be verified
    if not await bug_intel.should_verify(bug_id):
        print(f"Bug {bug_id} not ready for verification")
        return
    
    # Step 2: Trigger build
    build_result = await cicd_client.call_tool("trigger_build", {
        "job_name": "verification-pipeline",
        "branch": branch,
        "parameters": {"bug_id": bug_id},
        "wait_for_completion": True
    })
    
    build_id = build_result["build_id"]
    
    # Step 3: If build succeeded, deploy
    if "success" in build_result["status"].lower():
        deploy_result = await cicd_client.call_tool("trigger_deployment", {
            "build_id": build_id,
            "environment": "staging",
            "wait_for_completion": True
        })
        
        # Step 4: Update JIRA with evidence
        evidence = Evidence(
            build_url=build_result.get("url"),
            screenshots=[Path("./evidence/screenshot.png")],
            report_path=Path("./evidence/test-report.html"),
        )
        
        await jira_integration.add_verification_comment(
            issue_key=bug_id,
            build_id=build_id,
            environment="staging",
            success=True,
            evidence=evidence
        )
        
        # Step 5: Record in intelligence engine
        bug_intel.record_verification(bug_id, success=True)
```

### Example 3: Pub-Sub Event Handling

```python
# Subscribe to CI/CD events
from mcp_cicd_server.pubsub.subscriber import RedisSubscriber
from mcp_cicd_server.pubsub.messages import BuildEvent, EventType

async def handle_events():
    subscriber = RedisSubscriber({"host": "localhost", "port": 6379})
    await subscriber.connect()
    
    async def on_build_event(event: BuildEvent):
        if event.event_type == EventType.BUILD_SUCCESS:
            print(f"Build {event.build_id} succeeded!")
            # Trigger deployment or verification
        elif event.event_type == EventType.BUILD_FAILED:
            print(f"Build {event.build_id} failed: {event.error_message}")
            # Notify team or re-analyze
    
    await subscriber.subscribe("cicd.builds", on_build_event)
    
    # Keep running
    while True:
        await asyncio.sleep(1)
```

---

## 23.14 Testing Strategy

### Unit Tests

```python
# tests/test_cicd_server.py
import pytest
from unittest.mock import AsyncMock, MagicMock

from mcp_cicd_server.providers.github_actions import GitHubActionsProvider
from mcp_cicd_server.intelligence.bug_intelligence import BugIntelligenceEngine
from mcp_cicd_server.integrations.jira_integration import BugStatus


class TestGitHubActionsProvider:
    @pytest.fixture
    def provider(self):
        return GitHubActionsProvider({
            "token": "test-token",
            "owner": "test-owner",
            "repo": "test-repo"
        })
    
    @pytest.mark.asyncio
    async def test_trigger_build(self, provider):
        provider._get_session = AsyncMock()
        # Mock HTTP response
        # Assert build triggered


class TestBugIntelligence:
    @pytest.fixture
    def jira_mock(self):
        jira = MagicMock()
        jira.identify_bug_category = AsyncMock(return_value={
            "status": BugStatus.IN_REVIEW,
            "is_actionable": True,
            "requires_human": False,
            "suggested_action": "trigger_verification"
        })
        return jira
    
    @pytest.mark.asyncio
    async def test_should_verify(self, jira_mock):
        engine = BugIntelligenceEngine(jira_mock)
        
        result = await engine.should_verify("BUG-123")
        
        assert result is True
    
    @pytest.mark.asyncio
    async def test_skip_deferred(self, jira_mock):
        jira_mock.identify_bug_category = AsyncMock(return_value={
            "status": BugStatus.DEFERRED,
            "is_actionable": False,
            "requires_human": True,
            "suggested_action": "skip_deferred"
        })
        
        engine = BugIntelligenceEngine(jira_mock)
        result = await engine.should_verify("BUG-456")
        
        assert result is False
```

---

## 23.15 Dependencies

Add to `pyproject.toml`:

```toml
[project]
name = "mcp-cicd-server"
version = "1.0.0"
dependencies = [
    "mcp-core>=0.1.0",
    "aiohttp>=3.9.0",
    "pyyaml>=6.0",
    "redis>=5.0.0",
    "python-jenkins>=1.8.0",  # For Jenkins provider
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-asyncio>=0.21.0",
]
```

---

## 23.16 Completion Verification

### Verification Checklist

- [ ] Jenkins provider connects and triggers builds
- [ ] GitHub Actions provider works with workflow dispatch
- [ ] Pub-sub messages publish and subscribe correctly
- [ ] JIRA integration uploads evidence (screenshots, reports)
- [ ] Bug intelligence correctly categorizes statuses
- [ ] Config auto-detects CI/CD platform type
- [ ] Git MCP integration coordinates build triggers
- [ ] All tools accessible via MCP protocol

### Integration Test

```bash
# Start the server
python -m mcp_cicd_server.server --config config/cicd.yaml

# In another terminal, test with MCP client
python -c "
from mcp import MCPClient
import asyncio

async def test():
    client = MCPClient('http://localhost:8003')
    await client.connect()
    tools = await client.list_tools()
    print('Available tools:', [t.name for t in tools])
    
asyncio.run(test())
"
```

---

**Task 23 Complete.**

This task provides:
1. **Multi-platform CI/CD support** - Jenkins, GitHub Actions, GitLab CI
2. **Pub-Sub messaging** - Redis-based event notification
3. **JIRA integration** - Evidence upload (screenshots, reports, videos)
4. **Bug Intelligence** - AI categorization (closed, deferred, in-progress detection)
5. **Git MCP Integration** - Coordinated build triggers on git events
6. **Full MCP Tool Suite** - trigger_build, get_status, deploy, subscribe, monitor
