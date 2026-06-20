"""
Contracts and abstract interfaces for ATOM_PLATFORM subsystems.
Every pluggable component must satisfy these contracts.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Iterator

from atom_platform.core.shared.models import (
    ASTMetadata,
    GraphNode,
    GraphState,
    Language,
    ScanConfig,
    ScanResult,
)


class IScanner(ABC):
    """Contract for filesystem scanners."""

    @abstractmethod
    def discover_files(self, config: ScanConfig) -> Iterator[str]:
        """Yield absolute file paths eligible for parsing."""
        ...

    @abstractmethod
    def detect_language(self, file_path: str) -> Language:
        """Return the programming language for a file."""
        ...


class IParser(ABC):
    """Contract for AST parsers."""

    @property
    @abstractmethod
    def supported_language(self) -> Language:
        ...

    @abstractmethod
    def parse(self, file_path: str, source: str) -> ASTMetadata:
        """Parse source into structured AST metadata."""
        ...


class ISemanticClassifier(ABC):
    """Contract for semantic role classifiers."""

    @abstractmethod
    def classify(self, node: GraphNode, ast: ASTMetadata) -> GraphNode:
        """Assign semantic role to a node, mutating it in-place."""
        ...


class ITraitDetector(ABC):
    """Contract for trait detectors."""

    @abstractmethod
    def detect(self, node: GraphNode, ast: ASTMetadata) -> GraphNode:
        """Detect and assign traits to a node."""
        ...


class IGraphBuilder(ABC):
    """Contract for graph construction strategies."""

    @abstractmethod
    def build(self, nodes: dict[str, GraphNode], asts: dict[str, ASTMetadata]) -> GraphState:
        """Build the full graph state from parsed nodes."""
        ...


class IExporter(ABC):
    """Contract for graph exporters."""

    @property
    @abstractmethod
    def format_name(self) -> str:
        ...

    @abstractmethod
    def export(self, state: GraphState, output_path: str) -> str:
        """Write graph to disk, return the output file path."""
        ...


class IPlugin(ABC):
    """
    Contract for ATOM_PLATFORM plugins.
    Plugins are loaded dynamically and hooked into the pipeline lifecycle.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @property
    @abstractmethod
    def version(self) -> str:
        ...

    def on_load(self) -> None:
        """Called when plugin is registered."""

    def on_unload(self) -> None:
        """Called when plugin is unregistered."""

    def on_file_discovered(self, file_path: str) -> None:
        """Called for each discovered file."""

    def on_file_parsed(self, file_path: str, ast: ASTMetadata) -> None:
        """Called after a file is parsed."""

    def on_node_created(self, node: GraphNode) -> None:
        """Called after a graph node is built."""

    def on_graph_built(self, state: GraphState) -> None:
        """Called after the graph is fully assembled."""

    def on_scan_complete(self, result: ScanResult) -> None:
        """Called when the full scan finishes."""

    def augment_node(self, node: GraphNode, ast: ASTMetadata) -> GraphNode:
        """
        Optional augmentation hook — plugins may add traits, metadata,
        or modify scores. Return the (possibly mutated) node.
        """
        return node


class IEmbeddingBackend(ABC):
    """
    AI embedding backend contract.
    Implementations may use OpenAI, Sentence-Transformers, Cohere, etc.
    The architecture supports future insertion without structural changes.
    """

    @abstractmethod
    def embed_text(self, text: str) -> list[float]:
        """Return a dense vector embedding for the given text."""
        ...

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Return embeddings for a batch of texts."""
        ...

    @abstractmethod
    def similarity(self, vec_a: list[float], vec_b: list[float]) -> float:
        """Cosine similarity between two vectors."""
        ...
