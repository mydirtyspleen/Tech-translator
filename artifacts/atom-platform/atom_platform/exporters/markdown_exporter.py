"""Markdown report exporter — human-readable architecture summary."""

from __future__ import annotations

from pathlib import Path

from atom_platform.core.contracts.interfaces import IExporter
from atom_platform.core.explainability.engine import ExplainabilityEngine
from atom_platform.core.shared.models import GraphState, SemanticRole


class MarkdownExporter(IExporter):
    @property
    def format_name(self) -> str:
        return "markdown"

    def export(self, state: GraphState, output_path: str) -> str:
        exp = ExplainabilityEngine()
        reports = exp.explain_all(state.nodes)

        lines: list[str] = [
            "# ATOM_PLATFORM Architecture Report",
            "",
            f"**Scan ID:** `{state.scan_id}`  ",
            f"**Repository:** `{state.scan_root}`  ",
            f"**Nodes:** {state.node_count()} | **Edges:** {state.edge_count()}",
            "",
            "---",
            "",
            "## Graph Metrics",
            "",
            "| Metric | Value |",
            "|--------|-------|",
        ]
        for k, v in state.metrics.items():
            if isinstance(v, (str, int, float)):
                lines.append(f"| `{k}` | {v} |")

        lines += ["", "---", "", "## Role Distribution", ""]
        role_dist: dict[str, int] = state.metrics.get("role_distribution", {})
        if role_dist:
            lines += ["| Role | Count |", "|------|-------|"]
            for role, count in sorted(role_dist.items(), key=lambda x: -x[1]):
                lines.append(f"| `{role}` | {count} |")

        lines += ["", "---", "", "## Trait Distribution", ""]
        trait_dist: dict[str, int] = state.metrics.get("trait_distribution", {})
        if trait_dist:
            lines += ["| Trait | Count |", "|-------|-------|"]
            for trait, count in sorted(trait_dist.items(), key=lambda x: -x[1]):
                lines.append(f"| `{trait}` | {count} |")

        lines += ["", "---", "", "## Top Nodes by Importance", ""]
        sorted_nodes = sorted(state.nodes.values(), key=lambda n: n.importance_score, reverse=True)
        lines += [
            "| # | File | Role | Importance | Risk | Traits |",
            "|---|------|------|-----------|------|--------|",
        ]
        for i, node in enumerate(sorted_nodes[:20], 1):
            traits = ", ".join(f"`{t.value}`" for t in node.traits) or "—"
            lines.append(
                f"| {i} | `{node.label}` | `{node.semantic_role.value}` "
                f"| {node.importance_score:.4f} | {node.risk_score:.4f} | {traits} |"
            )

        lines += ["", "---", "", "## Top Risk Nodes", ""]
        risk_nodes = sorted(state.nodes.values(), key=lambda n: n.risk_score, reverse=True)
        lines += [
            "| # | File | Risk Score | Instability | Coupling |",
            "|---|------|-----------|------------|---------|",
        ]
        for i, node in enumerate(risk_nodes[:10], 1):
            lines.append(
                f"| {i} | `{node.label}` | {node.risk_score:.4f} "
                f"| {node.instability:.4f} | {node.coupling:.4f} |"
            )

        lines += ["", "---", "", "## Node Explainability Traces", ""]
        for node in sorted_nodes[:10]:
            report = reports.get(node.node_id)
            if report:
                lines.append(report.summary_markdown)
                lines.append("")
                lines.append("---")
                lines.append("")

        out_file = Path(output_path) / "report.md"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return str(out_file)
