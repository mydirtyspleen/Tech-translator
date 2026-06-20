"""
Unit and integration tests for the graph builder and metrics computation.
Tests edge creation, PageRank, centrality, instability, and coupling metrics.
"""

from __future__ import annotations

import pytest

from atom_platform.core.relationships.graph_builder import GraphBuilder
from atom_platform.core.shared.models import (
    ASTMetadata,
    ClassDef,
    FunctionDef,
    GraphNode,
    ImportRef,
    Language,
    NodeKind,
)


def _make_node(file_path: str, lang: Language = Language.PYTHON) -> GraphNode:
    return GraphNode(
        node_id=GraphNode.make_id(file_path),
        label=file_path.split("/")[-1],
        kind=NodeKind.MODULE,
        file_path=file_path,
        language=lang,
        line_count=50,
    )


def _make_ast(file_path: str, imports: list[str] = None) -> ASTMetadata:
    meta = ASTMetadata(file_path=file_path, language=Language.PYTHON, line_count=50)
    for mod in (imports or []):
        meta.imports.append(ImportRef(module=mod, is_from=False, line=1))
    return meta


def test_empty_graph() -> None:
    builder = GraphBuilder()
    state = builder.build({}, {})
    assert state.node_count() == 0
    assert state.edge_count() == 0


def test_nodes_added() -> None:
    builder = GraphBuilder()
    nodes = {
        GraphNode.make_id("/repo/a.py"): _make_node("/repo/a.py"),
        GraphNode.make_id("/repo/b.py"): _make_node("/repo/b.py"),
    }
    asts = {
        "/repo/a.py": _make_ast("/repo/a.py"),
        "/repo/b.py": _make_ast("/repo/b.py"),
    }
    state = builder.build(nodes, asts)
    assert state.node_count() == 2


def test_import_edge_created() -> None:
    builder = GraphBuilder()
    nodes = {
        GraphNode.make_id("/repo/main.py"): _make_node("/repo/main.py"),
        GraphNode.make_id("/repo/utils.py"): _make_node("/repo/utils.py"),
    }
    asts = {
        "/repo/main.py": _make_ast("/repo/main.py", imports=["utils"]),
        "/repo/utils.py": _make_ast("/repo/utils.py"),
    }
    state = builder.build(nodes, asts)
    import_edges = [e for e in state.edges if e.relation == "IMPORTS"]
    assert len(import_edges) >= 1
    src_id = GraphNode.make_id("/repo/main.py")
    tgt_id = GraphNode.make_id("/repo/utils.py")
    assert any(e.source_id == src_id and e.target_id == tgt_id for e in import_edges)


def test_no_self_loop_edges() -> None:
    builder = GraphBuilder()
    nodes = {GraphNode.make_id("/repo/main.py"): _make_node("/repo/main.py")}
    asts = {"/repo/main.py": _make_ast("/repo/main.py", imports=["main"])}
    state = builder.build(nodes, asts)
    for edge in state.edges:
        assert edge.source_id != edge.target_id


def test_metrics_computed() -> None:
    builder = GraphBuilder()
    nodes = {
        GraphNode.make_id(f"/repo/m{i}.py"): _make_node(f"/repo/m{i}.py")
        for i in range(5)
    }
    asts = {
        "/repo/m0.py": _make_ast("/repo/m0.py", imports=["m1", "m2"]),
        "/repo/m1.py": _make_ast("/repo/m1.py", imports=["m3"]),
        "/repo/m2.py": _make_ast("/repo/m2.py", imports=["m3"]),
        "/repo/m3.py": _make_ast("/repo/m3.py"),
        "/repo/m4.py": _make_ast("/repo/m4.py"),
    }
    state = builder.build(nodes, asts)
    assert "density" in state.metrics
    assert "node_count" in state.metrics
    assert state.metrics["node_count"] == 5
    for node in state.nodes.values():
        assert 0.0 <= node.importance_score
        assert 0.0 <= node.risk_score
        assert 0.0 <= node.centrality


def test_hub_node_has_higher_centrality() -> None:
    builder = GraphBuilder()
    hub_path = "/repo/hub.py"
    nodes = {GraphNode.make_id(p): _make_node(p) for p in [
        hub_path, "/repo/a.py", "/repo/b.py", "/repo/c.py"
    ]}
    asts = {
        hub_path: _make_ast(hub_path),
        "/repo/a.py": _make_ast("/repo/a.py", imports=["hub"]),
        "/repo/b.py": _make_ast("/repo/b.py", imports=["hub"]),
        "/repo/c.py": _make_ast("/repo/c.py", imports=["hub"]),
    }
    state = builder.build(nodes, asts)
    hub_node = state.nodes[GraphNode.make_id(hub_path)]
    others = [n for nid, n in state.nodes.items() if nid != GraphNode.make_id(hub_path)]
    assert hub_node.centrality >= max(n.centrality for n in others)


def test_inheritance_edge_created() -> None:
    builder = GraphBuilder()
    base_path = "/repo/base.py"
    child_path = "/repo/child.py"
    nodes = {
        GraphNode.make_id(base_path): _make_node(base_path),
        GraphNode.make_id(child_path): _make_node(child_path),
    }
    base_ast = ASTMetadata(file_path=base_path, language=Language.PYTHON)
    base_ast.classes.append(ClassDef(name="Base"))
    child_ast = ASTMetadata(file_path=child_path, language=Language.PYTHON)
    child_ast.classes.append(ClassDef(name="Child", bases=["Base"]))
    asts = {base_path: base_ast, child_path: child_ast}
    state = builder.build(nodes, asts)
    inherit_edges = [e for e in state.edges if e.relation == "INHERITS"]
    assert len(inherit_edges) >= 1


def test_instability_leaf_node() -> None:
    builder = GraphBuilder()
    nodes = {
        GraphNode.make_id("/repo/a.py"): _make_node("/repo/a.py"),
        GraphNode.make_id("/repo/b.py"): _make_node("/repo/b.py"),
    }
    asts = {
        "/repo/a.py": _make_ast("/repo/a.py", imports=["b"]),
        "/repo/b.py": _make_ast("/repo/b.py"),
    }
    state = builder.build(nodes, asts)
    a_node = state.nodes[GraphNode.make_id("/repo/a.py")]
    b_node = state.nodes[GraphNode.make_id("/repo/b.py")]
    assert a_node.instability >= b_node.instability
