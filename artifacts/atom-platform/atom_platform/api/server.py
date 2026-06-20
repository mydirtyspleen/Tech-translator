"""
ATOM_PLATFORM FastAPI transport layer.

Endpoints:
  POST /api/scan              — trigger a scan
  GET  /api/scan/{scan_id}   — get scan status/result
  GET  /api/graph             — get current graph state
  GET  /api/graph/nodes       — list all nodes
  GET  /api/graph/nodes/{id}  — get a single node
  GET  /api/graph/edges       — list all edges
  GET  /api/metrics           — graph metrics
  GET  /api/explain/{node_id} — explainability for a node
  GET  /api/search            — semantic search
  POST /api/export/{fmt}      — trigger export
  GET  /api/dashboard         — serve the HTML dashboard
  GET  /api/events            — event history
  GET  /api/cache/stats       — cache statistics
  GET  /api/plugins           — list loaded plugins
  WS   /ws/events             — WebSocket streaming of live events
"""

from __future__ import annotations

import asyncio
import json
import logging
import time
import uuid
from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from pydantic import BaseModel, Field

from atom_platform.api.ui import UI_HTML
from atom_platform.core.caching.cache import AtomCache
from atom_platform.core.events.bus import EventType, get_event_bus, reset_event_bus
from atom_platform.core.explainability.engine import ExplainabilityEngine
from atom_platform.core.shared.models import GraphState, ScanConfig
from atom_platform.integrations.embedding import SemanticSearchIndex, get_embedding_backend
from atom_platform.pipeline.orchestrator import AnalysisPipeline

logger = logging.getLogger("atom.api")

app = FastAPI(
    title="ATOM_PLATFORM API",
    description="AI-native semantic architecture intelligence engine",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_graph_state: Optional[GraphState] = None
_scan_results: dict[str, Any] = {}
_cache = AtomCache()
_explainer = ExplainabilityEngine()
_search_index = SemanticSearchIndex(backend=get_embedding_backend())
_ws_clients: list[WebSocket] = []


class ScanRequest(BaseModel):
    root_path: str = Field(..., description="Absolute path to the repository root")
    include_extensions: list[str] = Field(default=[".py"])
    exclude_dirs: list[str] = Field(default=[
        ".git", ".venv", "venv", "node_modules", "__pycache__", "dist", "build"
    ])
    incremental: bool = Field(default=False)
    export_formats: list[str] = Field(default=["json", "html", "dot", "markdown", "graphml"])
    output_dir: str = Field(default="./atom_output")


async def _broadcast(event_data: dict[str, Any]) -> None:
    dead: list[WebSocket] = []
    for ws in _ws_clients:
        try:
            await ws.send_json(event_data)
        except Exception:
            dead.append(ws)
    for ws in dead:
        _ws_clients.remove(ws)


@app.post("/api/scan", summary="Trigger a repository scan")
async def trigger_scan(req: ScanRequest) -> JSONResponse:
    global _graph_state
    scan_id = str(uuid.uuid4())[:8]
    _scan_results[scan_id] = {"status": "running", "started_at": time.time()}

    config = ScanConfig(
        root_path=req.root_path,
        include_extensions=req.include_extensions,
        exclude_dirs=req.exclude_dirs,
        incremental=req.incremental,
        export_formats=req.export_formats,
        output_dir=req.output_dir,
    )

    async def run_scan() -> None:
        global _graph_state
        try:
            pipeline = AnalysisPipeline(cache=_cache)
            result = pipeline.run(config)
            _graph_state = result.graph

            _index_search(result.graph)

            _scan_results[scan_id] = {
                "status": "complete",
                "scan_id": result.graph.scan_id,
                "duration_seconds": result.duration_seconds,
                "files_scanned": result.files_scanned,
                "parse_errors": result.parse_errors,
                "node_count": result.graph.node_count(),
                "edge_count": result.graph.edge_count(),
                "exports": result.graph.metrics.get("exports", {}),
                "metrics": {
                    k: v for k, v in result.graph.metrics.items()
                    if isinstance(v, (int, float, str))
                },
            }
            await _broadcast({"event": "SCAN_COMPLETE", "scan_id": scan_id, "data": _scan_results[scan_id]})
        except Exception as exc:
            logger.exception("Scan %s failed: %s", scan_id, exc)
            _scan_results[scan_id] = {"status": "error", "error": str(exc)}
            await _broadcast({"event": "SCAN_ERROR", "scan_id": scan_id, "error": str(exc)})

    asyncio.create_task(run_scan())
    return JSONResponse({"scan_id": scan_id, "status": "running"}, status_code=202)


@app.get("/api/scan/{scan_id}", summary="Get scan status/result")
async def get_scan(scan_id: str) -> dict[str, Any]:
    result = _scan_results.get(scan_id)
    if result is None:
        raise HTTPException(404, f"Scan '{scan_id}' not found")
    return result


@app.get("/api/graph", summary="Get current graph state summary")
async def get_graph() -> dict[str, Any]:
    if _graph_state is None:
        raise HTTPException(404, "No scan has been completed yet")
    return {
        "scan_id": _graph_state.scan_id,
        "scan_root": _graph_state.scan_root,
        "node_count": _graph_state.node_count(),
        "edge_count": _graph_state.edge_count(),
        "file_count": _graph_state.file_count,
        "metrics": {k: v for k, v in _graph_state.metrics.items() if isinstance(v, (int, float, str))},
    }


@app.get("/api/graph/nodes", summary="List all graph nodes")
async def list_nodes(
    role: Optional[str] = None,
    trait: Optional[str] = None,
    min_importance: float = 0.0,
    limit: int = 200,
    offset: int = 0,
) -> dict[str, Any]:
    if _graph_state is None:
        raise HTTPException(404, "No scan completed")
    nodes = list(_graph_state.nodes.values())
    if role:
        nodes = [n for n in nodes if n.semantic_role.value == role]
    if trait:
        nodes = [n for n in nodes if any(t.value == trait for t in n.traits)]
    if min_importance > 0:
        nodes = [n for n in nodes if n.importance_score >= min_importance]
    nodes.sort(key=lambda n: -n.importance_score)
    total = len(nodes)
    page = nodes[offset:offset + limit]
    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "nodes": [_serialize_node(n) for n in page],
    }


@app.get("/api/graph/nodes/{node_id}", summary="Get a single node")
async def get_node(node_id: str) -> dict[str, Any]:
    if _graph_state is None or node_id not in _graph_state.nodes:
        raise HTTPException(404, f"Node '{node_id}' not found")
    return _serialize_node(_graph_state.nodes[node_id])


@app.get("/api/graph/edges", summary="List all edges")
async def list_edges(
    relation: Optional[str] = None,
    limit: int = 500,
    offset: int = 0,
) -> dict[str, Any]:
    if _graph_state is None:
        raise HTTPException(404, "No scan completed")
    edges = _graph_state.edges
    if relation:
        edges = [e for e in edges if e.relation == relation]
    total = len(edges)
    page = edges[offset:offset + limit]
    return {
        "total": total,
        "edges": [
            {"source_id": e.source_id, "target_id": e.target_id,
             "relation": e.relation, "weight": e.weight}
            for e in page
        ],
    }


@app.get("/api/metrics", summary="Get graph metrics")
async def get_metrics() -> dict[str, Any]:
    if _graph_state is None:
        raise HTTPException(404, "No scan completed")
    return _graph_state.metrics


@app.get("/api/explain/{node_id}", summary="Get explainability report for a node")
async def explain_node(node_id: str) -> dict[str, Any]:
    if _graph_state is None or node_id not in _graph_state.nodes:
        raise HTTPException(404, f"Node '{node_id}' not found")
    node = _graph_state.nodes[node_id]
    report = _explainer.explain(node)
    return report.to_dict()


@app.get("/api/search", summary="Semantic search over indexed nodes")
async def semantic_search(q: str, top_k: int = 10) -> dict[str, Any]:
    if not q.strip():
        raise HTTPException(400, "Query must be non-empty")
    results = _search_index.search(q, top_k=top_k)
    enriched = []
    for node_id, score in results:
        entry: dict[str, Any] = {"node_id": node_id, "similarity": round(score, 4)}
        if _graph_state and node_id in _graph_state.nodes:
            n = _graph_state.nodes[node_id]
            entry["label"] = n.label
            entry["semantic_role"] = n.semantic_role.value
            entry["importance_score"] = n.importance_score
        enriched.append(entry)
    return {"query": q, "results": enriched}


@app.post("/api/export/{fmt}", summary="Trigger export for a given format")
async def export_format(fmt: str) -> dict[str, Any]:
    if _graph_state is None:
        raise HTTPException(404, "No scan completed")
    exporters = {
        "json": "atom_platform.exporters.json_exporter.JsonExporter",
        "dot": "atom_platform.exporters.dot_exporter.DotExporter",
        "graphml": "atom_platform.exporters.graphml_exporter.GraphMLExporter",
        "markdown": "atom_platform.exporters.markdown_exporter.MarkdownExporter",
        "html": "atom_platform.exporters.html_exporter.HtmlExporter",
    }
    if fmt not in exporters:
        raise HTTPException(400, f"Unsupported format '{fmt}'. Choose from: {list(exporters)}")

    import importlib
    module_path, class_name = exporters[fmt].rsplit(".", 1)
    mod = importlib.import_module(module_path)
    exporter_cls = getattr(mod, class_name)
    exporter = exporter_cls()
    import os
    output_dir = "./atom_output"
    os.makedirs(output_dir, exist_ok=True)
    path = exporter.export(_graph_state, output_dir)
    return {"format": fmt, "path": path}


@app.get("/api/dashboard", summary="Serve the interactive HTML dashboard")
async def serve_dashboard() -> HTMLResponse:
    dashboard_path = Path("./atom_output/dashboard.html")
    if not dashboard_path.exists():
        raise HTTPException(404, "Dashboard not generated yet. Run a scan with html export first.")
    return HTMLResponse(dashboard_path.read_text(encoding="utf-8"))


@app.get("/api/events", summary="Get event history")
async def get_events(event_type: Optional[str] = None, limit: int = 100) -> dict[str, Any]:
    bus = get_event_bus()
    etype = None
    if event_type:
        try:
            etype = EventType(event_type)
        except ValueError:
            raise HTTPException(400, f"Unknown event type: {event_type}")
    history = bus.history(etype)[-limit:]
    return {
        "count": len(history),
        "events": [
            {
                "event_type": e.event_type.value,
                "source": e.source,
                "timestamp": e.timestamp,
                "payload": e.payload,
            }
            for e in history
        ],
    }


@app.get("/api/cache/stats", summary="Cache statistics")
async def cache_stats() -> dict[str, Any]:
    return _cache.stats()


@app.get("/api/plugins", summary="List loaded plugins")
async def list_plugins() -> dict[str, Any]:
    from atom_platform.core.plugins.registry import PluginRegistry
    registry = PluginRegistry()
    return {"plugins": registry.list_plugins()}


@app.get("/ui", include_in_schema=False)
async def serve_ui() -> HTMLResponse:
    return HTMLResponse(UI_HTML)


@app.get("/api/healthz", summary="Health check")
async def healthz() -> dict[str, str]:
    return {"status": "ok", "platform": "ATOM_PLATFORM", "version": "1.0.0"}


@app.websocket("/ws/events")
async def websocket_events(ws: WebSocket) -> None:
    await ws.accept()
    _ws_clients.append(ws)
    logger.info("WebSocket client connected. Total: %d", len(_ws_clients))
    try:
        bus = get_event_bus()

        def on_event(event):
            asyncio.create_task(ws.send_json({
                "event_type": event.event_type.value,
                "source": event.source,
                "timestamp": event.timestamp,
                "payload": event.payload,
            }))

        bus.subscribe_all(on_event)
        while True:
            await asyncio.sleep(30)
            try:
                await ws.send_json({"event_type": "PING", "source": "server"})
            except Exception:
                break
    except WebSocketDisconnect:
        pass
    finally:
        if ws in _ws_clients:
            _ws_clients.remove(ws)
        logger.info("WebSocket client disconnected. Total: %d", len(_ws_clients))


def _serialize_node(node) -> dict[str, Any]:
    return {
        "node_id": node.node_id,
        "label": node.label,
        "kind": node.kind.value,
        "file_path": node.file_path,
        "language": node.language.value,
        "semantic_role": node.semantic_role.value,
        "traits": [t.value for t in node.traits],
        "imports": node.imports[:20],
        "classes": node.classes[:20],
        "functions": node.functions[:20],
        "line_count": node.line_count,
        "importance_score": node.importance_score,
        "risk_score": node.risk_score,
        "centrality": node.centrality,
        "instability": node.instability,
        "coupling": node.coupling,
    }


def _index_search(graph: GraphState) -> None:
    texts: dict[str, str] = {}
    for nid, node in graph.nodes.items():
        parts = [
            node.label,
            node.semantic_role.value,
            " ".join(t.value for t in node.traits),
            " ".join(node.classes[:10]),
            " ".join(node.functions[:10]),
            " ".join(node.imports[:10]),
        ]
        texts[nid] = " ".join(p for p in parts if p)
    _search_index.index_all(texts)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("atom_platform.api.server:app", host="0.0.0.0", port=8000, reload=False)
