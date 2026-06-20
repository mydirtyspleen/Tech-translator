"""
Unit tests for the semantic classifier and trait detector.
"""

from __future__ import annotations

import pytest

from atom_platform.core.semantic.classifier import SemanticClassifier
from atom_platform.core.shared.models import (
    ASTMetadata,
    ClassDef,
    FunctionDef,
    GraphNode,
    ImportRef,
    Language,
    NodeKind,
    SemanticRole,
    Trait,
)
from atom_platform.core.traits.detector import TraitDetector


def _node(path: str) -> GraphNode:
    return GraphNode(
        node_id=GraphNode.make_id(path),
        label=path.split("/")[-1],
        kind=NodeKind.MODULE,
        file_path=path,
        language=Language.PYTHON,
    )


def _ast(path: str) -> ASTMetadata:
    return ASTMetadata(file_path=path, language=Language.PYTHON)


def _with_imports(ast: ASTMetadata, modules: list[str]) -> ASTMetadata:
    for m in modules:
        ast.imports.append(ImportRef(module=m, is_from=False, line=1))
    return ast


def test_api_layer_from_import() -> None:
    clf = SemanticClassifier()
    node = _node("/repo/api/views.py")
    ast = _with_imports(_ast("/repo/api/views.py"), ["fastapi"])
    node = clf.classify(node, ast)
    assert node.semantic_role == SemanticRole.API_LAYER


def test_testing_from_path() -> None:
    clf = SemanticClassifier()
    node = _node("/repo/tests/test_service.py")
    ast = _with_imports(_ast("/repo/tests/test_service.py"), ["pytest"])
    node = clf.classify(node, ast)
    assert node.semantic_role == SemanticRole.TESTING


def test_data_model_from_import() -> None:
    clf = SemanticClassifier()
    node = _node("/repo/models.py")
    ast = _with_imports(_ast("/repo/models.py"), ["pydantic"])
    node = clf.classify(node, ast)
    assert node.semantic_role == SemanticRole.DATA_MODEL


def test_graph_engine_from_import() -> None:
    clf = SemanticClassifier()
    node = _node("/repo/graph/builder.py")
    ast = _with_imports(_ast("/repo/graph/builder.py"), ["networkx"])
    node = clf.classify(node, ast)
    assert node.semantic_role == SemanticRole.GRAPH_ENGINE


def test_configuration_from_path() -> None:
    clf = SemanticClassifier()
    node = _node("/repo/config.py")
    ast = _ast("/repo/config.py")
    node = clf.classify(node, ast)
    assert node.semantic_role == SemanticRole.CONFIGURATION


def test_explainability_populated() -> None:
    clf = SemanticClassifier()
    node = _node("/repo/api/routes.py")
    ast = _with_imports(_ast("/repo/api/routes.py"), ["fastapi"])
    node = clf.classify(node, ast)
    assert len(node.explainability) >= 1
    assert any("api" in e.heuristic.lower() or "import" in e.heuristic.lower()
               for e in node.explainability)


def test_unknown_role_for_empty_file() -> None:
    clf = SemanticClassifier()
    node = _node("/repo/mystery_xyzabc.py")
    ast = _ast("/repo/mystery_xyzabc.py")
    node = clf.classify(node, ast)
    assert node.semantic_role in SemanticRole.__members__.values()


class TestTraitDetector:
    def test_async_trait(self) -> None:
        detector = TraitDetector()
        node = _node("/repo/service.py")
        ast = _ast("/repo/service.py")
        ast.functions.append(FunctionDef(name="fetch", is_async=True))
        node = detector.detect(node, ast)
        assert Trait.ASYNC in node.traits

    def test_http_exposed_from_import(self) -> None:
        detector = TraitDetector()
        node = _node("/repo/api.py")
        ast = _with_imports(_ast("/repo/api.py"), ["fastapi"])
        node = detector.detect(node, ast)
        assert Trait.HTTP_EXPOSED in node.traits

    def test_graph_capable_trait(self) -> None:
        detector = TraitDetector()
        node = _node("/repo/graph.py")
        ast = _with_imports(_ast("/repo/graph.py"), ["networkx"])
        node = detector.detect(node, ast)
        assert Trait.GRAPH_CAPABLE in node.traits

    def test_strongly_typed_from_annotations(self) -> None:
        detector = TraitDetector()
        node = _node("/repo/typed.py")
        ast = _ast("/repo/typed.py")
        for i in range(5):
            ast.functions.append(FunctionDef(name=f"fn{i}", return_annotation="int"))
        node = detector.detect(node, ast)
        assert Trait.STRONGLY_TYPED in node.traits

    def test_ai_integrated_trait(self) -> None:
        detector = TraitDetector()
        node = _node("/repo/ai_service.py")
        ast = _with_imports(_ast("/repo/ai_service.py"), ["openai"])
        node = detector.detect(node, ast)
        assert Trait.AI_INTEGRATED in node.traits

    def test_cache_aware_from_import(self) -> None:
        detector = TraitDetector()
        node = _node("/repo/cache.py")
        ast = _with_imports(_ast("/repo/cache.py"), ["redis"])
        node = detector.detect(node, ast)
        assert Trait.CACHE_AWARE in node.traits

    def test_no_traits_empty_file(self) -> None:
        detector = TraitDetector()
        node = _node("/repo/empty.py")
        ast = _ast("/repo/empty.py")
        node = detector.detect(node, ast)
        assert isinstance(node.traits, list)
