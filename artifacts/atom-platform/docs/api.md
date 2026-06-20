# ATOM_PLATFORM API Reference

## Starting the Server

```bash
atom serve --host 0.0.0.0 --port 8000
# or
uvicorn atom_platform.api.server:app --host 0.0.0.0 --port 8000 --reload
```

Interactive docs at: `http://localhost:8000/api/docs`

---

## POST /api/scan

Trigger a repository scan. Returns immediately with a `scan_id`; result is async.

**Request body:**
```json
{
  "root_path": "/path/to/repo",
  "include_extensions": [".py"],
  "exclude_dirs": [".git", "venv", "__pycache__"],
  "incremental": false,
  "export_formats": ["json", "html", "dot", "markdown", "graphml"],
  "output_dir": "./atom_output"
}
```

**Response (202):**
```json
{ "scan_id": "a1b2c3d4", "status": "running" }
```

---

## GET /api/scan/{scan_id}

Poll for scan status/result.

**Response (complete):**
```json
{
  "status": "complete",
  "node_count": 42,
  "edge_count": 87,
  "duration_seconds": 1.23,
  "files_scanned": 38,
  "parse_errors": 0,
  "metrics": { "density": 0.0412, "avg_importance": 0.5 },
  "exports": { "json": "./atom_output/graph.json", "html": "./atom_output/dashboard.html" }
}
```

---

## GET /api/graph/nodes

List nodes with optional filtering.

**Query params:**
- `role` — filter by SemanticRole value (e.g., `API_LAYER`)
- `trait` — filter by Trait value (e.g., `ASYNC`)
- `min_importance` — minimum importance score
- `limit` / `offset` — pagination

---

## GET /api/explain/{node_id}

Full explainability report for a node.

**Response includes:**
- `semantic_role` + classification trace (which rules fired, evidence, heuristic)
- `traits` + trait trace
- `importance` / `risk` scores with contributing factors
- `graph_position` (centrality, instability, coupling)
- `summary_markdown` — prerendered Markdown report

---

## WS /ws/events

WebSocket stream of live pipeline events.

Connect and receive JSON events as they fire:
```json
{
  "event_type": "FILE_PARSED",
  "source": "pipeline",
  "timestamp": 1718000000.0,
  "payload": { "file_path": "/repo/api.py", "language": "python", "classes": 2 }
}
```

PING frames are sent every 30 seconds for keepalive.
