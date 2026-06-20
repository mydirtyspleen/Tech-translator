"""JSON graph exporter."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from atom_platform.core.contracts.interfaces import IExporter
from atom_platform.core.shared.models import GraphState


class JsonExporter(IExporter):
    @property
    def format_name(self) -> str:
        return "json"

    def export(self, state: GraphState, output_path: str) -> str:
        data: dict[str, Any] = {
            "meta": {
                "scan_id": state.scan_id,
                "scan_root": state.scan_root,
                "node_count": state.node_count(),
                "edge_count": state.edge_count(),
                "file_count": state.file_count,
            },
            "metrics": state.metrics,
            "nodes": [
                {
                    "node_id": n.node_id,
                    "label": n.label,
                    "kind": n.kind.value,
                    "file_path": n.file_path,
                    "language": n.language.value,
                    "semantic_role": n.semantic_role.value,
                    "traits": [t.value for t in n.traits],
                    "imports": n.imports,
                    "classes": n.classes,
                    "functions": n.functions,
                    "line_count": n.line_count,
                    "importance_score": n.importance_score,
                    "risk_score": n.risk_score,
                    "centrality": n.centrality,
                    "instability": n.instability,
                    "coupling": n.coupling,
                    "explainability": [
                        {
                            "rule_id": e.rule_id,
                            "description": e.description,
                            "evidence": e.evidence,
                            "heuristic": e.heuristic,
                            "confidence": e.confidence,
                        }
                        for e in n.explainability
                    ],
                    "metadata": n.metadata,
                }
                for n in state.nodes.values()
            ],
            "edges": [
                {
                    "source_id": e.source_id,
                    "target_id": e.target_id,
                    "relation": e.relation,
                    "weight": e.weight,
                    "metadata": e.metadata,
                }
                for e in state.edges
            ],
        }
        out_file = Path(output_path) / "graph.json"
        with open(out_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return str(out_file)
