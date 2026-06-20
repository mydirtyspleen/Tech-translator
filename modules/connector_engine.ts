import { ToolModule } from "./_interface";

export interface SystemConnector {
  connector: string;
  name: string;
  status: "connected" | "disconnected" | "error" | "unconfigured";
  auth: "token" | "oauth" | "apiKey" | "basic" | "not_required";
  configSchema: Record<string, { type: "string" | "boolean"; required: boolean; label: string }>;
  metrics?: { pingTimeMs: number; lastSync: string; activeHooks: number };
}

export const KNOWN_CONNECTORS: SystemConnector[] = [
  {
    connector: "google_sheets",
    name: "Google Sheets",
    status: "connected",
    auth: "oauth",
    configSchema: {
      spreadsheetId: { type: "string", required: true, label: "Spreadsheet ID" },
      sheetName: { type: "string", required: false, label: "Sheet Name" }
    },
    metrics: { pingTimeMs: 120, lastSync: "2026-06-19T10:00:00Z", activeHooks: 1 }
  },
  {
    connector: "github",
    name: "GitHub Developer API",
    status: "connected",
    auth: "token",
    configSchema: {
      repoPath: { type: "string", required: true, label: "Repository Path (owner/repo)" },
      branch: { type: "string", required: true, label: "Target Branch" }
    },
    metrics: { pingTimeMs: 98, lastSync: "2026-06-19T10:15:00Z", activeHooks: 3 }
  },
  {
    connector: "notion",
    name: "Notion Integration Hub",
    status: "disconnected",
    auth: "token",
    configSchema: {
      databaseId: { type: "string", required: true, label: "Notion Database ID" }
    }
  },
  {
    connector: "airtable",
    name: "Airtable Ingestion",
    status: "unconfigured",
    auth: "apiKey",
    configSchema: {
      baseId: { type: "string", required: true, label: "Airtable Base ID" },
      tableName: { type: "string", required: true, label: "Table Name" }
    }
  },
  {
    connector: "supabase",
    name: "Supabase PG Engine",
    status: "connected",
    auth: "apiKey",
    configSchema: {
      supabaseUrl: { type: "string", required: true, label: "Database Edge URL" },
      secretApiKey: { type: "string", required: true, label: "Secret API Key (service_role)" }
    },
    metrics: { pingTimeMs: 45, lastSync: "2026-06-19T10:20:00Z", activeHooks: 4 }
  },
  {
    connector: "firebase",
    name: "Firebase Cloud Firestore",
    status: "connected",
    auth: "apiKey",
    configSchema: {
      projectId: { type: "string", required: true, label: "Firebase Project ID" }
    },
    metrics: { pingTimeMs: 50, lastSync: "2026-06-19T10:22:00Z", activeHooks: 8 }
  },
  {
    connector: "stripe",
    name: "Stripe Portal Engine",
    status: "connected",
    auth: "token",
    configSchema: {
      webhookSigningSecret: { type: "string", required: false, label: "Signing Secret" }
    },
    metrics: { pingTimeMs: 140, lastSync: "2026-06-19T10:18:00Z", activeHooks: 2 }
  },
  {
    connector: "slack",
    name: "Slack Notifications Matrix",
    status: "connected",
    auth: "token",
    configSchema: {
      webhookUrl: { type: "string", required: true, label: "Incoming Webhook URL" }
    },
    metrics: { pingTimeMs: 80, lastSync: "2026-06-19T10:12:00Z", activeHooks: 0 }
  },
  {
    connector: "discord",
    name: "Discord Webhook Bridge",
    status: "unconfigured",
    auth: "apiKey",
    configSchema: {
      webhookId: { type: "string", required: true, label: "Discord Webhook URL" }
    }
  },
  {
    connector: "hubspot",
    name: "HubSpot CRM Sync",
    status: "connected",
    auth: "token",
    configSchema: {
      appId: { type: "string", required: true, label: "HubSpot App Portal ID" }
    },
    metrics: { pingTimeMs: 210, lastSync: "2026-06-19T09:40:00Z", activeHooks: 1 }
  },
  {
    connector: "openai",
    name: "OpenAI GPT-4o Ingress",
    status: "connected",
    auth: "apiKey",
    configSchema: {
      organizationId: { type: "string", required: false, label: "Organization ID" }
    },
    metrics: { pingTimeMs: 190, lastSync: "2026-06-19T10:24:00Z", activeHooks: 0 }
  },
  {
    connector: "gemini",
    name: "Google Gemini v1 Portal",
    status: "connected",
    auth: "apiKey",
    configSchema: {
      projectLocation: { type: "string", required: false, label: "Vertex Cloud Location" }
    },
    metrics: { pingTimeMs: 130, lastSync: "2026-06-19T10:25:00Z", activeHooks: 0 }
  },
  {
    connector: "anthropic",
    name: "Claude Bedrock Link",
    status: "disconnected",
    auth: "apiKey",
    configSchema: {
      awsAccessKey: { type: "string", required: true, label: "Access Key ID" }
    }
  },
  {
    connector: "resend",
    name: "Resend Email Dispatcher",
    status: "connected",
    auth: "apiKey",
    configSchema: {
      fromAddress: { type: "string", required: true, label: "Authorized From Sender Email" }
    },
    metrics: { pingTimeMs: 75, lastSync: "2026-06-19T10:20:00Z", activeHooks: 0 }
  },
  {
    connector: "posthog",
    name: "PostHog Analytics Gateway",
    status: "connected",
    auth: "apiKey",
    configSchema: {
      hostUrl: { type: "string", required: true, label: "Telemetry Endpoint" }
    },
    metrics: { pingTimeMs: 105, lastSync: "2026-06-19T10:05:00Z", activeHooks: 0 }
  }
];

const connector_engine: ToolModule = {
  name: "connector_engine",
  version: "1.0.0",
  type: "connecting_networks",
  inputs: ["string"],
  outputs: ["SystemConnector[]"],
  metadata: {
    complexity: "low",
    usage_count: 0
  },
  run: async (input: string): Promise<any> => {
    const normalizedInput = input.trim().toLowerCase();
    if (!normalizedInput || normalizedInput === "all") {
      return KNOWN_CONNECTORS;
    }
    return KNOWN_CONNECTORS.filter(c => 
      c.connector.toLowerCase().includes(normalizedInput) || 
      c.name.toLowerCase().includes(normalizedInput)
    );
  }
};

export default connector_engine;
