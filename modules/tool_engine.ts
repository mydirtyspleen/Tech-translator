import { ToolModule } from "./_interface";

export interface SystemTool {
  tool: string;
  category: "api" | "sdk" | "database" | "llm" | "cli" | "storage" | "messaging" | "payment" | "authentication" | "analytics" | "hosting" | "search" | "automation" | "crm" | "inventory" | "research";
  version: string;
  auth: "none" | "apiKey" | "bearer" | "oauth" | "basic";
  documentation: string;
  methods: string[];
}

export const BUILTIN_TOOLS: SystemTool[] = [
  {
    tool: "stripe",
    category: "payment",
    version: "2025-01",
    auth: "bearer",
    documentation: "Complete Stripe SDK wrapper supporting charging tokens, standard invoicing, and payment intent workflows.",
    methods: ["payment_intents.create", "customers.create", "subscriptions.create", "refunds.create"]
  },
  {
    tool: "resend",
    category: "messaging",
    version: "2.0.0",
    auth: "apiKey",
    documentation: "Email injection and transactional delivery API supporting customized HTML templating and analytics tracking.",
    methods: ["emails.send", "domains.verify", "audiences.create"]
  },
  {
    tool: "supabase",
    category: "database",
    version: "2.39.0",
    auth: "apiKey",
    documentation: "Hosted Postgres database services with real-time replication, PostgREST query APIs, and built-in vector support.",
    methods: ["from.select", "from.insert", "from.update", "from.delete", "rpc"]
  },
  {
    tool: "twilio",
    category: "messaging",
    version: "5.1.0",
    auth: "basic",
    documentation: "SMS, WhatsApp, and voice communications gateway with robust verification and automated routing.",
    methods: ["messages.create", "calls.create", "verify.services.create"]
  },
  {
    tool: "gemini_api",
    category: "llm",
    version: "1.29.0",
    auth: "apiKey",
    documentation: "Google GenAI models for high-performance text parsing, multimodal processing, code translation, and structure extraction.",
    methods: ["models.generateContent", "models.embedContent", "models.startChat"]
  },
  {
    tool: "github_cli",
    category: "cli",
    version: "2.25.0",
    auth: "oauth",
    documentation: "Developer workflow automation tool for managing pull requests, git branch commits, actions deployment, and secret variables.",
    methods: ["repo.clone", "pr.create", "run.watch", "secret.set"]
  },
  {
    tool: "docker",
    category: "hosting",
    version: "24.0",
    auth: "none",
    documentation: "Container infrastructure platform for compiling images, configuring volumes, and deployment scaling.",
    methods: ["build", "run", "push", "system.prune"]
  }
];

const tool_engine: ToolModule = {
  name: "tool_engine",
  version: "3.0.0",
  type: "tool_management",
  inputs: ["string"],
  outputs: ["SystemTool[]"],
  metadata: {
    complexity: "medium",
    usage_count: 0
  },
  run: async (input: string): Promise<any> => {
    // Return matching tools based on category or search keyword
    const normalizedInput = input.trim().toLowerCase();
    if (!normalizedInput || normalizedInput === "all") {
      return BUILTIN_TOOLS;
    }
    return BUILTIN_TOOLS.filter(t => 
      t.tool.toLowerCase().includes(normalizedInput) || 
      t.category.toLowerCase().includes(normalizedInput) ||
      t.documentation.toLowerCase().includes(normalizedInput)
    );
  }
};

export default tool_engine;
