export interface MetadataMatrix {
  technical: string[];
  descriptive: string[];
  administrative: string[];
  legal: string[];
}

export interface SemanticGraph {
  ontologies: string[];
  rdfTriples: { subject: string; predicate: string; object: string }[];
}

export interface EmbeddingStrategy {
  embeddingText: string;
  vectorPayload: string[];
}

export interface MastermindResponse {
  metadataMatrix: MetadataMatrix & { 
    nonCoderBridge: string;
    upcMetadata?: {
      format: string;
      checkDigit: string;
      manufacturer: string;
      productCode: string;
    };
  };
  semanticGraph: SemanticGraph & { nonCoderBridge: string };
  embeddingStrategy: EmbeddingStrategy & { nonCoderBridge: string };
  regexEngine: {
    pattern: string;
    description: string;
    nonCoderExplanation: string;
    usage: string;
    agentUsage: string;
  }[];
  realTimeStrategy: {
    websockets: {
      endpoint: string;
      events: string[];
      description: string;
    };
    webhooks: {
      url: string;
      trigger: string;
      payload: string;
    }[];
  };
  hacks: { technical: string; nonCoder: string }[];
  buildIdeas: {
    title: string;
    description: string;
    nonCoderDescription: string;
    potentialTools: string[];
  }[];
  toolStacking: {
    scenario: string;
    nonCoderScenario: string;
    stack: { name: string; role: string; integrationTrick: string; nonCoderRole: string }[];
  };
  fileAlchemy: {
    transformations: {
      manipulation: string;
      trick: string;
      impact: string;
      nonCoderExplanation: string;
    }[];
    pdfSpecific?: string[];
  };
  instructionManual: {
    step: string;
    action: string;
    implication: string;
    nonCoderNote: string;
  }[];
  apiOverlay: {
    endpoint: string;
    method: string;
    payload: string;
    description: string;
  }[];
}

export interface AtomGraphNode {
  node_id: string;
  label: string;
  kind: string;
  importance_score: number;
  risk_score: number;
  centrality: number;
  instability: number;
  coupling: number;
  semantic_role: string;
  traits: string[];
}

export interface AtomGraph {
  nodes: AtomGraphNode[];
  edges: any[];
  metrics: Record<string, number>;
}

export interface ArchitectureSummary {
  appName: string;
  architectureOverview: string;
  metrics: {
    totalNodes: number;
    averageRiskIndex: string;
    criticalComponentCount: number;
  };
  criticalComponents: { id: string; name: string; role: string; centrality: string }[];
  bottlenecks: string[];
  technicalDebtRisk: string;
  refactoringOpportunities: string[];
}

export interface MastermindProjectAnalysis {
  projectClassification: string;
  architectureOverview: string;
  importantComponents: { name: string; description: string; importance: string }[];
  technicalDebtAssessment: { riskLevel: string; findings: string[] };
  recommendedNextFeatures: { feature: string; description: string; implementationEffort: string }[];
  productRoadmap: { phase: string; milestones: string[] }[];
  suggestedRefactors: { component: string; currentIssue: string; proposedArchitecture: string }[];
}

export interface ExternalTool {
  id: string;
  name: string;
  description: string;
  endpoint: string;
  method: 'GET' | 'POST' | 'PUT' | 'DELETE';
  authType: 'none' | 'apiKey' | 'bearer';
  authValue?: string;
  status: 'active' | 'inactive';
  category?: string;
  icon?: string;
  tags?: string[];
}

export interface Theme {
  id: string;
  name: string;
  colors: {
    bg: string;
    sidebar: string;
    primary: string;
    accent: string;
    text: string;
    border: string;
  };
}

export interface UserSettings {
  name: string;
  email: string;
  autoSave: boolean;
  nonCoderMode: boolean;
  notifications: boolean;
  defaultModel: string;
  apiKey?: string;
  geminiKey?: string;
  openaiKey?: string;
  anthropicKey?: string;
}
