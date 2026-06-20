"""
ATOM_PLATFORM trait detection engine.

Detects architectural and behavioral traits for each graph node.
Each trait assignment records the triggering evidence in the explainability trace.

Traits:
- HTTP_EXPOSED      — exposes HTTP endpoints
- ASYNC             — uses async/await patterns
- STATEFUL          — maintains mutable state
- IO_HEAVY          — heavy filesystem, network, or DB I/O
- GRAPH_CAPABLE     — works with graph data structures
- STRONGLY_TYPED    — uses type annotations extensively
- EVENT_DRIVEN      — emits or consumes events
- PLUGIN_COMPATIBLE — implements plugin contracts
- AI_INTEGRATED     — uses AI/ML libraries
- CACHE_AWARE       — uses caching patterns
- PARALLELIZED      — uses multiprocessing or threading
"""

from __future__ import annotations

import logging
from typing import Optional

from atom_platform.core.contracts.interfaces import ITraitDetector
from atom_platform.core.shared.models import (
    ASTMetadata,
    ExplainabilityEntry,
    GraphNode,
    Trait,
)

logger = logging.getLogger("atom.traits.detector")


_TRAIT_IMPORT_SIGNALS: list[tuple[Trait, list[str], str, str]] = [
    (Trait.HTTP_EXPOSED,
     ["fastapi", "flask", "django", "starlette", "aiohttp", "sanic", "tornado", "uvicorn", "gunicorn"],
     "HTTP framework import", "import_http_framework"),

    (Trait.IO_HEAVY,
     ["aiofiles", "boto3", "s3fs", "fsspec", "paramiko", "ftplib", "smtplib",
      "requests", "httpx", "aiohttp", "urllib", "socket", "asyncpg", "psycopg",
      "pymongo", "redis", "elasticsearch"],
     "I/O library import", "import_io_heavy"),

    (Trait.GRAPH_CAPABLE,
     ["networkx", "neo4j", "py2neo", "igraph", "graph_tool", "pyvis", "d3"],
     "Graph library import", "import_graph_lib"),

    (Trait.EVENT_DRIVEN,
     ["celery", "dramatiq", "rq", "kafka", "pika", "aio_pika", "nats", "redis",
      "asyncio.Queue", "asyncio.Event", "pubsub", "blinker", "pyee"],
     "Event/message system import", "import_event_system"),

    (Trait.PLUGIN_COMPATIBLE,
     ["pluggy", "stevedore", "importlib", "pkg_resources", "entry_points", "abc"],
     "Plugin framework import", "import_plugin_framework"),

    (Trait.AI_INTEGRATED,
     ["openai", "anthropic", "transformers", "torch", "tensorflow", "sklearn",
      "sentence_transformers", "langchain", "llama_index", "numpy", "scipy"],
     "AI/ML library import", "import_ai_ml"),

    (Trait.CACHE_AWARE,
     ["redis", "memcache", "diskcache", "cachetools", "functools.lru_cache",
      "aiocache", "dogpile", "joblib"],
     "Caching library import", "import_cache"),

    (Trait.PARALLELIZED,
     ["multiprocessing", "concurrent.futures", "threading", "asyncio",
      "joblib", "dask", "ray", "celery"],
     "Parallelism library import", "import_parallel"),
]

_HTTP_DECORATOR_PATTERNS = {
    "get", "post", "put", "patch", "delete", "head", "options",
    "route", "endpoint", "api_view", "websocket",
}

_CACHE_DECORATOR_PATTERNS = {"lru_cache", "cache", "cached", "cache_page", "ttl_cache"}

_EVENT_DECORATOR_PATTERNS = {"task", "shared_task", "periodic_task", "on_event",
                              "receiver", "signal", "event_handler", "subscribe"}

_PLUGIN_DECORATOR_PATTERNS = {"hookimpl", "hookspec", "register", "plugin"}


class TraitDetector(ITraitDetector):
    """
    Full multi-signal trait detector with explainability.

    Detection strategy:
    1. Import analysis (libraries used)
    2. Decorator analysis (route/cache/event decorators)
    3. Structural signals (async functions, type annotations, etc.)
    4. Naming conventions
    """

    def detect(self, node: GraphNode, ast: ASTMetadata) -> GraphNode:
        detected: dict[Trait, list[ExplainabilityEntry]] = {}

        def mark(trait: Trait, rule_id: str, desc: str, evidence: list[str], heuristic: str) -> None:
            entry = ExplainabilityEntry(
                rule_id=rule_id,
                description=desc,
                evidence=evidence,
                heuristic=heuristic,
                confidence=1.0,
            )
            detected.setdefault(trait, []).append(entry)

        all_imports = {imp.module.lower() for imp in ast.imports}
        all_import_names = {name.lower() for imp in ast.imports for name in imp.names}
        all_import_str = all_imports | all_import_names

        for trait, libs, desc, rule_id in _TRAIT_IMPORT_SIGNALS:
            hits = [lib for lib in libs if any(lib.lower() in s for s in all_import_str)]
            if hits:
                mark(trait, rule_id, desc, hits, "import_presence")

        all_func_decorators = {d.lower() for f in ast.functions for d in f.decorators}
        all_cls_decorators = {d.lower() for c in ast.classes for d in c.decorators}
        all_decorators = all_func_decorators | all_cls_decorators

        http_dec_hits = [d for d in all_decorators if any(p in d for p in _HTTP_DECORATOR_PATTERNS)]
        if http_dec_hits:
            mark(Trait.HTTP_EXPOSED, "decorator_http", "HTTP route decorator found",
                 http_dec_hits[:5], "decorator_pattern")

        cache_dec_hits = [d for d in all_decorators if any(p in d for p in _CACHE_DECORATOR_PATTERNS)]
        if cache_dec_hits:
            mark(Trait.CACHE_AWARE, "decorator_cache", "Cache decorator found",
                 cache_dec_hits[:5], "decorator_pattern")

        event_dec_hits = [d for d in all_decorators if any(p in d for p in _EVENT_DECORATOR_PATTERNS)]
        if event_dec_hits:
            mark(Trait.EVENT_DRIVEN, "decorator_event", "Event/task decorator found",
                 event_dec_hits[:5], "decorator_pattern")

        plugin_dec_hits = [d for d in all_decorators if any(p in d for p in _PLUGIN_DECORATOR_PATTERNS)]
        if plugin_dec_hits:
            mark(Trait.PLUGIN_COMPATIBLE, "decorator_plugin", "Plugin hook decorator found",
                 plugin_dec_hits[:5], "decorator_pattern")

        async_funcs = [f.name for f in ast.functions if f.is_async]
        if len(async_funcs) >= 1:
            mark(Trait.ASYNC, "async_functions", f"{len(async_funcs)} async function(s) detected",
                 async_funcs[:5], "structural_async")

        annotated_funcs = [f for f in ast.functions if f.return_annotation]
        all_funcs = ast.functions
        if all_funcs:
            annotation_ratio = len(annotated_funcs) / len(all_funcs)
            if annotation_ratio >= 0.5:
                mark(Trait.STRONGLY_TYPED, "return_annotations",
                     f"{len(annotated_funcs)}/{len(all_funcs)} functions have return annotations",
                     [f.name for f in annotated_funcs[:5]], "structural_typing")

        class_attrs: list[str] = []
        for cls in ast.classes:
            class_attrs.extend(cls.attributes)
            if any(a in {"_state", "_data", "_cache", "_store", "_registry",
                         "_sessions", "_connections"} for a in cls.attributes):
                mark(Trait.STATEFUL, "stateful_attributes",
                     "Class contains stateful attribute names",
                     [a for a in cls.attributes if a.startswith("_")][:5],
                     "structural_state")

        for node_trait, entries in detected.items():
            if node_trait not in node.traits:
                node.traits.append(node_trait)
            for entry in entries:
                entry.rule_id = f"trait::{node_trait.value}::{entry.rule_id}"
                node.explainability.append(entry)

        logger.debug(
            "Traits for %s: %s",
            node.file_path,
            [t.value for t in node.traits],
        )
        return node
