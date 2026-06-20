"""
ATOM_PLATFORM explainability engine.

Every classification and scoring decision is made transparent through a
structured reasoning trace attached to each GraphNode.

This module provides:
- ExplainabilityReport: Full human-readable report for a node
- ExplainabilityEngine: Builds reports from node data
- Markdown/text rendering of traces
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from atom_platform.core.shared.models import (
    ExplainabilityEntry,
    GraphNode,
    SemanticRole,
    Trait,
)

logger = logging.getLogger("atom.explainability")


@dataclass
class ImportanceExplanation:
    """Explains why a node received its importance score."""

    score: float
    centrality_contribution: float
    betweenness_contribution: float
    line_count_contribution: float
    summary: str


@dataclass
class RiskExplanation:
    """Explains why a node received its risk score."""

    score: float
    instability_contribution: float
    coupling_contribution: float
    size_contribution: float
    summary: str


@dataclass
class ExplainabilityReport:
    """
    Complete explainability report for a single graph node.
    Captures why every decision was made.
    """

    node_id: str
    file_path: str
    label: str
    semantic_role: SemanticRole
    traits: list[Trait]
    importance: ImportanceExplanation
    risk: RiskExplanation
    classification_trace: list[ExplainabilityEntry]
    trait_trace: list[ExplainabilityEntry]
    graph_position: dict[str, Any]
    summary_markdown: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "file_path": self.file_path,
            "label": self.label,
            "semantic_role": self.semantic_role.value,
            "traits": [t.value for t in self.traits],
            "importance": {
                "score": self.importance.score,
                "centrality_contribution": self.importance.centrality_contribution,
                "betweenness_contribution": self.importance.betweenness_contribution,
                "line_count_contribution": self.importance.line_count_contribution,
                "summary": self.importance.summary,
            },
            "risk": {
                "score": self.risk.score,
                "instability_contribution": self.risk.instability_contribution,
                "coupling_contribution": self.risk.coupling_contribution,
                "size_contribution": self.risk.size_contribution,
                "summary": self.risk.summary,
            },
            "classification_trace": [
                {
                    "rule_id": e.rule_id,
                    "description": e.description,
                    "evidence": e.evidence,
                    "heuristic": e.heuristic,
                    "confidence": e.confidence,
                }
                for e in self.classification_trace
            ],
            "trait_trace": [
                {
                    "rule_id": e.rule_id,
                    "description": e.description,
                    "evidence": e.evidence,
                    "heuristic": e.heuristic,
                }
                for e in self.trait_trace
            ],
            "graph_position": self.graph_position,
            "summary_markdown": self.summary_markdown,
        }


class ExplainabilityEngine:
    """
    Builds complete ExplainabilityReports from GraphNode data.

    Every score and classification is decomposed into contributing factors,
    each factor is tied to the rules and evidence that triggered it.
    """

    def explain(self, node: GraphNode) -> ExplainabilityReport:
        importance = self._explain_importance(node)
        risk = self._explain_risk(node)
        classification_trace = [
            e for e in node.explainability if not e.rule_id.startswith("trait::")
        ]
        trait_trace = [
            e for e in node.explainability if e.rule_id.startswith("trait::")
        ]
        graph_pos = {
            "centrality": node.centrality,
            "instability": node.instability,
            "coupling": node.coupling,
            "importance_score": node.importance_score,
            "risk_score": node.risk_score,
        }
        report = ExplainabilityReport(
            node_id=node.node_id,
            file_path=node.file_path,
            label=node.label,
            semantic_role=node.semantic_role,
            traits=list(node.traits),
            importance=importance,
            risk=risk,
            classification_trace=classification_trace,
            trait_trace=trait_trace,
            graph_position=graph_pos,
        )
        report.summary_markdown = self._render_markdown(report, node)
        return report

    def _explain_importance(self, node: GraphNode) -> ImportanceExplanation:
        centrality_c = round(node.centrality * 0.5, 4)
        betweenness_c = round(node.centrality * 0.3, 4)
        size_c = round(min(node.line_count / 500.0, 1.0) * 0.1, 4)

        lines: list[str] = []
        if node.centrality > 0.1:
            lines.append(f"High graph centrality ({node.centrality:.3f}) indicates many modules depend on this.")
        if node.line_count > 200:
            lines.append(f"Large file size ({node.line_count} lines) contributes to importance.")
        if node.importance_score < 0.05:
            lines.append("Low importance score — this module has few dependants and limited reach.")
        if not lines:
            lines.append(f"Moderate importance from structural position (centrality={node.centrality:.3f}).")

        return ImportanceExplanation(
            score=node.importance_score,
            centrality_contribution=centrality_c,
            betweenness_contribution=betweenness_c,
            line_count_contribution=size_c,
            summary=" ".join(lines),
        )

    def _explain_risk(self, node: GraphNode) -> RiskExplanation:
        instability_c = round(node.instability * 0.4, 4)
        coupling_c = round(node.coupling * 0.3, 4)
        size_c = round(min(node.line_count / 1000.0, 1.0) * 0.3, 4)

        lines: list[str] = []
        if node.instability > 0.7:
            lines.append(
                f"High instability ({node.instability:.2f}): more outgoing than incoming dependencies — "
                "vulnerable to changes in its dependencies."
            )
        if node.coupling > 0.3:
            lines.append(
                f"High coupling ({node.coupling:.2f}): connected to many other modules — "
                "changes here propagate broadly."
            )
        if node.line_count > 500:
            lines.append(
                f"Large file ({node.line_count} lines) increases cognitive load and change risk."
            )
        if node.risk_score < 0.1:
            lines.append("Low risk: stable, loosely coupled, appropriately sized module.")
        if not lines:
            lines.append(f"Moderate risk from coupling ({node.coupling:.2f}) and instability ({node.instability:.2f}).")

        return RiskExplanation(
            score=node.risk_score,
            instability_contribution=instability_c,
            coupling_contribution=coupling_c,
            size_contribution=size_c,
            summary=" ".join(lines),
        )

    def _render_markdown(self, report: ExplainabilityReport, node: GraphNode) -> str:
        lines: list[str] = [
            f"## {report.label}",
            f"**File:** `{report.file_path}`  ",
            f"**Semantic Role:** `{report.semantic_role.value}`  ",
            f"**Traits:** {', '.join(f'`{t.value}`' for t in report.traits) or '_none_'}",
            "",
            "### Importance",
            f"**Score:** {report.importance.score:.4f}",
            f"> {report.importance.summary}",
            "",
            "### Risk",
            f"**Score:** {report.risk.score:.4f}",
            f"> {report.risk.summary}",
            "",
            "### Classification Reasoning",
        ]
        if report.classification_trace:
            for e in report.classification_trace:
                ev = ", ".join(f"`{x}`" for x in e.evidence[:3]) or "_none_"
                lines.append(
                    f"- **[{e.rule_id}]** {e.description} — Evidence: {ev} "
                    f"(confidence: {e.confidence:.1f}, heuristic: `{e.heuristic}`)"
                )
        else:
            lines.append("_No classification rules triggered._")

        lines += ["", "### Detected Traits"]
        if report.trait_trace:
            for e in report.trait_trace:
                ev = ", ".join(f"`{x}`" for x in e.evidence[:3]) or "_none_"
                lines.append(f"- **[{e.rule_id}]** {e.description} — Evidence: {ev}")
        else:
            lines.append("_No trait rules triggered._")

        lines += [
            "",
            "### Graph Position",
            f"| Metric | Value |",
            f"|--------|-------|",
        ]
        for k, v in report.graph_position.items():
            lines.append(f"| {k} | {v} |")

        return "\n".join(lines)

    def explain_all(self, nodes: dict[str, GraphNode]) -> dict[str, ExplainabilityReport]:
        return {nid: self.explain(node) for nid, node in nodes.items()}
