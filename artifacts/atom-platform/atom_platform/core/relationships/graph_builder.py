"""
ATOM_PLATFORM symbol and dependency graph builder.

Constructs:
- Module dependency graph (import edges)
- Symbol graph (class inheritance edges)
- Call graph (function call edges)
- Computes graph metrics using NetworkX:
  - PageRank (importance)
  - In/out degree centrality
  - Betweenness centrality
  - Coupling / instability (Robert C. Martin's metrics)
  - Density
"""

from __future__ import annotations

import logging
import math
from pathlib import Path
from typing import Any, Optional

import networkx as nx

from atom_platform.core.contracts.interfaces import IGraphBuilder
from atom_platform.core.events.bus import EventType, get_event_bus
from atom_platform.core.shared.models import (
    ASTMetadata,
    GraphEdge,
    GraphNode,
    GraphState,
    Language,
    NodeKind,
)

logger = logging.getLogger("atom.relationships.graph")


class GraphBuilder(IGraphBuilder):
    """
    Builds the complete architecture graph from parsed AST metadata.

    Algorithm:
    1. Create one GraphNode per source file (module-level node)
    2. Resolve import edges to build the dependency graph
    3. Build inheritance edges from ClassDef bases
    4. Build call edges from FunctionDef.calls
    5. Compute all metrics via NetworkX
    6. Attach metrics back to nodes
    """

    def __init__(self) -> None:
        self._bus = get_event_bus()

    def build(
        self,
        nodes: dict[str, GraphNode],
        asts: dict[str, ASTMetadata],
    ) -> GraphState:
        state = GraphState()

        for node in nodes.values():
            state.add_node(node)

        path_to_id = {node.file_path: nid for nid, node in nodes.items()}

        self._add_import_edges(state, asts, path_to_id)
        self._add_inheritance_edges(state, asts, nodes)
        self._add_call_edges(state, asts, nodes)

        nx_graph = self._build_nx_graph(state)
        self._compute_metrics(state, nx_graph)

        self._bus.emit_simple(
            EventType.GRAPH_BUILT,
            "graph_builder",
            node_count=state.node_count(),
            edge_count=state.edge_count(),
        )
        return state

    def _add_import_edges(
        self,
        state: GraphState,
        asts: dict[str, ASTMetadata],
        path_to_id: dict[str, str],
    ) -> None:
        """Create IMPORTS edges by resolving import statements to file paths."""
        file_index = self._build_file_index(list(asts.keys()))

        for file_path, ast_meta in asts.items():
            source_id = GraphNode.make_id(file_path)
            if source_id not in state.nodes:
                continue

            for imp in ast_meta.imports:
                resolved = self._resolve_import(imp.module, file_path, file_index)
                if resolved and resolved in path_to_id:
                    target_id = path_to_id[resolved]
                    if target_id != source_id:
                        state.add_edge(
                            GraphEdge(
                                source_id=source_id,
                                target_id=target_id,
                                relation="IMPORTS",
                                weight=1.0,
                                metadata={"import_module": imp.module},
                            )
                        )
                        self._bus.emit_simple(
                            EventType.IMPORT_DETECTED,
                            "graph_builder",
                            from_file=file_path,
                            to_module=imp.module,
                        )

    def _add_inheritance_edges(
        self,
        state: GraphState,
        asts: dict[str, ASTMetadata],
        nodes: dict[str, GraphNode],
    ) -> None:
        """Create INHERITS edges between class base symbols."""
        all_class_names: dict[str, str] = {}
        for file_path, ast_meta in asts.items():
            for cls in ast_meta.classes:
                all_class_names[cls.name] = file_path

        for file_path, ast_meta in asts.items():
            source_id = GraphNode.make_id(file_path)
            for cls in ast_meta.classes:
                for base in cls.bases:
                    base_name = base.split(".")[-1]
                    if base_name in all_class_names and base_name != cls.name:
                        target_path = all_class_names[base_name]
                        target_id = GraphNode.make_id(target_path)
                        if target_id != source_id and target_id in state.nodes:
                            state.add_edge(
                                GraphEdge(
                                    source_id=source_id,
                                    target_id=target_id,
                                    relation="INHERITS",
                                    weight=1.5,
                                    metadata={"class": cls.name, "base": base},
                                )
                            )

    def _add_call_edges(
        self,
        state: GraphState,
        asts: dict[str, ASTMetadata],
        nodes: dict[str, GraphNode],
    ) -> None:
        """Create CALLS edges between modules based on cross-module function calls."""
        func_to_file: dict[str, str] = {}
        for file_path, ast_meta in asts.items():
            for func in ast_meta.functions:
                func_to_file[func.name] = file_path

        for file_path, ast_meta in asts.items():
            source_id = GraphNode.make_id(file_path)
            for func in ast_meta.functions:
                for call in func.calls:
                    callee = call.split("(")[0].split(".")[-1]
                    if callee in func_to_file:
                        target_path = func_to_file[callee]
                        if target_path != file_path:
                            target_id = GraphNode.make_id(target_path)
                            if target_id in state.nodes:
                                state.add_edge(
                                    GraphEdge(
                                        source_id=source_id,
                                        target_id=target_id,
                                        relation="CALLS",
                                        weight=0.8,
                                        metadata={"function": func.name, "callee": callee},
                                    )
                                )

    def _build_nx_graph(self, state: GraphState) -> nx.DiGraph:
        G = nx.DiGraph()
        for nid in state.nodes:
            G.add_node(nid)
        for edge in state.edges:
            G.add_edge(edge.source_id, edge.target_id, weight=edge.weight, relation=edge.relation)
        return G

    def _compute_metrics(self, state: GraphState, G: nx.DiGraph) -> None:
        """Compute graph metrics and attach them to GraphNode instances."""
        node_count = G.number_of_nodes()
        edge_count = G.number_of_edges()

        if node_count == 0:
            return

        pagerank: dict[str, float] = {}
        betweenness: dict[str, float] = {}
        in_degree: dict[str, float] = {}
        out_degree: dict[str, float] = {}

        if node_count > 1:
            try:
                pagerank = nx.pagerank(G, alpha=0.85, max_iter=200)
            except Exception as exc:
                logger.warning("PageRank computation failed: %s", exc)
                pagerank = {n: 1.0 / node_count for n in G.nodes()}

            try:
                betweenness = nx.betweenness_centrality(G, normalized=True)
            except Exception:
                betweenness = {n: 0.0 for n in G.nodes()}

            max_deg = node_count - 1 or 1
            in_degree = {n: G.in_degree(n) / max_deg for n in G.nodes()}
            out_degree = {n: G.out_degree(n) / max_deg for n in G.nodes()}

        density = nx.density(G)
        state.metrics["density"] = round(density, 4)
        state.metrics["node_count"] = node_count
        state.metrics["edge_count"] = edge_count
        state.metrics["avg_pagerank"] = (
            round(sum(pagerank.values()) / len(pagerank), 6) if pagerank else 0.0
        )

        components = nx.weakly_connected_components(G)
        state.metrics["connected_components"] = sum(1 for _ in components)

        for nid, node in state.nodes.items():
            pr = pagerank.get(nid, 0.0)
            bt = betweenness.get(nid, 0.0)
            ind = in_degree.get(nid, 0.0)
            outd = out_degree.get(nid, 0.0)

            afferent = G.in_degree(nid)
            efferent = G.out_degree(nid)
            total_coupling = afferent + efferent
            instability = efferent / total_coupling if total_coupling > 0 else 0.0

            node.centrality = round((pr * 0.5 + bt * 0.3 + ind * 0.2), 4)
            node.instability = round(instability, 4)
            node.coupling = round(total_coupling / max(node_count - 1, 1), 4)
            node.importance_score = round(
                pr * 0.4 + bt * 0.3 + ind * 0.2 + (node.line_count / 500.0) * 0.1,
                4,
            )
            node.risk_score = round(
                instability * 0.4
                + node.coupling * 0.3
                + min(node.line_count / 1000.0, 1.0) * 0.3,
                4,
            )

        self._bus.emit_simple(
            EventType.METRIC_COMPUTED,
            "graph_builder",
            density=density,
            node_count=node_count,
            edge_count=edge_count,
        )

    @staticmethod
    def _build_file_index(file_paths: list[str]) -> dict[str, str]:
        """Build a lookup from module-like paths to absolute file paths."""
        index: dict[str, str] = {}
        for fp in file_paths:
            path = Path(fp)
            stem = path.stem
            index[stem] = fp
            index[path.name] = fp
            parts = path.parts
            for i in range(len(parts)):
                segment = ".".join(p.replace(".py", "").replace(".pyw", "") for p in parts[i:])
                if segment:
                    index[segment] = fp
        return index

    @staticmethod
    def _resolve_import(module: str, source_file: str, file_index: dict[str, str]) -> Optional[str]:
        """Attempt to resolve an import module string to an absolute file path."""
        if module in file_index:
            return file_index[module]
        parts = module.split(".")
        for length in range(len(parts), 0, -1):
            candidate = ".".join(parts[:length])
            if candidate in file_index:
                return file_index[candidate]
        return None
