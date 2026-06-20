"""
ATOM_PLATFORM interactive demo.

Builds a sample repository in-memory and runs the full analysis pipeline,
printing results to the console with rich formatting.

Run with:
    python demo/run_demo.py
"""

from __future__ import annotations

import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.table import Table

from atom_platform.core.events.bus import EventType, get_event_bus, reset_event_bus
from atom_platform.core.explainability.engine import ExplainabilityEngine
from atom_platform.core.shared.models import ScanConfig
from atom_platform.pipeline.orchestrator import AnalysisPipeline

console = Console()

SAMPLE_FILES: dict[str, str] = {
    "models/user.py": """\
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    name: str = Field(..., min_length=1)
    email: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class User(UserBase):
    id: int
    is_active: bool = True

class UserCreate(UserBase):
    password: str
""",
    "models/project.py": """\
from pydantic import BaseModel
from typing import List, Optional
from models.user import User

class Project(BaseModel):
    id: int
    name: str
    owner: User
    collaborators: List[User] = []
    description: Optional[str] = None
""",
    "services/user_service.py": """\
from typing import Optional, List
from models.user import User, UserCreate
from core.events import EventBus

class UserService:
    def __init__(self, bus: EventBus):
        self._users: dict = {}
        self._bus = bus
        self._next_id = 1

    async def create_user(self, data: UserCreate) -> User:
        user = User(id=self._next_id, name=data.name, email=data.email)
        self._users[user.id] = user
        self._next_id += 1
        self._bus.emit("user.created", user)
        return user

    async def get_user(self, user_id: int) -> Optional[User]:
        return self._users.get(user_id)

    async def list_users(self) -> List[User]:
        return list(self._users.values())

    async def delete_user(self, user_id: int) -> bool:
        if user_id in self._users:
            del self._users[user_id]
            return True
        return False
""",
    "api/routes/users.py": """\
from fastapi import APIRouter, HTTPException, Depends
from typing import List
from models.user import User, UserCreate
from services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/", response_model=List[User])
async def list_users(svc: UserService = Depends()):
    return await svc.list_users()

@router.post("/", response_model=User, status_code=201)
async def create_user(data: UserCreate, svc: UserService = Depends()):
    return await svc.create_user(data)

@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int, svc: UserService = Depends()):
    user = await svc.get_user(user_id)
    if not user:
        raise HTTPException(404, "User not found")
    return user

@router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: int, svc: UserService = Depends()):
    deleted = await svc.delete_user(user_id)
    if not deleted:
        raise HTTPException(404, "User not found")
""",
    "api/app.py": """\
from fastapi import FastAPI
from api.routes.users import router as users_router
from core.config import settings

app = FastAPI(title=settings.APP_NAME, version="1.0.0")
app.include_router(users_router)

@app.get("/healthz")
async def health():
    return {"status": "ok"}
""",
    "core/config.py": """\
from pydantic import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "SampleApp"
    DATABASE_URL: str = "postgresql://localhost/sampledb"
    DEBUG: bool = False
    SECRET_KEY: str = "dev-secret-change-in-prod"

    class Config:
        env_file = ".env"

settings = Settings()
""",
    "core/events.py": """\
from typing import Callable, Any
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)

class EventBus:
    def __init__(self):
        self._handlers: dict = defaultdict(list)

    def on(self, event: str, handler: Callable) -> None:
        self._handlers[event].append(handler)

    def emit(self, event: str, payload: Any = None) -> None:
        for handler in self._handlers.get(event, []):
            try:
                handler(payload)
            except Exception as e:
                logger.error("Event handler error: %s", e)
""",
    "core/graph_engine.py": """\
import networkx as nx
from typing import Dict, List, Any

class ArchitectureGraph:
    def __init__(self):
        self._graph = nx.DiGraph()

    def add_node(self, node_id: str, **attrs) -> None:
        self._graph.add_node(node_id, **attrs)

    def add_edge(self, src: str, dst: str, **attrs) -> None:
        self._graph.add_edge(src, dst, **attrs)

    def pagerank(self) -> Dict[str, float]:
        return nx.pagerank(self._graph)

    def centrality(self) -> Dict[str, float]:
        return nx.betweenness_centrality(self._graph)

    def density(self) -> float:
        return nx.density(self._graph)

    def communities(self) -> List[List[str]]:
        undirected = self._graph.to_undirected()
        return list(nx.community.greedy_modularity_communities(undirected))
""",
    "infrastructure/cache.py": """\
import redis
import json
from typing import Any, Optional

class RedisCache:
    def __init__(self, url: str = "redis://localhost:6379/0"):
        self._client = redis.Redis.from_url(url, decode_responses=True)

    def get(self, key: str) -> Optional[Any]:
        raw = self._client.get(key)
        return json.loads(raw) if raw else None

    def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        self._client.setex(key, ttl, json.dumps(value))

    def delete(self, key: str) -> None:
        self._client.delete(key)
""",
    "tests/test_users.py": """\
import pytest
from services.user_service import UserService
from models.user import UserCreate
from core.events import EventBus

@pytest.fixture
def svc():
    return UserService(EventBus())

@pytest.mark.asyncio
async def test_create_user(svc):
    data = UserCreate(name="Alice", email="alice@test.com", password="secret")
    user = await svc.create_user(data)
    assert user.name == "Alice"
    assert user.id == 1

@pytest.mark.asyncio
async def test_list_users(svc):
    data = UserCreate(name="Bob", email="bob@test.com", password="secret")
    await svc.create_user(data)
    users = await svc.list_users()
    assert len(users) == 1

@pytest.mark.asyncio
async def test_delete_user(svc):
    data = UserCreate(name="Carol", email="carol@test.com", password="secret")
    user = await svc.create_user(data)
    deleted = await svc.delete_user(user.id)
    assert deleted is True
""",
}


def build_sample_repo(directory: Path) -> None:
    for rel_path, content in SAMPLE_FILES.items():
        file_path = directory / rel_path
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(content, encoding="utf-8")


def main() -> None:
    console.print(Panel(
        "[bold cyan]ATOM_PLATFORM[/bold cyan] [dim]v1.0.0[/dim]\n"
        "[dim]AI-native semantic architecture intelligence engine[/dim]\n\n"
        "Scanning a sample Python microservice repository...",
        border_style="cyan",
        title="[bold]Interactive Demo",
    ))

    reset_event_bus()
    bus = get_event_bus()
    event_log: list[str] = []

    def log_event(e):
        event_log.append(f"{e.event_type.value} ← {e.source}")

    bus.subscribe_all(log_event)

    with tempfile.TemporaryDirectory() as tmpdir:
        repo_path = Path(tmpdir) / "sample_repo"
        repo_path.mkdir()
        build_sample_repo(repo_path)
        output_dir = Path(tmpdir) / "atom_output"

        config = ScanConfig(
            root_path=str(repo_path),
            output_dir=str(output_dir),
            export_formats=["json", "html", "dot", "markdown", "graphml"],
        )

        start = time.time()
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task = progress.add_task("Running ATOM_PLATFORM analysis pipeline...", total=None)
            pipeline = AnalysisPipeline()
            result = pipeline.run(config)
            progress.update(task, description="[green]Analysis complete.[/green]")

        duration = time.time() - start

    console.print()

    summary_table = Table(title="Scan Summary", show_header=True, header_style="bold cyan", border_style="dim")
    summary_table.add_column("Metric", style="dim")
    summary_table.add_column("Value", style="bold white")
    summary_table.add_row("Files Scanned", str(result.files_scanned))
    summary_table.add_row("Graph Nodes", str(result.graph.node_count()))
    summary_table.add_row("Graph Edges", str(result.graph.edge_count()))
    summary_table.add_row("Parse Errors", str(result.parse_errors))
    summary_table.add_row("Duration", f"{duration:.2f}s")
    console.print(summary_table)
    console.print()

    graph_table = Table(title="Graph Metrics", show_header=True, header_style="bold magenta", border_style="dim")
    graph_table.add_column("Metric", style="dim cyan")
    graph_table.add_column("Value", style="white")
    for k, v in result.graph.metrics.items():
        if isinstance(v, (int, float, str)):
            graph_table.add_row(k, str(round(v, 5) if isinstance(v, float) else v))
    console.print(graph_table)
    console.print()

    nodes_table = Table(title="Top 10 Nodes by Importance", show_header=True, header_style="bold yellow", border_style="dim")
    nodes_table.add_column("#", width=3)
    nodes_table.add_column("File", style="cyan")
    nodes_table.add_column("Semantic Role", style="yellow")
    nodes_table.add_column("Importance", justify="right")
    nodes_table.add_column("Risk", justify="right")
    nodes_table.add_column("Traits")

    sorted_nodes = sorted(result.graph.nodes.values(), key=lambda n: n.importance_score, reverse=True)
    for i, node in enumerate(sorted_nodes[:10], 1):
        risk_c = "red" if node.risk_score > 0.6 else "yellow" if node.risk_score > 0.3 else "green"
        traits_str = ", ".join(t.value for t in node.traits[:3]) or "—"
        nodes_table.add_row(
            str(i), node.label, node.semantic_role.value,
            f"{node.importance_score:.4f}",
            f"[{risk_c}]{node.risk_score:.4f}[/{risk_c}]",
            traits_str,
        )
    console.print(nodes_table)
    console.print()

    explainer = ExplainabilityEngine()
    if sorted_nodes:
        top_node = sorted_nodes[0]
        report = explainer.explain(top_node)
        console.print(Panel(
            report.summary_markdown,
            title=f"[bold cyan]Explainability — {top_node.label}[/bold cyan]",
            border_style="blue",
        ))

    console.print()
    console.print(Panel(
        "[bold green]ATOM_PLATFORM analysis complete.[/bold green]\n\n"
        f"Events emitted: [cyan]{len(event_log)}[/cyan]\n\n"
        "To run on your own codebase:\n"
        "  [yellow]atom scan /path/to/your/repo[/yellow]\n\n"
        "To start the API server:\n"
        "  [yellow]atom serve[/yellow]\n\n"
        "API docs will be at: [cyan]http://localhost:8000/api/docs[/cyan]",
        border_style="green",
        title="[bold]Done",
    ))


if __name__ == "__main__":
    main()
