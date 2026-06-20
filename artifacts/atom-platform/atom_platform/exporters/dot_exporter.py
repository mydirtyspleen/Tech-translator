"""DOT (Graphviz) graph exporter."""

from __future__ import annotations

from pathlib import Path

from atom_platform.core.contracts.interfaces import IExporter
from atom_platform.core.shared.models import GraphState, SemanticRole

_ROLE_COLORS: dict[str, str] = {
    SemanticRole.API_LAYER.value: "#4FC3F7",
    SemanticRole.SERVICE_LAYER.value: "#81C784",
    SemanticRole.CORE_LOGIC.value: "#FFB74D",
    SemanticRole.DATA_MODEL.value: "#CE93D8",
    SemanticRole.INFRASTRUCTURE.value: "#90A4AE",
    SemanticRole.TESTING.value: "#A5D6A7",
    SemanticRole.CONFIGURATION.value: "#FFCC02",
    SemanticRole.UTILITY.value: "#B0BEC5",
    SemanticRole.GRAPH_ENGINE.value: "#FF8A65",
    SemanticRole.EVENT_PROCESSOR.value: "#F48FB1",
    SemanticRole.PLUGIN_SYSTEM.value: "#80DEEA",
    SemanticRole.UNKNOWN.value: "#EEEEEE",
}

_RELATION_STYLES: dict[str, str] = {
    "IMPORTS": 'style="solid" color="#64B5F6"',
    "INHERITS": 'style="dashed" color="#FFB74D"',
    "CALLS": 'style="dotted" color="#A5D6A7"',
}


class DotExporter(IExporter):
    @property
    def format_name(self) -> str:
        return "dot"

    def export(self, state: GraphState, output_path: str) -> str:
        lines: list[str] = [
            'digraph ATOM_PLATFORM {',
            '  graph [bgcolor="#1A1A2E" fontcolor="white" rankdir="LR"];',
            '  node [fontname="Helvetica" fontsize="10" style="filled" fontcolor="white"];',
            '  edge [fontname="Helvetica" fontsize="8"];',
            '',
        ]
        for node in state.nodes.values():
            color = _ROLE_COLORS.get(node.semantic_role.value, "#EEEEEE")
            traits_str = ", ".join(t.value for t in node.traits) or "none"
            tooltip = (
                f"Role: {node.semantic_role.value} | "
                f"Importance: {node.importance_score:.2f} | "
                f"Risk: {node.risk_score:.2f} | "
                f"Traits: {traits_str}"
            )
            lines.append(
                f'  "{node.node_id}" ['
                f'label="{node.label}" '
                f'fillcolor="{color}" '
                f'tooltip="{tooltip}" '
                f'shape="box" '
                f'width="{max(1.0, node.importance_score * 3):.1f}"];'
            )

        lines.append("")
        edge_seen: set[tuple[str, str, str]] = set()
        for edge in state.edges:
            key = (edge.source_id, edge.target_id, edge.relation)
            if key in edge_seen:
                continue
            edge_seen.add(key)
            style = _RELATION_STYLES.get(edge.relation, 'style="solid"')
            lines.append(
                f'  "{edge.source_id}" -> "{edge.target_id}" '
                f'[label="{edge.relation}" {style} weight="{edge.weight:.1f}"];'
            )

        lines.append("}")

        out_file = Path(output_path) / "graph.dot"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return str(out_file)
