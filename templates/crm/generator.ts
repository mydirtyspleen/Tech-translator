export function generate() {
  return {
    "database.sql": "-- Customer Relationship Management (CRM) leads map\nCREATE TABLE lead_pipeline (\n  id VARCHAR(64) PRIMARY KEY,\n  status VARCHAR(32) DEFAULT 'new',\n  lead_name VARCHAR(128) NOT NULL,\n  company VARCHAR(128),\n  email VARCHAR(128) UNIQUE NOT NULL,\n  estimated_revenue DECIMAL(15, 2) DEFAULT 0.00\n);\nCREATE INDEX idx_lead_status ON lead_pipeline(status);",
    "index.ts": "// Express CRM Integration Controller\nimport express from 'express';\n\nconst app = express();\napp.use(express.json());\n\napp.get('/api/leads', (req, res) => {\n  res.json({ pipeline: 'leads', active_deals: 12, value: 450000 });\n});\n\napp.post('/api/leads', (req, res) => {\n  res.json({ status: 'new_lead_created', payload: req.body });\n});\n\napp.listen(3000, '0.0.0.0', () => {\n  console.log('CRM active on port 3000');\n});\n",
    "package.json": "{\n  \"name\": \"crm-escape\",\n  \"version\": \"1.0.0\",\n  \"scripts\": {\n    \"start\": \"tsx index.ts\"\n  },\n  \"dependencies\": {\n    \"express\": \"^4.21.2\"\n  },\n  \"devDependencies\": {\n    \"tsx\": \"^4.7.1\",\n    \"@types/express\": \"^4.17.21\"\n  }\n}\n"
  };
}