export function generate() {
  return {
    "openapi.json": "{\n  \"openapi\": \"3.0.0\",\n  \"info\": { \"title\": \"API Factory Hub\", \"version\": \"1.0.0\" },\n  \"paths\": {\n    \"/api/bridge\": {\n      \"post\": { \"description\": \"Trigger microservice connectors pipeline\" }\n    }\n  }\n}",
    "main.py": "from fastapi import FastAPI, Depends, HTTPException\nfrom pydantic import BaseModel\nimport uvicorn\n\napp = FastAPI(title='API Factory Hub', version='1.0.0')\n\nclass DataPayload(BaseModel):\n    message: str\n    source: str\n\n@app.get('/health')\ndef health_check():\n    return {'status': 'healthy', 'version': '1.0.0'}\n\n@app.post('/api/bridge')\ndef trigger_bridge(payload: DataPayload):\n    return {\n        'status': 'success',\n        'processed': f'Received {payload.message} from {payload.source}'\n    }\n\nif __name__ == '__main__':\n    uvicorn.run('main:app', host='0.0.0.0', port=8000, reload=True)\n",
    "requirements.txt": "fastapi==0.110.0\nuvicorn==0.27.1\npydantic==2.6.3\n",
    "README.md": "# API Factory\n\nRun `pip install -r requirements.txt` then `python main.py` or `uvicorn main:app --reload`.\n"
  };
}