import express from "express";
import { createServer as createViteServer } from "vite";
import path from "path";
import fs from "fs";
import multer from "multer";
import { fileURLToPath } from "url";
import AdmZip from "adm-zip";
import { execSync } from "child_process";

// Custom Engines Imports
import { Orchestrator } from "./core/orchestrator";
import { RegistryManager } from "./core/registry_manager";
import { createRequire } from "module";
const require = createRequire(import.meta.url);
const archiver = require("archiver");

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = 3000;

// Middleware
app.use(express.json());

// Storage Setup
const storage = multer.diskStorage({
  destination: (req, file, cb) => {
    const uploadPath = path.join(process.cwd(), "uploads");
    if (!fs.existsSync(uploadPath)) fs.mkdirSync(uploadPath);
    cb(null, uploadPath);
  },
  filename: (req, file, cb) => {
    cb(null, `${Date.now()}-${path.basename(file.originalname)}`);
  }
});
const upload = multer({ storage });

// Directory Initialization
const DIRS = [
  "api",
  "core",
  "modules",
  "registry",
  "devroom",
  "overlay",
  "versions",
  "examples",
  "uploads"
];

DIRS.forEach(dir => {
  const fullPath = path.join(process.cwd(), dir);
  if (!fs.existsSync(fullPath)) fs.mkdirSync(fullPath);
});

// Registry Initialization
const REGISTRY_PATH = path.join(process.cwd(), "registry", "system_registry.json");
const TOOLS_PATH = path.join(process.cwd(), "registry", "tools.json");

if (!fs.existsSync(REGISTRY_PATH)) {
  fs.writeFileSync(REGISTRY_PATH, JSON.stringify({
    agents: [],
    patterns: [],
    translationResults: [],
    events: [],
    generatedModules: []
  }, null, 2));
}

if (!fs.existsSync(TOOLS_PATH)) {
  fs.writeFileSync(TOOLS_PATH, JSON.stringify([], null, 2));
}

// --- API ENDPOINTS ---

// 0. External Tools Management
app.get("/api/tools", async (req, res) => {
  const tools = JSON.parse(await fs.promises.readFile(TOOLS_PATH, "utf-8"));
  res.json(tools);
});

app.post("/api/tools", async (req, res) => {
  const tool = req.body;
  const tools = JSON.parse(await fs.promises.readFile(TOOLS_PATH, "utf-8"));
  tools.push(tool);
  await fs.promises.writeFile(TOOLS_PATH, JSON.stringify(tools, null, 2));
  res.json({ status: "success", tool });
});

app.delete("/api/tools/:id", async (req, res) => {
  const { id } = req.params;
  let tools = JSON.parse(await fs.promises.readFile(TOOLS_PATH, "utf-8"));
  tools = tools.filter((t: any) => t.id !== id);
  await fs.promises.writeFile(TOOLS_PATH, JSON.stringify(tools, null, 2));
  res.json({ status: "success" });
});

app.post("/api/tools/execute", async (req, res) => {
  const { id, payload } = req.body;
  const tools = JSON.parse(await fs.promises.readFile(TOOLS_PATH, "utf-8"));
  const tool = tools.find((t: any) => t.id === id);

  if (!tool) {
    return res.status(404).json({ error: "Tool not found" });
  }

  try {
    const headers: Record<string, string> = {
      "Content-Type": "application/json"
    };

    if (tool.authType === 'apiKey') {
      headers["X-API-KEY"] = tool.authValue;
    } else if (tool.authType === 'bearer') {
      headers["Authorization"] = `Bearer ${tool.authValue}`;
    }

    const endpointUrl = new URL(tool.endpoint);
    if (["localhost", "127.0.0.1", "169.254.169.254", "::1"].includes(endpointUrl.hostname)) {
      return res.status(403).json({ error: "SSRF prevention: invalid hostname" });
    }

    const response = await fetch(tool.endpoint, {
      method: tool.method,
      headers,
      body: tool.method !== 'GET' ? JSON.stringify(payload) : undefined
    });

    const data = await response.json();
    res.json({ status: response.status, data });
  } catch (err: any) {
    console.error("Tool execution failed", err);
    res.status(500).json({ error: "Execution failed", details: err.message });
  }
});

import { analyzeDataConcept, enhanceCodeOrTool, buildProjectRoadmap } from "./src/services/aiService";
import { analyze as analyzeSemantic } from "./modules/semantic_engine";
import { ValidationEngine } from "./modules/validation_engine";
import { match as matchRegex } from "./modules/regex_engine";
import { ArchitectureIntelligenceLayer } from "./modules/architecture_intelligence";

// 1. Universal Scanner
app.post("/api/scan", upload.single("file"), async (req, res) => {
  const { text, url } = req.body;
  const file = req.file;

  console.log("Scanning input:", { text, url, file: file?.originalname });

  try {
    let contentToScan = text || "";
    if (file) {
      if (file.buffer) {
        contentToScan += `\n${file.buffer.toString('utf-8')}`;
      } else {
        contentToScan += ` [File: ${file.originalname}]`;
      }
    }
    if (url) {
      contentToScan += ` [URL: ${url}]`;
    }

    const aiResult = await enhanceCodeOrTool(contentToScan || "Empty scan input");
    const semanticRes = await analyzeSemantic(contentToScan);
    const regexHits = matchRegex(contentToScan);
    const validationFindings = ValidationEngine.validate("code", contentToScan);

    const scanResult = {
      id: Date.now(),
      timestamp: new Date().toISOString(),
      source: file ? "file" : text ? "text" : "url",
      intent: semanticRes.intent,
      product_type: semanticRes.product_type,
      confidence: 0.95,
      metadata: {
        type: file?.mimetype || "text/plain",
        size: file?.size || text?.length || 0
      },
      findings: [
        { engine: "gemini_scan", insights: aiResult, confidence: 0.95 },
        { engine: "regex_engine", hits: regexHits.length, details: regexHits },
        { engine: "validation_engine", items: validationFindings }
      ]
    };

    // Update Registry
    const registry = await RegistryManager.readRegistry(REGISTRY_PATH) || { events: [] };
    if (!registry.events) registry.events = [];
    registry.events.push({ type: "scan", timestamp: scanResult.timestamp, resultId: scanResult.id });
    await RegistryManager.writeRegistry(REGISTRY_PATH, registry);

    res.json(scanResult);
  } catch (err: any) {
    res.status(500).json({ error: "Scan failed", details: err.message });
  }
});

// 2. Translation Engine
app.post("/api/translate", async (req, res) => {
  const { input } = req.body;
  
  try {
    // We already have analyzeDataConcept for the frontend fields
    const aiResult = await analyzeDataConcept(input || "Default translation task");
    const semanticRes = await analyzeSemantic(input || "");
    
    // As requested: unstructured translation object with intent, agents, actions, result, summary
    // BUT we also need resultData so the frontend can render the schema matrices
    const translation = {
      intent: semanticRes.intent || aiResult.buildIdeas?.[0]?.title || "general_concept",
      agents: semanticRes.required_engines || ["semantic_engine", "product_factory"],
      actions: ["validate", "translate", "generate", "deploy"],
      result: semanticRes.product_type || "SaaS Starter",
      summary: aiResult.buildIdeas?.[0]?.description || "AI-generated blueprint from high-level user concept.",
      resultData: aiResult,
      concept: input,
      timestamp: new Date().toISOString()
    };

    const registry = await RegistryManager.readRegistry(REGISTRY_PATH) || { translationResults: [] };
    if (!registry.translationResults) registry.translationResults = [];
    registry.translationResults.push(translation);
    await RegistryManager.writeRegistry(REGISTRY_PATH, registry);

    res.json(translation);
  } catch (err: any) {
    res.status(500).json({ error: "Translation failed", details: err.message });
  }
});

// 3. Generator
app.post("/api/generate", async (req, res) => {
  const { blueprint } = req.body;
  const version = `v${Date.now()}`;
  const versionPath = path.join(process.cwd(), "versions", version);
  
  fs.mkdirSync(versionPath);
  fs.writeFileSync(path.join(versionPath, "module.py"), "# Generated Module\nprint('Hello World')");

  const registry = await RegistryManager.readRegistry(REGISTRY_PATH) || { generatedModules: [] };
  if (!registry.generatedModules) registry.generatedModules = [];
  registry.generatedModules.push({ version, timestamp: new Date().toISOString() });
  await RegistryManager.writeRegistry(REGISTRY_PATH, registry);

  res.json({ status: "success", version, path: versionPath });
});

app.post('/api/hello', (req, res) => res.json({ hello: 'world' }));

// AIL Project Analysis Endpoint
app.post("/api/project/analyze", upload.single("projectZip"), async (req, res) => {
  try {
    const file = req.file;
    if (!file) throw new Error("No zip file uploaded");

    // Extract ZIP
    const extractDir = path.join(process.cwd(), "uploads", `extract_${Date.now()}`);
    fs.mkdirSync(extractDir);
    const zip = new AdmZip(file.path);
    zip.extractAllTo(extractDir, true);

    // Run ATOM scan
    const atomOutputDir = path.join(process.cwd(), "uploads", `atom_output_${Date.now()}`);
    const cmd = `python3 -m atom_platform.cli.main scan "${extractDir}" --output "${atomOutputDir}" --export json --no-cache`;
    
    console.log(`Running ATOM: ${cmd}`);
    execSync(cmd, { 
      cwd: path.join(process.cwd(), "artifacts", "atom-platform"), 
      stdio: "inherit" 
    });

    // Read graph.json
    const graphPath = path.join(atomOutputDir, "graph.json");
    if (!fs.existsSync(graphPath)) {
      throw new Error("ATOM did not generate graph.json");
    }
    const atomGraphData = JSON.parse(fs.readFileSync(graphPath, "utf-8"));

    // Cleanup
    fs.rmSync(extractDir, { recursive: true, force: true });
    fs.rmSync(file.path, { force: true });

    // AIL: Architecture Intelligence Layer computes simplified summary
    const summary = ArchitectureIntelligenceLayer.analyze(atomGraphData);

    // Mastermind: build the roadmap/suggestions using AiService
    const mastermind = await buildProjectRoadmap(summary);

    const response = {
      summary,
      mastermind
    };

    // Store in system registry as an event
    const registry = await RegistryManager.readRegistry(REGISTRY_PATH) || { events: [] };
    if (!registry.events) registry.events = [];
    registry.events.push({ type: "atom_scan", timestamp: new Date().toISOString(), resultId: `proj_${Date.now()}` });
    await RegistryManager.writeRegistry(REGISTRY_PATH, registry);

    res.json(response);
  } catch (err: any) {
    console.error(err);
    res.status(500).json({ error: "Project analysis failed", details: err.message });
  }
});

// Settings Keys Endpoint
app.post("/api/settings/keys", async (req, res) => {
  const { geminiKey, openaiKey, anthropicKey, defaultModel } = req.body;
  
  if (['geminiKey', 'openaiKey', 'anthropicKey'].some(key => req.body[key] && (req.body[key].includes('\n') || req.body[key].includes('\r') || req.body[key].includes('$')))) {
    return res.status(400).json({ error: "Invalid key format: potentially unsafe characters detected" });
  }

  const updated: string[] = [];
  const envPath = path.join(process.cwd(), '.env.local');
  let envContent = fs.existsSync(envPath) ? fs.readFileSync(envPath, 'utf8') : '';

  const updateEnv = (keyName: string, value: string, regex: RegExp) => {
    if (value && regex.test(value)) {
      const line = `${keyName}=${value}`;
      if (envContent.includes(`${keyName}=`)) {
        envContent = envContent.replace(new RegExp(`^${keyName}=.*`, 'm'), line);
      } else {
        envContent += `${envContent.endsWith('\n') || !envContent ? '' : '\n'}${line}\n`;
      }
      return true;
    }
    return false;
  };

  if (geminiKey && updateEnv('GEMINI_API_KEY', geminiKey, /^AIza[0-9A-Za-z\-_]{35}$/)) updated.push('gemini');
  if (openaiKey && updateEnv('OPENAI_API_KEY', openaiKey, /^sk-[A-Za-z0-9]{32,}$/)) updated.push('openai');
  if (anthropicKey && updateEnv('ANTHROPIC_API_KEY', anthropicKey, /^sk-ant-[A-Za-z0-9\-_]{32,}$/)) updated.push('anthropic');

  if (updated.length > 0) {
    fs.writeFileSync(envPath, envContent, 'utf8');
    // Reload dotenv if needed? For now we just write it.
    
    // Log success
    const registry = await RegistryManager.readRegistry(REGISTRY_PATH) || { events: [] };
    if (!registry.events) registry.events = [];
    registry.events.push({ type: "settings_update", timestamp: new Date().toISOString(), resultId: `keys_${updated.join('_')}` });
    await RegistryManager.writeRegistry(REGISTRY_PATH, registry);
  }

  res.json({ success: true, updated });
});

// 4. Registry Access
app.get("/api/registry", async (req, res) => {
  const registry = JSON.parse(await fs.promises.readFile(REGISTRY_PATH, "utf-8"));
  res.json(registry);
});

// --- NEW PLATFORM ENGINE API ENDPOINTS ---

// Knowledge Engine API
const KNOWLEDGE_REGISTRY_PATH = path.join(process.cwd(), "registry", "knowledge_registry.json");

app.get("/api/knowledge", (req, res) => {
  if (!fs.existsSync(KNOWLEDGE_REGISTRY_PATH)) {
    return res.json([]);
  }
  const knowledge = JSON.parse(fs.readFileSync(KNOWLEDGE_REGISTRY_PATH, "utf-8"));
  res.json(knowledge);
});

app.post("/api/knowledge", async (req, res) => {
  const item = req.body;
  const knowledge = await RegistryManager.readRegistry(KNOWLEDGE_REGISTRY_PATH) || [];
  
  item.id = item.id || `asset_${Date.now()}`;
  
  const existingIndex = knowledge.findIndex((k: any) => k.id === item.id);
  if (existingIndex >= 0) {
    knowledge[existingIndex] = {
      ...knowledge[existingIndex],
      ...item,
      updated_at: new Date().toISOString()
    };
  } else {
    item.created_at = item.created_at || new Date().toISOString();
    item.updated_at = new Date().toISOString();
    knowledge.push(item);
  }
  
  await RegistryManager.writeRegistry(KNOWLEDGE_REGISTRY_PATH, knowledge);

  // Update System Registry log
  const registry = await RegistryManager.readRegistry(REGISTRY_PATH) || { events: [] };
  if (!registry.events) registry.events = [];
  registry.events.push({ type: "knowledge_add", timestamp: new Date().toISOString(), resultId: item.id });
  await RegistryManager.writeRegistry(REGISTRY_PATH, registry);

  res.json({ status: "success", item });
});

app.delete("/api/knowledge/:id", async (req, res) => {
  const { id } = req.params;
  if (!fs.existsSync(KNOWLEDGE_REGISTRY_PATH)) {
    return res.status(404).json({ error: "Registry not found" });
  }
  let knowledge = await RegistryManager.readRegistry(KNOWLEDGE_REGISTRY_PATH) || [];
  knowledge = knowledge.filter((item: any) => item.id !== id);
  await RegistryManager.writeRegistry(KNOWLEDGE_REGISTRY_PATH, knowledge);
  res.json({ status: "success" });
});

// Dependency Engine API
app.post("/api/dependencies/scan", async (req, res) => {
  const { code, manager } = req.body;
  try {
    const result = await Orchestrator.dispatch("dependencies_scan", { code, manager });
    res.json(result);
  } catch (err: any) {
    res.status(500).json({ error: "Dependency scan failed", details: err.message });
  }
});

// Validation Engine API
app.post("/api/validation/run", async (req, res) => {
  const { payload, type } = req.body;
  try {
    const result = await Orchestrator.dispatch("validation_run", { payload, type });
    res.json(result);
  } catch (err: any) {
    res.status(500).json({ error: "Validation process failed", details: err.message });
  }
});

// Tool Engine API
app.get("/api/tools/system", async (req, res) => {
  const { q } = req.query;
  try {
    const result = await Orchestrator.dispatch("tools_system", { q });
    res.json(result);
  } catch (err: any) {
    res.status(500).json({ error: "Tools fetch failed", details: err.message });
  }
});

// Connector Engine API
app.get("/api/connectors", async (req, res) => {
  const { q } = req.query;
  try {
    const result = await Orchestrator.dispatch("connectors_system", { q });
    res.json(result);
  } catch (err: any) {
    res.status(500).json({ error: "Connectors fetch failed", details: err.message });
  }
});

// Product Factory API
app.post("/api/product/build", async (req, res) => {
  const { productType } = req.body;
  try {
    const result = await Orchestrator.dispatch("product_build", { productType });
    res.json(result);
  } catch (err: any) {
    res.status(500).json({ error: "Product compilation failed", details: err.message });
  }
});

// Output Export System Endpoint
app.post("/api/sandbox/run", async (req, res) => {
  try {
    const result = await Orchestrator.dispatch("sandbox_simulate", { input: req.body.input });
    res.json(result);
  } catch (err: any) {
    res.status(500).json({ error: "Sandbox run failed", details: err.message });
  }
});

app.get("/api/product/export/:versionId", (req, res) => {
  const { versionId } = req.params;
  const versionPath = path.resolve(process.cwd(), "versions", versionId);
  if (!versionPath.startsWith(path.resolve(process.cwd(), "versions"))) {
    return res.status(403).json({ error: "Invalid versionId" });
  }
  
  if (!fs.existsSync(versionPath)) {
    return res.status(404).json({ error: "Version not found" });
  }

  // Setup Archiver
  res.attachment(`${versionId}-export.zip`);
  const archive = archiver("zip", { zlib: { level: 9 } });

  archive.on("error", (err) => {
    res.status(500).end();
  });

  archive.pipe(res);

  // Generate README
  const manifestPath = path.join(versionPath, "manifest_build.json");
  let manifestInfo = "";
  if (fs.existsSync(manifestPath)) {
    const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
    manifestInfo = `Product Type: ${manifest.productType}\nSummary: ${manifest.summary}\n`;
  }

  const readmeContent = `# ${versionId} Exported Build\n\nThis package was automatically generated by TECH_TRANSLATOR_IDE.\n\n${manifestInfo}\n## Artifacts Included\nBrowse the generated source code for implementation details.`;
  archive.append(readmeContent, { name: "README.md" });

  // Add the folder content
  archive.directory(versionPath, false);
  archive.finalize();
});

// 5. Overlay Data (Expanded)
app.get("/api/overlay", async (req, res) => {
  const registry = await RegistryManager.readRegistry(REGISTRY_PATH) || {};
  
  // Transform traces to nodes map
  const liveLogs = [
    ...(registry.events || []),
    ...(registry.translationResults?.map((t: any) => ({ type: "semantic", timestamp: t.timestamp })) || []),
    ...(registry.generatedModules?.map((m: any) => ({ type: "product_fac", timestamp: m.timestamp })) || [])
  ].sort((a: any, b: any) => new Date(a.timestamp).getTime() - new Date(b.timestamp).getTime());

  res.json({
    nodes: [
      // Input Layer
      { id: "scan", label: "Universal Scanner", type: "module", category: "input", status: "online", details: "File uploads, OCR extracts and raw text processing logic." },
      { id: "semantic", label: "Semantic Engine", type: "module", category: "input", status: "online", details: "Translates high-level layout requirements to vectors." },
      { id: "regex", label: "Regex Engine", type: "module", category: "input", status: "online", details: "Extracts and parses specific identifiers from code arrays." },
      
      // Knowledge Layer
      { id: "knowledge", label: "Knowledge Engine", type: "module", category: "knowledge", status: "online", details: "Stores and versions structures, templates and regexes." },
      
      // Validation Layer
      { id: "validation", label: "Validation Engine", type: "module", category: "validation", status: "online", details: "Rules evaluation dashboard for JSON, linting syntax, and key defense leaks." },
      
      // Dependency Layer
      { id: "dependency", label: "Dependency Engine", type: "module", category: "dependency", status: "online", details: "Identifies NPM/PIP/Cargo updates, vulnerability alerts, and conflicting packages." },
      
      // Tool/Connector Layer
      { id: "tool_mat", label: "Tool Engine", type: "module", category: "tools", status: "online", details: "Indexes SDK, databases, AI models, and MCP components." },
      { id: "connector_mat", label: "Connector Engine", type: "module", category: "connectors", status: "online", details: "Google Sheets, Slack hooks, Stripe gateways configurations state." },
      
      // Generation Layer
      { id: "product_fac", label: "Product Factory", type: "module", category: "generation", status: "online", details: "Compiles complete products (Inventory, CRM, APIs) to versioned directories." }
    ],
    edges: [
      { from: "scan", to: "semantic", channel: "Input parsing stream", active: true },
      { from: "scan", to: "regex", channel: "Lexing matching patterns", active: true },
      { from: "semantic", to: "knowledge", channel: "Vector mapping lookup", active: true },
      { from: "regex", to: "validation", channel: "Security static analysis", active: true },
      { from: "knowledge", to: "product_fac", channel: "Template/blueprint binding", active: true },
      { from: "validation", to: "product_fac", channel: "Post-compilation approval key", active: true },
      { from: "dependency", to: "validation", channel: "Lockfile security audits", active: true },
      { from: "tool_mat", to: "product_fac", channel: "API SDK bindings injection", active: true },
      { from: "connector_mat", to: "product_fac", channel: "Webhook pipelines binding", active: true }
    ],
    liveLogs
  });
});

// --- VITE MIDDLEWARE ---
async function startServer() {
  if (process.env.NODE_ENV !== "production") {
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa",
    });
    app.use(vite.middlewares);
  } else {
    const distPath = path.join(process.cwd(), "dist");
    app.use(express.static(distPath));
    app.get("*", (req, res) => {
      res.sendFile(path.join(distPath, "index.html"));
    });
  }

  app.listen(PORT, "0.0.0.0", () => {
    console.log(`TECH_TRANSLATOR_IDE Server running on http://localhost:${PORT}`);
  });
}

startServer();
