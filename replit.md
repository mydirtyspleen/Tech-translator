# ATOM_PLATFORM

AI-native semantic architecture intelligence engine that scans Python codebases, builds dependency graphs, classifies architectural roles, detects traits, and produces explainable reports.

## Run & Operate

### ATOM_PLATFORM (Python — main deliverable)
```bash
cd artifacts/atom-platform

# Install
python3 -m pip install -e .

# Run the interactive demo (builds a sample repo, full pipeline, rich output)
python3 demo/run_demo.py

# Scan a repository
atom scan /path/to/repo --export json html dot markdown graphml

# Explain top nodes from scan output
atom explain ./atom_output --top 5

# Start API server (FastAPI + WebSocket)
atom serve --host 0.0.0.0 --port 8000

# Watch mode (incremental rescans on file change)
atom watch /path/to/repo --debounce 1.5

# Run all tests
python3 -m pytest tests/ -v

# Make targets
make demo          # run_demo.py
make scan-self     # scan this project
make run-api       # uvicorn dev server
make test          # pytest
make docker-up     # docker-compose build + run
```

### Node.js API Server (existing artifact)
- `pnpm --filter @workspace/api-server run dev` — run the API server (port 5000)
- `pnpm run typecheck` — full typecheck across all packages
- `pnpm run build` — typecheck + build all packages
- `pnpm --filter @workspace/api-spec run codegen` — regenerate API hooks and Zod schemas from the OpenAPI spec
- `pnpm --filter @workspace/db run push` — push DB schema changes (dev only)
- Required env: `DATABASE_URL` — Postgres connection string

## Stack

### ATOM_PLATFORM
- Python 3.12, FastAPI, Pydantic v2, NetworkX, Rich, Click, Watchdog
- 8-stage analysis pipeline: DISCOVERY → PARSING → NODE_BUILD → GRAPH_BUILD → SEMANTIC → TRAITS → SCORING → EXPORT
- Exporters: JSON, DOT, GraphML, Markdown, Cytoscape.js HTML dashboard
- AI embedding backend: mock (deterministic) + `IEmbeddingBackend` interface for real models
- Full test suite: 82 tests, 100% pass rate

### Node.js layer
- pnpm workspaces, Node.js 24, TypeScript 5.9
- API: Express 5
- DB: PostgreSQL + Drizzle ORM
- Validation: Zod (`zod/v4`), `drizzle-zod`
- API codegen: Orval (from OpenAPI spec)
- Build: esbuild (CJS bundle)

## Where things live

```
artifacts/atom-platform/
├── atom_platform/
│   ├── core/              # Models, events, caching, plugins, graph, semantic, traits, explainability, weights
│   ├── pipeline/          # 8-stage orchestrator
│   ├── scanners/          # Filesystem scanner + Python AST parser
│   ├── exporters/         # JSON / DOT / GraphML / Markdown / HTML
│   ├── integrations/      # Embedding backend (mock + IEmbeddingBackend)
│   ├── watch/             # Watchdog-based incremental rescan
│   ├── api/               # FastAPI transport + WebSocket
│   └── cli/               # Rich CLI (scan/explain/watch/serve/metrics)
├── tests/                 # 82 unit + integration tests
├── demo/run_demo.py       # Interactive demo with sample microservice repo
├── docs/                  # architecture.md, plugins.md, api.md
├── schemas/               # graph_schema.json (JSON Schema for export format)
├── Makefile
├── Dockerfile
└── docker-compose.yml
```

Source-of-truth files:
- Data models: `atom_platform/core/shared/models.py`
- Pipeline: `atom_platform/pipeline/orchestrator.py`
- API routes: `atom_platform/api/server.py`
- CLI: `atom_platform/cli/main.py`

## Architecture decisions

1. **One ScanContext per pipeline run** — all 8 stages share a single context object; no global mutable state.
2. **Event-driven internal communication** — subsystems emit typed events via `EventBus`; plugins observe without coupling.
3. **Contract-first design** — all pluggable components implement abstract interfaces (`IScanner`, `IParser`, `IPlugin`, `IEmbeddingBackend`).
4. **Explainability is non-optional** — every classification decision records `rule_id`, `evidence`, `heuristic`, `confidence` as `ExplainabilityEntry` objects on the node.
5. **Mock-first AI** — embedding backend ships as a deterministic mock; hot-swappable for Sentence-Transformers or OpenAI via `set_embedding_backend()`.

## Product

ATOM_PLATFORM gives engineering teams an automatic, always-up-to-date architecture map of any Python codebase:
- Which modules are API boundaries vs. services vs. data models vs. infrastructure
- Which files carry the most architectural risk (high instability + coupling)
- Which nodes are the highest-leverage points in the dependency graph (PageRank + betweenness)
- Full reasoning traces for every classification decision — no black-box scores
- Exportable to JSON, Graphviz DOT, GraphML, Markdown, and a self-contained Cytoscape.js HTML dashboard
- Live event streaming via WebSocket for CI/CD integration
- Watch mode for real-time incremental rescans during development

## User preferences

_Populate as you build — explicit user instructions worth remembering across sessions._

## Gotchas

- The `PageRank computation failed: No module named 'numpy'` warning is harmless — PageRank falls back to uniform scores; install `numpy` via `pip install numpy` to enable it.
- `make build` inside atom-platform requires `PORT` and `BASE_PATH` env vars (pnpm artifact convention) — use `make test` or `python3 -m pytest tests/` directly.
- When running `atom scan` on the workspace root, exclude `artifacts/atom-platform/.atom_cache` from scans to avoid cache pickle files being parsed as Python.

## Pointers

- See the `pnpm-workspace` skill for workspace structure, TypeScript setup, and package details
- See `artifacts/atom-platform/docs/architecture.md` for full pipeline, model, and API documentation
- See `artifacts/atom-platform/docs/plugins.md` for plugin authoring guide
