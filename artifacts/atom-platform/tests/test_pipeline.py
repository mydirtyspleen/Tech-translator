"""
Integration tests for the full analysis pipeline.
Exercises a real temp-directory repository end-to-end.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from atom_platform.core.shared.models import ScanConfig, SemanticRole
from atom_platform.pipeline.orchestrator import AnalysisPipeline


@pytest.fixture
def sample_repo(tmp_path: Path) -> Path:
    """Build a minimal Python repo with known relationships."""
    (tmp_path / "models.py").write_text("""\
from pydantic import BaseModel
from typing import Optional

class User(BaseModel):
    name: str
    email: str
    age: Optional[int] = None
""")
    (tmp_path / "service.py").write_text("""\
from models import User

class UserService:
    def __init__(self):
        self._users: list = []

    def create(self, name: str, email: str) -> User:
        user = User(name=name, email=email)
        self._users.append(user)
        return user

    async def fetch_all(self) -> list:
        return list(self._users)
""")
    (tmp_path / "api.py").write_text("""\
from fastapi import FastAPI
from service import UserService

app = FastAPI()
svc = UserService()

@app.get("/users")
async def list_users():
    return await svc.fetch_all()

@app.post("/users")
async def create_user(name: str, email: str):
    return svc.create(name, email)
""")
    (tmp_path / "config.py").write_text("""\
DATABASE_URL = "postgresql://localhost/dev"
DEBUG = True
APP_NAME = "ATOM_TEST"
""")
    test_dir = tmp_path / "tests"
    test_dir.mkdir()
    (test_dir / "__init__.py").write_text("")
    (test_dir / "test_service.py").write_text("""\
import pytest
from service import UserService

def test_create_user():
    svc = UserService()
    user = svc.create("Alice", "alice@example.com")
    assert user.name == "Alice"
""")
    return tmp_path


def test_pipeline_runs(sample_repo: Path, tmp_path: Path) -> None:
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=str(tmp_path / "output"),
        export_formats=["json"],
    )
    pipeline = AnalysisPipeline()
    result = pipeline.run(config)
    assert result.files_scanned >= 4
    assert result.graph.node_count() >= 4
    assert result.duration_seconds > 0.0


def test_pipeline_graph_has_edges(sample_repo: Path, tmp_path: Path) -> None:
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=str(tmp_path / "output"),
        export_formats=[],
    )
    pipeline = AnalysisPipeline()
    result = pipeline.run(config)
    assert result.graph.edge_count() >= 1


def test_pipeline_semantic_roles_assigned(sample_repo: Path, tmp_path: Path) -> None:
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=str(tmp_path / "output"),
        export_formats=[],
    )
    pipeline = AnalysisPipeline()
    result = pipeline.run(config)
    roles = {n.semantic_role for n in result.graph.nodes.values()}
    assert SemanticRole.UNKNOWN not in roles or len(roles) > 1


def test_pipeline_api_node_classified(sample_repo: Path, tmp_path: Path) -> None:
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=str(tmp_path / "output"),
        export_formats=[],
    )
    pipeline = AnalysisPipeline()
    result = pipeline.run(config)
    api_nodes = [n for n in result.graph.nodes.values() if "api" in n.label.lower()]
    assert len(api_nodes) >= 1
    api_node = api_nodes[0]
    assert api_node.semantic_role == SemanticRole.API_LAYER


def test_pipeline_test_files_classified(sample_repo: Path, tmp_path: Path) -> None:
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=str(tmp_path / "output"),
        export_formats=[],
    )
    pipeline = AnalysisPipeline()
    result = pipeline.run(config)
    test_nodes = [n for n in result.graph.nodes.values() if "test" in n.label.lower()]
    assert len(test_nodes) >= 1
    assert all(n.semantic_role == SemanticRole.TESTING for n in test_nodes)


def test_pipeline_scores_normalized(sample_repo: Path, tmp_path: Path) -> None:
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=str(tmp_path / "output"),
        export_formats=[],
    )
    pipeline = AnalysisPipeline()
    result = pipeline.run(config)
    for node in result.graph.nodes.values():
        assert 0.0 <= node.importance_score <= 1.0
        assert 0.0 <= node.risk_score <= 1.0


def test_pipeline_json_export_created(sample_repo: Path, tmp_path: Path) -> None:
    output_dir = str(tmp_path / "output")
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=output_dir,
        export_formats=["json"],
    )
    pipeline = AnalysisPipeline()
    pipeline.run(config)
    assert (Path(output_dir) / "graph.json").exists()


def test_pipeline_html_export_created(sample_repo: Path, tmp_path: Path) -> None:
    output_dir = str(tmp_path / "output")
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=output_dir,
        export_formats=["html"],
    )
    pipeline = AnalysisPipeline()
    pipeline.run(config)
    dashboard = Path(output_dir) / "dashboard.html"
    assert dashboard.exists()
    content = dashboard.read_text()
    assert "cytoscape" in content.lower()


def test_pipeline_dot_export_created(sample_repo: Path, tmp_path: Path) -> None:
    output_dir = str(tmp_path / "output")
    config = ScanConfig(
        root_path=str(sample_repo),
        output_dir=output_dir,
        export_formats=["dot"],
    )
    pipeline = AnalysisPipeline()
    pipeline.run(config)
    assert (Path(output_dir) / "graph.dot").exists()
