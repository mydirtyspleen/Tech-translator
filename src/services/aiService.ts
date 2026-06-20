import { GoogleGenAI, Type } from "@google/genai";
import { MastermindResponse } from "../types";

const ai = new GoogleGenAI({ apiKey: process.env.GEMINI_API_KEY || "" });

async function withRetry<T>(fn: () => Promise<T>, maxRetries = 5, initialDelay = 2000): Promise<T> {
  let retries = 0;
  while (true) {
    try {
      return await fn();
    } catch (error: any) {
      const errorStr = JSON.stringify(error);
      const isRateLimit = 
        error?.message?.includes('429') || 
        error?.status === 429 || 
        error?.code === 429 ||
        error?.message?.includes('RESOURCE_EXHAUSTED') ||
        errorStr.includes('429') ||
        errorStr.includes('RESOURCE_EXHAUSTED');

      if (isRateLimit && retries < maxRetries) {
        // Exponential backoff with jitter
        const delay = (initialDelay * Math.pow(2, retries)) + (Math.random() * 1000);
        console.warn(`Rate limit hit (429/RESOURCE_EXHAUSTED). Retrying in ${Math.round(delay)}ms... (Attempt ${retries + 1}/${maxRetries})`);
        await new Promise(resolve => setTimeout(resolve, delay));
        retries++;
        continue;
      }
      console.error("Gemini API Error after retries:", error);
      throw error;
    }
  }
}

export async function analyzeDataConcept(concept: string): Promise<MastermindResponse> {
  const model = "gemini-2.5-pro";
  
  const response = await withRetry(() => ai.models.generateContent({
    model,
    contents: `Analyze the following data concept, file type, business idea, or code snippet: "${concept}".
    
    Provide a comprehensive architectural blueprint for a data architect, focusing heavily on Agent Tool Stacks, Regex Intelligence, and Real-time interactions.
    
    CRITICAL DIRECTIVES:
    1. "Agent Tool Stack": Suggest how an AI agent would use these tools to automate the lifecycle of this data.
    2. "Regex Engine": Provide at least 3 powerful Regex patterns for data extraction, validation, and "language bridging". For each, include technical use, non-coder explanation, and specific "Agent Usage Instructions" (how an AI agent should apply this pattern).
    3. "UPC & Scanner Intelligence": If applicable, provide UPC metadata (manufacturer, check digit) and scanner logic.
    4. "PDF Alchemy": Provide extreme PDF-specific tricks (e.g., metadata stripping, layer manipulation, semantic PDF injection).
    5. "Real-time Strategy": Define Websocket endpoints and Webhook triggers for live data synchronization.
    6. "Tool Stacking": Provide the most powerful combinations of tools (SaaS, Open Source, APIs) to achieve "impossible" results.
    7. "Non-Coder Bridge": For EVERY section, provide a plain-English explanation of what that section means.
    8. "Instruction Manual": A detailed step-by-step guide for implementation.
    9. "API Overlay": Mock API endpoints for agent-to-system interaction.
    10. "Metadata Matrix": Include a "legal" section for compliance, GDPR, or licensing metadata.
    
    Return the response in JSON format matching this schema:
    {
      "metadataMatrix": {
        "technical": ["fields"],
        "descriptive": ["fields"],
        "administrative": ["fields"],
        "legal": ["compliance/licensing"],
        "nonCoderBridge": "Plain English explanation",
        "upcMetadata": { "format": "UPC-A", "checkDigit": "X", "manufacturer": "Name", "productCode": "Code" }
      },
      "semanticGraph": {
        "ontologies": ["vocabularies"],
        "rdfTriples": [{ "subject": "S", "predicate": "P", "object": "O" }],
        "nonCoderBridge": "Plain English explanation"
      },
      "embeddingStrategy": {
        "embeddingText": "Text",
        "vectorPayload": ["payload"],
        "nonCoderBridge": "Plain English explanation"
      },
      "regexEngine": [
        { "pattern": "regex", "description": "Technical use", "nonCoderExplanation": "Simple bridge", "usage": "Technical usage", "agentUsage": "How an AI agent uses this" }
      ],
      "realTimeStrategy": {
        "websockets": { "endpoint": "ws://...", "events": ["event"], "description": "Use case" },
        "webhooks": [{ "url": "https://...", "trigger": "On Change", "payload": "{...}" }]
      },
      "hacks": [
        { "technical": "The trick", "nonCoder": "Simple explanation" }
      ],
      "buildIdeas": [
        {
          "title": "Title",
          "description": "Technical description",
          "nonCoderDescription": "Simple description",
          "potentialTools": ["Tools"]
        }
      ],
      "toolStacking": {
        "scenario": "Technical scenario",
        "nonCoderScenario": "Simple scenario",
        "stack": [
          { "name": "Tool", "role": "Technical role", "integrationTrick": "Trick", "nonCoderRole": "Simple role" }
        ]
      },
      "fileAlchemy": {
        "transformations": [
          { "manipulation": "Name", "trick": "How", "impact": "Why", "nonCoderExplanation": "Simple explanation" }
        ],
        "pdfSpecific": ["PDF trick 1", "PDF trick 2"]
      },
      "instructionManual": [
        { "step": "Step 1", "action": "What to do", "implication": "Technical result", "nonCoderNote": "Simple takeaway" }
      ],
      "apiOverlay": [
        { "endpoint": "/api/v1/...", "method": "POST", "payload": "{...}", "description": "What it does" }
      ]
    }`,
    config: {
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          metadataMatrix: {
            type: Type.OBJECT,
            properties: {
              technical: { type: Type.ARRAY, items: { type: Type.STRING } },
              descriptive: { type: Type.ARRAY, items: { type: Type.STRING } },
              administrative: { type: Type.ARRAY, items: { type: Type.STRING } },
              legal: { type: Type.ARRAY, items: { type: Type.STRING } },
              nonCoderBridge: { type: Type.STRING },
              upcMetadata: {
                type: Type.OBJECT,
                properties: {
                  format: { type: Type.STRING },
                  checkDigit: { type: Type.STRING },
                  manufacturer: { type: Type.STRING },
                  productCode: { type: Type.STRING }
                }
              }
            },
            required: ["technical", "descriptive", "administrative", "legal", "nonCoderBridge"]
          },
          semanticGraph: {
            type: Type.OBJECT,
            properties: {
              ontologies: { type: Type.ARRAY, items: { type: Type.STRING } },
              rdfTriples: {
                type: Type.ARRAY,
                items: {
                  type: Type.OBJECT,
                  properties: {
                    subject: { type: Type.STRING },
                    predicate: { type: Type.STRING },
                    object: { type: Type.STRING }
                  },
                  required: ["subject", "predicate", "object"]
                }
              },
              nonCoderBridge: { type: Type.STRING }
            },
            required: ["ontologies", "rdfTriples", "nonCoderBridge"]
          },
          embeddingStrategy: {
            type: Type.OBJECT,
            properties: {
              embeddingText: { type: Type.STRING },
              vectorPayload: { type: Type.ARRAY, items: { type: Type.STRING } },
              nonCoderBridge: { type: Type.STRING }
            },
            required: ["embeddingText", "vectorPayload", "nonCoderBridge"]
          },
          regexEngine: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                pattern: { type: Type.STRING },
                description: { type: Type.STRING },
                nonCoderExplanation: { type: Type.STRING },
                usage: { type: Type.STRING },
                agentUsage: { type: Type.STRING }
              },
              required: ["pattern", "description", "nonCoderExplanation", "usage", "agentUsage"]
            }
          },
          realTimeStrategy: {
            type: Type.OBJECT,
            properties: {
              websockets: {
                type: Type.OBJECT,
                properties: {
                  endpoint: { type: Type.STRING },
                  events: { type: Type.ARRAY, items: { type: Type.STRING } },
                  description: { type: Type.STRING }
                },
                required: ["endpoint", "events", "description"]
              },
              webhooks: {
                type: Type.ARRAY,
                items: {
                  type: Type.OBJECT,
                  properties: {
                    url: { type: Type.STRING },
                    trigger: { type: Type.STRING },
                    payload: { type: Type.STRING }
                  },
                  required: ["url", "trigger", "payload"]
                }
              }
            },
            required: ["websockets", "webhooks"]
          },
          hacks: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                technical: { type: Type.STRING },
                nonCoder: { type: Type.STRING }
              },
              required: ["technical", "nonCoder"]
            }
          },
          buildIdeas: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                title: { type: Type.STRING },
                description: { type: Type.STRING },
                nonCoderDescription: { type: Type.STRING },
                potentialTools: { type: Type.ARRAY, items: { type: Type.STRING } }
              },
              required: ["title", "description", "nonCoderDescription", "potentialTools"]
            }
          },
          toolStacking: {
            type: Type.OBJECT,
            properties: {
              scenario: { type: Type.STRING },
              nonCoderScenario: { type: Type.STRING },
              stack: {
                type: Type.ARRAY,
                items: {
                  type: Type.OBJECT,
                  properties: {
                    name: { type: Type.STRING },
                    role: { type: Type.STRING },
                    integrationTrick: { type: Type.STRING },
                    nonCoderRole: { type: Type.STRING }
                  },
                  required: ["name", "role", "integrationTrick", "nonCoderRole"]
                }
              }
            },
            required: ["scenario", "nonCoderScenario", "stack"]
          },
          fileAlchemy: {
            type: Type.OBJECT,
            properties: {
              transformations: {
                type: Type.ARRAY,
                items: {
                  type: Type.OBJECT,
                  properties: {
                    manipulation: { type: Type.STRING },
                    trick: { type: Type.STRING },
                    impact: { type: Type.STRING },
                    nonCoderExplanation: { type: Type.STRING }
                  },
                  required: ["manipulation", "trick", "impact", "nonCoderExplanation"]
                }
              },
              pdfSpecific: {
                type: Type.ARRAY,
                items: { type: Type.STRING }
              }
            },
            required: ["transformations"]
          },
          instructionManual: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                step: { type: Type.STRING },
                action: { type: Type.STRING },
                implication: { type: Type.STRING },
                nonCoderNote: { type: Type.STRING }
              },
              required: ["step", "action", "implication", "nonCoderNote"]
            }
          },
          apiOverlay: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                endpoint: { type: Type.STRING },
                method: { type: Type.STRING },
                payload: { type: Type.STRING },
                description: { type: Type.STRING }
              },
              required: ["endpoint", "method", "payload", "description"]
            }
          }
        },
        required: ["metadataMatrix", "semanticGraph", "embeddingStrategy", "regexEngine", "realTimeStrategy", "hacks", "buildIdeas", "toolStacking", "fileAlchemy", "instructionManual", "apiOverlay"]
      }
    }
  }));

  return JSON.parse(response.text || "{}");
}

export async function buildProjectRoadmap(summaryData: any): Promise<any> {
  const model = "gemini-2.5-pro";
  
  const response = await withRetry(() => ai.models.generateContent({
    model,
    contents: `Analyze the following architecture intelligence summary generated by ATOM: ${JSON.stringify(summaryData)}.
    
    You are the Tech Translator Mastermind. Consume this summary and produce a simplified project roadmap and architectural analysis.
    
    1. "Project Classification": What kind of project is this?
    2. "Architecture Overview": High level summary of its structure.
    3. "Important Components": What are the core pieces?
    4. "Technical Debt Assessment": Current debt risks.
    5. "Recommended Next Features": What to build next.
    6. "Product Roadmap": A phased approach.
    7. "Suggested Refactors": Where to improve based on the ATOM metrics.

    Return the response in JSON format matching this schema:
    {
      "projectClassification": "Type of project",
      "architectureOverview": "High level summary",
      "importantComponents": [
        { "name": "Component Name", "description": "What it does", "importance": "Why it matters" }
      ],
      "technicalDebtAssessment": { "riskLevel": "High/Medium/Low", "findings": ["Finding 1"] },
      "recommendedNextFeatures": [
        { "feature": "Name", "description": "Detail", "implementationEffort": "Low/Medium/High" }
      ],
      "productRoadmap": [
        { "phase": "Phase 1", "milestones": ["Milestone 1"] }
      ],
      "suggestedRefactors": [
        { "component": "Component", "currentIssue": "Issue", "proposedArchitecture": "Solution" }
      ]
    }`,
    config: {
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          projectClassification: { type: Type.STRING },
          architectureOverview: { type: Type.STRING },
          importantComponents: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                name: { type: Type.STRING },
                description: { type: Type.STRING },
                importance: { type: Type.STRING }
              },
              required: ["name", "description", "importance"]
            }
          },
          technicalDebtAssessment: {
            type: Type.OBJECT,
            properties: {
              riskLevel: { type: Type.STRING },
              findings: { type: Type.ARRAY, items: { type: Type.STRING } }
            },
            required: ["riskLevel", "findings"]
          },
          recommendedNextFeatures: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                feature: { type: Type.STRING },
                description: { type: Type.STRING },
                implementationEffort: { type: Type.STRING }
              },
              required: ["feature", "description", "implementationEffort"]
            }
          },
          productRoadmap: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                phase: { type: Type.STRING },
                milestones: { type: Type.ARRAY, items: { type: Type.STRING } }
              },
              required: ["phase", "milestones"]
            }
          },
          suggestedRefactors: {
            type: Type.ARRAY,
            items: {
              type: Type.OBJECT,
              properties: {
                component: { type: Type.STRING },
                currentIssue: { type: Type.STRING },
                proposedArchitecture: { type: Type.STRING }
              },
              required: ["component", "currentIssue", "proposedArchitecture"]
            }
          }
        },
        required: ["projectClassification", "architectureOverview", "importantComponents", "technicalDebtAssessment", "recommendedNextFeatures", "productRoadmap", "suggestedRefactors"]
      }
    }
  }));

  return JSON.parse(response.text || "{}");
}

export async function enhanceCodeOrTool(input: string): Promise<any> {
  const model = "gemini-2.5-pro";
  
  const response = await withRetry(() => ai.models.generateContent({
    model,
    contents: `Enhance the following code snippet or tool description: "${input}".
    
    Provide:
    1. "Enhanced Version": A significantly improved, more robust, or more efficient version.
    2. "Improvements List": A list of specific enhancements made.
    3. "Outcome Analysis": The expected impact of these improvements.
    4. "Security Audit": A brief check for potential vulnerabilities.
    5. "Integration Tips": How to best use this in a modular system.
    
    Return the response in JSON format matching this schema:
    {
      "enhancedVersion": "The code or tool description",
      "improvements": ["Improvement 1", "Improvement 2"],
      "outcome": "Expected outcome",
      "security": "Security notes",
      "integration": "Tips"
    }`,
    config: {
      responseMimeType: "application/json",
      responseSchema: {
        type: Type.OBJECT,
        properties: {
          enhancedVersion: { type: Type.STRING },
          improvements: { type: Type.ARRAY, items: { type: Type.STRING } },
          outcome: { type: Type.STRING },
          security: { type: Type.STRING },
          integration: { type: Type.STRING }
        },
        required: ["enhancedVersion", "improvements", "outcome", "security", "integration"]
      }
    }
  }));

  return JSON.parse(response.text || "{}");
}
