import { AtomGraph, ArchitectureSummary } from "../src/types";

export class ArchitectureIntelligenceLayer {
  static analyze(graph: AtomGraph): ArchitectureSummary {
    const nodes = graph.nodes || [];
    
    let totalRisk = 0;
    const highRiskNodes: any[] = [];
    const criticalComponents: any[] = [];
    const bottlenecks: any[] = [];

    for (const node of nodes) {
      if ((node.importance_score || 0) > 0.7) {
        criticalComponents.push(node);
      }
      if ((node.risk_score || 0) > 0.6) {
        highRiskNodes.push(node);
      }
      if ((node.centrality || 0) > 0.8 && (node.coupling || 0) > 0.7) {
        bottlenecks.push(node);
      }
      totalRisk += (node.risk_score || 0);
    }

    const avgRisk = nodes.length > 0 ? totalRisk / nodes.length : 0;
    
    const observations: string[] = [];
    if (criticalComponents.length > 0) {
      observations.push(`The architecture heavily relies on ${criticalComponents.length} critical components, creating potential single points of failure.`);
    }
    if (bottlenecks.length > 0) {
      observations.push(`There are ${bottlenecks.length} bottleneck nodes identified with high centrality and coupling.`);
    }
    if (avgRisk > 0.5) {
      observations.push("Technical debt risk is elevated. Significant refactoring recommended.");
    } else {
      observations.push("The architecture appears relatively stable with manageable technical debt.");
    }

    const refactoringOpportunities = highRiskNodes.map((n: any) => 
      `Refactor ${n.label} (Role: ${n.semantic_role}) to reduce its high risk score (${(n.risk_score || 0).toFixed(2)}).`
    );

    return {
      appName: "Analyzed Repository",
      architectureOverview: observations.join(" "),
      metrics: {
        totalNodes: nodes.length,
        averageRiskIndex: avgRisk.toFixed(2),
        criticalComponentCount: criticalComponents.length
      },
      criticalComponents: criticalComponents.map((n: any) => ({
        id: n.node_id,
        name: n.label,
        role: n.semantic_role,
        centrality: (n.centrality || 0).toFixed(2)
      })),
      bottlenecks: bottlenecks.map((n: any) => n.label),
      technicalDebtRisk: avgRisk > 0.5 ? "High" : (avgRisk > 0.3 ? "Medium" : "Low"),
      refactoringOpportunities
    };
  }
}
