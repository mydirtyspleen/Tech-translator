"""
Unit tests for the explainability engine.
"""

from __future__ import annotations

import pytest

from atom_platform.core.explainability.engine import ExplainabilityEngine
from atom_platform.core.shared.models import (
    ExplainabilityEntry,
    GraphNode,
    Language,
    NodeKind,
    SemanticRole,
    Trait,
)


def _make_node(importance: float = 0.5, risk: float = 0.4) -> GraphNode:
    node = GraphNode(
        node_id="abc123",
        label="service.py",
        kind=NodeKind.MODULE,
        file_path="/repo/service.py",
        language=Language.PYTHON,
        semantic_role=SemanticRole.SERVICE_LAYER,
        traits=[Trait.ASYNC, Trait.HTTP_EXPOSED],
        line_count=250,
        importance_score=importance,
        risk_score=risk,
        centrality=0.3,
        instability=0.6,
        coupling=0.4,
    )
    node.explainability.append(
        ExplainabilityEntry(
            rule_id="path_service",
            description="Service layer path pattern",
            evidence=["/repo/service.py"],
            heuristic="path_pattern_match",
            confidence=0.6,
        )
    )
    node.explainability.append(
        ExplainabilityEntry(
            rule_id="trait::ASYNC::async_functions",
            description="Async functions detected",
            evidence=["fetch_users"],
            heuristic="structural_async",
            confidence=1.0,
        )
    )
    return node


def test_explain_returns_report() -> None:
    engine = ExplainabilityEngine()
    node = _make_node()
    report = engine.explain(node)
    assert report.node_id == "abc123"
    assert report.semantic_role == SemanticRole.SERVICE_LAYER
    assert Trait.ASYNC in report.traits


def test_explain_importance_summary_populated() -> None:
    engine = ExplainabilityEngine()
    node = _make_node(importance=0.8)
    report = engine.explain(node)
    assert report.importance.score == 0.8
    assert len(report.importance.summary) > 0


def test_explain_risk_summary_populated() -> None:
    engine = ExplainabilityEngine()
    node = _make_node(risk=0.9)
    report = engine.explain(node)
    assert report.risk.score == 0.9
    assert "instability" in report.risk.summary.lower() or "coupling" in report.risk.summary.lower()


def test_classification_trace_separated_from_traits() -> None:
    engine = ExplainabilityEngine()
    node = _make_node()
    report = engine.explain(node)
    assert all(not e.rule_id.startswith("trait::") for e in report.classification_trace)
    assert all(e.rule_id.startswith("trait::") for e in report.trait_trace)


def test_markdown_output_contains_key_sections() -> None:
    engine = ExplainabilityEngine()
    node = _make_node()
    report = engine.explain(node)
    md = report.summary_markdown
    assert "## service.py" in md
    assert "Importance" in md
    assert "Risk" in md
    assert "Classification Reasoning" in md
    assert "Graph Position" in md


def test_to_dict_serializable() -> None:
    engine = ExplainabilityEngine()
    node = _make_node()
    report = engine.explain(node)
    d = report.to_dict()
    import json
    serialized = json.dumps(d)
    assert "service.py" in serialized
    assert "SERVICE_LAYER" in serialized


def test_explain_all() -> None:
    engine = ExplainabilityEngine()
    nodes = {f"n{i}": _make_node(importance=i * 0.1, risk=i * 0.05) for i in range(5)}
    reports = engine.explain_all(nodes)
    assert len(reports) == 5
    for nid in nodes:
        assert nid in reports
