# ATOM_PLATFORM — Architecture Document

## Overview

ATOM_PLATFORM is an AI-native semantic architecture intelligence engine that scans source code repositories, extracts AST structure, builds dependency graphs, and produces explainable architecture reports.

The system resembles the early architectural foundation of Sourcegraph, SonarQube, CodeScene, and Semgrep — designed to serve as an enterprise-grade static analysis and architecture observability platform.

---

## System Architecture

```
ATOM_PLATFORM/
├── atom_platform/
│   ├── core/
│   │   ├── engine/          # ScanContext — shared pipeline state envelope
│   │   ├── contracts/       # Abstract interfaces (IScanner, IParser, IPlugin, etc.)
│   │   ├── shared/          # Core data models (GraphNode, GraphState, ScanConfig, etc.)
│   │   ├── events/          # Internal event bus with typed events
│   │   ├── caching/         # LRU + disk cache layers
│   │   ├── plugins/         # Plugin registry and lifecycle manager
│   │   ├── relationships/   # Graph builder (NetworkX) + metrics computation
│   │   ├── semantic/        # Multi-signal semantic role classifier
│   │   ├── traits/          # Architectural trait detector
│   │   ├── explainability/  # Reasoning trace engine
│   │   ├── weights/         # Importance + risk scorer
│   │   └── visualization/   # (reserved for future render backends)
│   ├── pipeline/            # Full analysis pipeline orchestrator
│   ├── scanners/            # Filesystem scanner + Python AST parser
│   ├── exporters/           # JSON / DOT / GraphML / Markdown / HTML exporters
│   ├── integrations/        # AI embedding backend (mock + interface)
│   ├── watch/               # Watchdog-based incremental rescan engine
│   ├── api/                 # FastAPI transport layer with WebSocket streaming
│   └── cli/                 # Rich-powered CLI (scan / explain / watch / serve)
├── tests/                   # Full unit + integration test suite
├── demo/                    # Interactive demo with sample repository
├── docs/                    # Architecture and API documentation
├── Makefile
├── Dockerfile
└── docker-compose.yml
```

---

## Pipeline Execution Order

```
DISCOVERY
    ↓ FilesystemScanner.discover_files()
PARSING
    ↓ PythonASTParser.parse() → ASTMetadata (imports, classes, functions, etc.)
NODE_BUILD
    ↓ One GraphNode per source file
GRAPH_BUILD
    ↓ GraphBuilder.build() → import/inheritance/call edges via NetworkX
    ↓ PageRank, betweenness centrality, instability, coupling computed
SEMANTIC
    ↓ SemanticClassifier.classify() → SemanticRole assigned with evidence
TRAITS
    ↓ TraitDetector.detect() → Trait set assigned with evidence
SCORING
    ↓ WeightScorer.score_all() → importance + risk scores normalized [0,1]
EXPLAINABILITY
    ↓ ExplainabilityEngine.explain() → full reasoning trace per node
EXPORT
    ↓ JSON / DOT / GraphML / Markdown / HTML dashboard generated
```

---

## Key Data Models

### GraphNode
The primary unit of the architecture graph. Represents one source file (module-level).

| Field | Type | Description |
|-------|------|-------------|
| `node_id` | str | MD5 of file path |
| `semantic_role` | SemanticRole | Classified role |
| `traits` | list[Trait] | Detected architectural traits |
| `importance_score` | float | Normalized [0,1] — graph centrality + size |
| `risk_score` | float | Normalized [0,1] — instability + coupling |
| `centrality` | float | Composite graph centrality |
| `instability` | float | Robert C. Martin instability metric |
| `coupling` | float | Normalized degree coupling |
| `explainability` | list[ExplainabilityEntry] | Full reasoning trace |

### SemanticRole
```
API_LAYER | SERVICE_LAYER | CORE_LOGIC | INFRASTRUCTURE |
CONFIGURATION | TESTING | DATA_MODEL | UTILITY |
GRAPH_ENGINE | EVENT_PROCESSOR | PLUGIN_SYSTEM | UNKNOWN
```

### Trait
```
HTTP_EXPOSED | ASYNC | STATEFUL | IO_HEAVY | GRAPH_CAPABLE |
STRONGLY_TYPED | EVENT_DRIVEN | PLUGIN_COMPATIBLE |
AI_INTEGRATED | CACHE_AWARE | PARALLELIZED
```

---

## Semantic Classification

The `SemanticClassifier` uses a multi-signal heuristic engine:

1. **Path patterns** — `tests/`, `api/`, `models/`, `config.py`, etc.
2. **Import analysis** — `fastapi` → API_LAYER, `networkx` → GRAPH_ENGINE, etc.
3. **Decorator patterns** — `@app.get`, `@task`, `@hookimpl`, etc.
4. **Structural signals** — abstract base classes, async functions

Every classification decision records:
- `rule_id` — which rule fired
- `evidence` — what triggered it
- `heuristic` — the matching strategy
- `confidence` — rule strength

---

## Graph Metrics

Computed via NetworkX on a directed graph:

| Metric | Formula |
|--------|---------|
| PageRank | `nx.pagerank(G, alpha=0.85)` |
| Betweenness | `nx.betweenness_centrality(G)` |
| Instability | `efferent / (afferent + efferent)` (R.C. Martin) |
| Coupling | `(in_degree + out_degree) / (N-1)` |
| Density | `nx.density(G)` |

---

## Event System

All major pipeline operations emit typed events via `EventBus`:

```python
from atom_platform.core.events.bus import EventType, get_event_bus

bus = get_event_bus()
bus.subscribe(EventType.FILE_PARSED, lambda e: print(e.payload))
```

Available events: `NODE_DISCOVERED`, `FILE_PARSED`, `IMPORT_DETECTED`, `TRAIT_ASSIGNED`, `SEMANTIC_CLASSIFIED`, `GRAPH_UPDATED`, `GRAPH_BUILT`, `EXPORT_GENERATED`, `SCAN_STARTED`, `SCAN_COMPLETED`, `SCAN_ERROR`, `WATCH_TRIGGERED`, `PLUGIN_LOADED`, `CACHE_HIT`, `CACHE_MISS`, `METRIC_COMPUTED`

---

## Plugin System

Implement `IPlugin` from `atom_platform.core.contracts.interfaces`:

```python
from atom_platform.core.contracts.interfaces import IPlugin
from atom_platform.core.shared.models import GraphNode, ASTMetadata

class MyPlugin(IPlugin):
    @property
    def name(self): return "my_plugin"

    @property
    def version(self): return "1.0.0"

    def augment_node(self, node: GraphNode, ast: ASTMetadata) -> GraphNode:
        node.metadata["custom"] = "value"
        return node
```

Load plugins from a directory:
```python
registry.load_from_directory("./my_plugins/")
```

---

## AI Embedding Architecture

The `IEmbeddingBackend` interface at `atom_platform.core.contracts.interfaces` is designed for clean injection of real embedding backends:

```python
from atom_platform.integrations.embedding import set_embedding_backend

class SentenceTransformerBackend(IEmbeddingBackend):
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self._model = SentenceTransformer("all-MiniLM-L6-v2")

    def embed_text(self, text: str) -> list[float]:
        return self._model.encode(text).tolist()

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [v.tolist() for v in self._model.encode(texts)]

    def similarity(self, a, b) -> float:
        import numpy as np
        return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

set_embedding_backend(SentenceTransformerBackend())
```

---

## API Reference

Base URL: `http://localhost:8000`

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/scan` | Trigger a repository scan |
| GET | `/api/scan/{id}` | Get scan status |
| GET | `/api/graph` | Graph summary |
| GET | `/api/graph/nodes` | List nodes (filterable) |
| GET | `/api/graph/nodes/{id}` | Single node |
| GET | `/api/graph/edges` | List edges |
| GET | `/api/metrics` | Graph metrics |
| GET | `/api/explain/{id}` | Node explainability |
| GET | `/api/search?q=...` | Semantic search |
| POST | `/api/export/{fmt}` | Trigger export |
| GET | `/api/dashboard` | HTML dashboard |
| GET | `/api/events` | Event history |
| WS | `/ws/events` | Live event stream |
| GET | `/api/healthz` | Health check |
| GET | `/api/docs` | Swagger UI |

---

## CLI Reference

```bash
# Scan a repository
atom scan /path/to/repo --export json html dot markdown graphml

# Explain top nodes from scan output
atom explain ./atom_output --top 5 --sort-by importance

# Show metrics from scan output
atom metrics ./atom_output

# Start watch mode
atom watch /path/to/repo --debounce 1.5

# Start the API server
atom serve --host 0.0.0.0 --port 8000

# Scan this project itself
make scan-self
```

---

## Architecture Decisions

1. **One ScanContext per pipeline run** — all subsystems share a single context object, ensuring a coherent view of state without global variables.

2. **Event-driven internal communication** — subsystems don't call each other directly; they emit events via the `EventBus`, enabling plugins to observe every operation.

3. **Contract-first design** — all pluggable components implement abstract interfaces (`IScanner`, `IParser`, `IPlugin`, `IEmbeddingBackend`), enabling clean substitution without touching calling code.

4. **Explainability is non-optional** — every classification and trait decision records evidence as structured `ExplainabilityEntry` objects attached to the node, not as opaque scores.

5. **Mock-first AI architecture** — the embedding backend ships as a deterministic mock that can be hot-swapped for real models (Sentence-Transformers, OpenAI) via `set_embedding_backend()` without any call-site changes.
