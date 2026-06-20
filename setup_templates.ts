import fs from 'fs';
import path from 'path';

const templates = {
  inventory: {
    metadata: { name: "Inventory Escape", description: "Inventory control dashboard compilation..." },
    schema: { files: ["schema.sql", "app.py", "dashboard.html"] },
    generator: `export function generate() {
      return {
        "schema.sql": "-- Inventory Database Table Schema\\nCREATE TABLE warehouse_items (\\n  id VARCHAR(64) PRIMARY KEY,\\n  sku VARCHAR(128) UNIQUE NOT NULL,\\n  title VARCHAR(256) NOT NULL,\\n  description TEXT,\\n  quantity INT DEFAULT 0,\\n  unit_price DECIMAL(10, 2) NOT NULL,\\n  location_aisle VARCHAR(32),\\n  last_audited TIMESTAMP DEFAULT CURRENT_TIMESTAMP\\n);\\nCREATE INDEX idx_items_sku ON warehouse_items(sku);\\nCREATE INDEX idx_items_location ON warehouse_items(location_aisle);",
        "app.py": "# Inventory Escape Server Controller\\nimport sqlite3\\nfrom fastapi import FastAPI, HTTPException, status\\nfrom pydantic import BaseModel\\n\\napp = FastAPI(title=\\"Inventory Escape\\", version=\\"3.0.0\\")\\n\\nclass Item(BaseModel):\\n    id: str\\n    sku: str\\n    title: str\\n    description: str = \\"\\"\\n    quantity: int = 0\\n    unit_price: float\\n    location_aisle: str = \\"A1\\"\\n\\n@app.get(\\"/api/inventory\\")\\ndef get_inventory():\\n    return {\\"status\\": \\"ok\\", \\"items\\": []}\\n\\n@app.post(\\"/api/inventory\\", status_code=status.HTTP_201_CREATED)\\ndef add_item(item: Item):\\n    return {\\"status\\": \\"success\\", \\"message\\": \\"Product SKU added to ledger\\", \\"item\\": item}",
        "dashboard.html": "<!DOCTYPE html>\\n<html>\\n<head><title>Inventory Escape Dashboard</title></head>\\n<body>\\n  <h1>Inventory Management Ledger v3</h1>\\n  <div id=\\"stats\\">Active SKU count: 142 | Operational warehouse hubs: 3</div>\\n  <div id=\\"app\\"></div>\\n</body>\\n</html>"
      };
    }`
  },
  crm: {
    metadata: { name: "CRM Escape", description: "Customer pipelines model featuring relational sales columns..." },
    schema: { files: ["database.sql", "index.ts"] },
    generator: `export function generate() {
      return {
        "database.sql": "-- Customer Relationship Management (CRM) leads map\\nCREATE TABLE lead_pipeline (\\n  id VARCHAR(64) PRIMARY KEY,\\n  status VARCHAR(32) DEFAULT 'new',\\n  lead_name VARCHAR(128) NOT NULL,\\n  company VARCHAR(128),\\n  email VARCHAR(128) UNIQUE NOT NULL,\\n  estimated_revenue DECIMAL(15, 2) DEFAULT 0.00\\n);\\nCREATE INDEX idx_lead_status ON lead_pipeline(status);",
        "index.ts": "// Express CRM Integration Controller\\nimport express from 'express';\\nconst router = express.Router();\\n\\nrouter.get('/api/leads', (req, res) => {\\n  res.json({ pipeline: 'leads', active_deals: 12, value: 450000 });\\n});\\n\\nrouter.post('/api/leads', (req, res) => {\\n  res.json({ status: 'new_lead_created', payload: req.body });\\n});\\n\\nexport default router;"
      };
    }`
  },
  research: {
    metadata: { name: "Research Archivist", description: "Knowledge archivist workflow mapping research files..." },
    schema: { files: ["document_processor.ts", "manifest.json"] },
    generator: `export function generate() {
      return {
        "document_processor.ts": "// Document parsing metadata scanner\\nexport class DocumentProcessor {\\n  static extractEntities(text: string) {\\n    const emails = text.match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\\\\\\\.[a-zA-Z]{2,}/g) || [];\\n    const citations = text.match(/(arXiv:\\\\\\\\d{4}\\\\\\\\.\\\\\\\\d{4,5}|doi:\\\\\\\\d{2}\\\\\\\\.\\\\\\\\d{4}\\\\\\\\/[\\\\\\\\w\\\\\\\\d.]+)/gi) || [];\\n    return { emails, citations, word_count: text.split(/\\\\\\\\s+/).length };\\n  }\\n}",
        "manifest.json": "{\\n  \\"name\\": \\"Research Archivist Hub\\",\\n  \\"engines\\": [\\"pdf-ocr\\", \\"cite-extractor\\"],\\n  \\"gated\\": false\\n}"
      };
    }`
  },
  forge: {
    metadata: { name: "ForgeCloud Studio", description: "Tenant initialization model bundled with multitenancy..." },
    schema: { files: ["config.yaml", "billing.ts"] },
    generator: `export function generate() {
      return {
        "config.yaml": "# ForgeCloud Multi-tier Tenant Settings\\ndeployment:\\n  containerPort: 3000\\n  replicas: 3\\n  environment: production\\ndatabase:\\n  engine: postgresql\\n  pooling: true",
        "billing.ts": "// Stripe Subscriptions Hub\\nexport const createBillingToken = async (tenantId: string) => {\\n  return { tenantId, status: \\"active\\", stripeRef: \\"sub_1H23j4\\" };\\n};"
      };
    }`
  },
  agent: {
    metadata: { name: "Agent Platform", description: "State orchestration framework featuring persistent semantic history..." },
    schema: { files: ["agent.ts"] },
    generator: `export function generate() {
      return {
        "agent.ts": "// Autonomous Execution Shell Controller\\nexport class AgentController {\\n  private memory: string[] = [];\\n  \\n  async step(intent: string) {\\n    this.memory.push(intent);\\n    return {\\n      action: \\"load_connector\\",\\n      target: \\"github\\",\\n      prompt: \\"Synthesize changes for branch patch-3\\"\\n    };\\n  }\\n}"
      };
    }`
  },
  saas: {
    metadata: { name: "SaaS Starter", description: "Quick-start portal bundled with Stripe metrics tables, auth guards..." },
    schema: { files: ["app.tsx"] },
    generator: `export function generate() {
      return {
        "app.tsx": "// Full Stack Landing and Controls component\\nexport const SaaSStarter = () => {\\n  return (\\n    <div className='p-12 text-center'>\\n      <h1 className='text-3xl font-bold'>SaaS Dashboard Module</h1>\\n      <button className='bg-primary px-6 py-2 rounded-xl mt-4'>Manage Billing</button>\\n    </div>\\n  );\\n};"
      };
    }`
  },
  dashboard: {
    metadata: { name: "Dashboard Platform", description: "High-performance charts dashboard with reactive sizing listeners..." },
    schema: { files: ["dashboard.tsx"] },
    generator: `export function generate() {
      return {
        "dashboard.tsx": "// Analytics Recharts interface\\nimport React from 'react';\\nexport const AnalyticsDashboard = () => {\\n  return (\\n    <div>\\n      <h3>Cloud Revenue Analytics</h3>\\n      <div className='grid grid-cols-1 md:grid-cols-3 gap-4'>\\n        <div className='p-6 bg-white/5 rounded-xl'>Daily Volume: $42,400</div>\\n      </div>\\n    </div>\\n  );\\n};"
      };
    }`
  },
  api: {
    metadata: { name: "API Factory", description: "OpenAPI generation pipeline bundled with secure JWT checking..." },
    schema: { files: ["openapi.json"] },
    generator: `export function generate() {
      return {
        "openapi.json": "{\\n  \\"openapi\\": \\"3.0.0\\",\\n  \\"info\\": { \\"title\\": \\"API Factory Hub\\", \\"version\\": \\"1.0.0\\" },\\n  \\"paths\\": {\\n    \\"/api/bridge\\": {\\n      \\"post\\": { \\"description\\": \\"Trigger microservice connectors pipeline\\" }\\n    }\\n  }\\n}"
      };
    }`
  }
};

for (const [key, data] of Object.entries(templates)) {
  const dir = path.join(process.cwd(), 'templates', key);
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, 'metadata.json'), JSON.stringify(data.metadata, null, 2));
  fs.writeFileSync(path.join(dir, 'schema.json'), JSON.stringify(data.schema, null, 2));
  fs.writeFileSync(path.join(dir, 'generator.ts'), data.generator);
}

console.log("Templates generated");
