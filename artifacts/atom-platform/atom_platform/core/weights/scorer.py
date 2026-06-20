"""
ATOM_PLATFORM importance and risk scorer.

Computes final importance and risk scores for nodes using a weighted
combination of graph metrics, structural signals, and semantic role weights.

Role-based weight multipliers adjust scores to reflect architectural significance:
- Core logic / graph engines that are central carry more importance weight.
- Infrastructure / config modules that are stable get lower risk adjustments.
"""

from __future__ import annotations

import logging
from typing import Any

from atom_platform.core.shared.models import GraphNode, GraphState, SemanticRole, Trait

logger = logging.getLogger("atom.weights.scorer")

_ROLE_IMPORTANCE_MULTIPLIER: dict[SemanticRole, float] = {
    SemanticRole.CORE_LOGIC: 1.4,
    SemanticRole.API_LAYER: 1.3,
    SemanticRole.SERVICE_LAYER: 1.2,
    SemanticRole.GRAPH_ENGINE: 1.3,
    SemanticRole.EVENT_PROCESSOR: 1.2,
    SemanticRole.DATA_MODEL: 1.1,
    SemanticRole.PLUGIN_SYSTEM: 1.1,
    SemanticRole.INFRASTRUCTURE: 1.0,
    SemanticRole.UTILITY: 0.8,
    SemanticRole.CONFIGURATION: 0.7,
    SemanticRole.TESTING: 0.5,
    SemanticRole.UNKNOWN: 0.9,
}

_ROLE_RISK_MULTIPLIER: dict[SemanticRole, float] = {
    SemanticRole.API_LAYER: 1.3,
    SemanticRole.CORE_LOGIC: 1.2,
    SemanticRole.SERVICE_LAYER: 1.2,
    SemanticRole.INFRASTRUCTURE: 1.1,
    SemanticRole.DATA_MODEL: 1.0,
    SemanticRole.GRAPH_ENGINE: 1.1,
    SemanticRole.EVENT_PROCESSOR: 1.1,
    SemanticRole.PLUGIN_SYSTEM: 1.0,
    SemanticRole.UTILITY: 0.9,
    SemanticRole.CONFIGURATION: 0.8,
    SemanticRole.TESTING: 0.3,
    SemanticRole.UNKNOWN: 1.0,
}

_TRAIT_IMPORTANCE_BONUS: dict[Trait, float] = {
    Trait.HTTP_EXPOSED: 0.05,
    Trait.GRAPH_CAPABLE: 0.05,
    Trait.AI_INTEGRATED: 0.08,
    Trait.EVENT_DRIVEN: 0.04,
    Trait.PLUGIN_COMPATIBLE: 0.04,
    Trait.PARALLELIZED: 0.03,
    Trait.STRONGLY_TYPED: 0.02,
    Trait.CACHE_AWARE: 0.02,
    Trait.ASYNC: 0.02,
    Trait.IO_HEAVY: 0.01,
    Trait.STATEFUL: 0.01,
}

_TRAIT_RISK_BONUS: dict[Trait, float] = {
    Trait.IO_HEAVY: 0.06,
    Trait.STATEFUL: 0.05,
    Trait.HTTP_EXPOSED: 0.04,
    Trait.PARALLELIZED: 0.04,
    Trait.EVENT_DRIVEN: 0.03,
    Trait.AI_INTEGRATED: 0.03,
    Trait.CACHE_AWARE: 0.02,
    Trait.GRAPH_CAPABLE: 0.02,
    Trait.ASYNC: 0.01,
    Trait.PLUGIN_COMPATIBLE: 0.01,
    Trait.STRONGLY_TYPED: -0.01,
}


class WeightScorer:
    """
    Computes and normalizes importance and risk scores for all graph nodes.

    The scorer is applied AFTER the graph metrics have been computed so it
    can incorporate both graph-structural signals and semantic context.
    """

    def score_all(self, state: GraphState) -> GraphState:
        """Apply weighted scoring to all nodes in the graph state."""
        if not state.nodes:
            return state

        for node in state.nodes.values():
            self._score_node(node)

        self._normalize(state)
        self._compute_global_metrics(state)
        return state

    def _score_node(self, node: GraphNode) -> None:
        role_imp = _ROLE_IMPORTANCE_MULTIPLIER.get(node.semantic_role, 1.0)
        role_risk = _ROLE_RISK_MULTIPLIER.get(node.semantic_role, 1.0)

        trait_imp_bonus = sum(_TRAIT_IMPORTANCE_BONUS.get(t, 0.0) for t in node.traits)
        trait_risk_bonus = sum(_TRAIT_RISK_BONUS.get(t, 0.0) for t in node.traits)

        base_imp = node.importance_score
        base_risk = node.risk_score

        node.importance_score = round(
            (base_imp * role_imp) + trait_imp_bonus, 4
        )
        node.risk_score = round(
            (base_risk * role_risk) + trait_risk_bonus, 4
        )

    def _normalize(self, state: GraphState) -> None:
        """Min-max normalize scores across all nodes to [0, 1]."""
        imp_values = [n.importance_score for n in state.nodes.values()]
        risk_values = [n.risk_score for n in state.nodes.values()]

        def normalize_field(nodes: list[GraphNode], attr: str, values: list[float]) -> None:
            min_v = min(values) if values else 0.0
            max_v = max(values) if values else 1.0
            span = max_v - min_v
            if span < 1e-9:
                for n in nodes:
                    setattr(n, attr, 0.5)
                return
            for n in nodes:
                raw = getattr(n, attr)
                setattr(n, attr, round((raw - min_v) / span, 4))

        all_nodes = list(state.nodes.values())
        normalize_field(all_nodes, "importance_score", imp_values)
        normalize_field(all_nodes, "risk_score", risk_values)

    def _compute_global_metrics(self, state: GraphState) -> None:
        """Append aggregate metrics to the GraphState."""
        nodes = list(state.nodes.values())
        if not nodes:
            return

        imp_scores = [n.importance_score for n in nodes]
        risk_scores = [n.risk_score for n in nodes]

        state.metrics["avg_importance"] = round(sum(imp_scores) / len(imp_scores), 4)
        state.metrics["max_importance"] = round(max(imp_scores), 4)
        state.metrics["avg_risk"] = round(sum(risk_scores) / len(risk_scores), 4)
        state.metrics["max_risk"] = round(max(risk_scores), 4)

        role_distribution: dict[str, int] = {}
        trait_distribution: dict[str, int] = {}
        for node in nodes:
            role_key = node.semantic_role.value
            role_distribution[role_key] = role_distribution.get(role_key, 0) + 1
            for trait in node.traits:
                trait_key = trait.value
                trait_distribution[trait_key] = trait_distribution.get(trait_key, 0) + 1

        state.metrics["role_distribution"] = role_distribution
        state.metrics["trait_distribution"] = trait_distribution

        top_by_importance = sorted(nodes, key=lambda n: n.importance_score, reverse=True)[:5]
        top_by_risk = sorted(nodes, key=lambda n: n.risk_score, reverse=True)[:5]
        state.metrics["top_important_nodes"] = [n.node_id for n in top_by_importance]
        state.metrics["top_risk_nodes"] = [n.node_id for n in top_by_risk]
