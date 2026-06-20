"""
Core shared data models for ATOM_PLATFORM.
All subsystems share these typed structures as the canonical data layer.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any, Optional


class SemanticRole(str, Enum):
    API_LAYER = "API_LAYER"
    SERVICE_LAYER = "SERVICE_LAYER"
    CORE_LOGIC = "CORE_LOGIC"
    INFRASTRUCTURE = "INFRASTRUCTURE"
    CONFIGURATION = "CONFIGURATION"
    TESTING = "TESTING"
    DATA_MODEL = "DATA_MODEL"
    UTILITY = "UTILITY"
    GRAPH_ENGINE = "GRAPH_ENGINE"
    EVENT_PROCESSOR = "EVENT_PROCESSOR"
    PLUGIN_SYSTEM = "PLUGIN_SYSTEM"
    UNKNOWN = "UNKNOWN"


class Trait(str, Enum):
    HTTP_EXPOSED = "HTTP_EXPOSED"
    ASYNC = "ASYNC"
    STATEFUL = "STATEFUL"
    IO_HEAVY = "IO_HEAVY"
    GRAPH_CAPABLE = "GRAPH_CAPABLE"
    STRONGLY_TYPED = "STRONGLY_TYPED"
    EVENT_DRIVEN = "EVENT_DRIVEN"
    PLUGIN_COMPATIBLE = "PLUGIN_COMPATIBLE"
    AI_INTEGRATED = "AI_INTEGRATED"
    CACHE_AWARE = "CACHE_AWARE"
    PARALLELIZED = "PARALLELIZED"


class Language(str, Enum):
    PYTHON = "python"
    JAVASCRIPT = "javascript"
    TYPESCRIPT = "typescript"
    JAVA = "java"
    GO = "go"
    RUST = "rust"
    UNKNOWN = "unknown"


class NodeKind(str, Enum):
    MODULE = "module"
    CLASS = "class"
    FUNCTION = "function"
    METHOD = "method"
    IMPORT = "import"
    VARIABLE = "variable"


@dataclass
class ImportRef:
    """Represents a single import statement in source code."""

    module: str
    names: list[str] = field(default_factory=list)
    alias: Optional[str] = None
    is_from: bool = False
    line: int = 0


@dataclass
class ClassDef:
    """AST-extracted class definition."""

    name: str
    bases: list[str] = field(default_factory=list)
    decorators: list[str] = field(default_factory=list)
    methods: list[str] = field(default_factory=list)
    attributes: list[str] = field(default_factory=list)
    is_dataclass: bool = False
    is_abstract: bool = False
    line: int = 0
    docstring: Optional[str] = None


@dataclass
class FunctionDef:
    """AST-extracted function or method definition."""

    name: str
    is_async: bool = False
    is_method: bool = False
    decorators: list[str] = field(default_factory=list)
    args: list[str] = field(default_factory=list)
    return_annotation: Optional[str] = None
    calls: list[str] = field(default_factory=list)
    line: int = 0
    docstring: Optional[str] = None
    complexity: int = 1


@dataclass
class ASTMetadata:
    """Full AST extraction result for a single source file."""

    file_path: str
    language: Language
    imports: list[ImportRef] = field(default_factory=list)
    classes: list[ClassDef] = field(default_factory=list)
    functions: list[FunctionDef] = field(default_factory=list)
    assignments: list[str] = field(default_factory=list)
    decorators: list[str] = field(default_factory=list)
    line_count: int = 0
    parse_errors: list[str] = field(default_factory=list)
    raw_source_hash: str = ""

    @classmethod
    def empty(cls, file_path: str, language: Language) -> "ASTMetadata":
        return cls(file_path=file_path, language=language)


@dataclass
class ExplainabilityEntry:
    """A single reasoning step in an explainability trace."""

    rule_id: str
    description: str
    evidence: list[str] = field(default_factory=list)
    heuristic: str = ""
    confidence: float = 1.0


@dataclass
class GraphNode:
    """A node in the architecture graph — represents a module, class, or function."""

    node_id: str
    label: str
    kind: NodeKind
    file_path: str
    language: Language
    semantic_role: SemanticRole = SemanticRole.UNKNOWN
    traits: list[Trait] = field(default_factory=list)
    imports: list[str] = field(default_factory=list)
    classes: list[str] = field(default_factory=list)
    functions: list[str] = field(default_factory=list)
    line_count: int = 0
    importance_score: float = 0.0
    risk_score: float = 0.0
    centrality: float = 0.0
    instability: float = 0.0
    coupling: float = 0.0
    explainability: list[ExplainabilityEntry] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def make_id(file_path: str) -> str:
        return hashlib.md5(file_path.encode()).hexdigest()[:12]


@dataclass
class GraphEdge:
    """A directed edge between two graph nodes."""

    source_id: str
    target_id: str
    relation: str
    weight: float = 1.0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphState:
    """Complete in-memory graph state shared across the pipeline."""

    nodes: dict[str, GraphNode] = field(default_factory=dict)
    edges: list[GraphEdge] = field(default_factory=dict)
    metrics: dict[str, Any] = field(default_factory=dict)
    scan_root: str = ""
    scan_id: str = ""
    file_count: int = 0
    error_count: int = 0

    def __post_init__(self) -> None:
        if isinstance(self.edges, dict):
            self.edges = []

    def add_node(self, node: GraphNode) -> None:
        self.nodes[node.node_id] = node

    def add_edge(self, edge: GraphEdge) -> None:
        self.edges.append(edge)

    def node_count(self) -> int:
        return len(self.nodes)

    def edge_count(self) -> int:
        return len(self.edges)


@dataclass
class ScanConfig:
    """Configuration for a repository scan run."""

    root_path: str
    include_extensions: list[str] = field(default_factory=lambda: [".py"])
    exclude_dirs: list[str] = field(
        default_factory=lambda: [
            ".git", ".venv", "venv", "node_modules", "__pycache__",
            ".pytest_cache", "dist", "build", ".mypy_cache", ".tox",
            "site-packages", ".eggs", "*.egg-info",
        ]
    )
    max_file_size_kb: int = 512
    follow_symlinks: bool = False
    incremental: bool = False
    cache_dir: Optional[str] = None
    plugin_dirs: list[str] = field(default_factory=list)
    enable_watch: bool = False
    watch_debounce_seconds: float = 1.5
    export_formats: list[str] = field(
        default_factory=lambda: ["json", "html", "dot", "graphml", "markdown"]
    )
    output_dir: str = "./atom_output"


@dataclass
class ScanResult:
    """Final result returned after a complete scan."""

    graph: GraphState
    config: ScanConfig
    duration_seconds: float = 0.0
    files_scanned: int = 0
    files_skipped: int = 0
    parse_errors: int = 0
    exports: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
