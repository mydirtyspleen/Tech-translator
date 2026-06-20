"""
ATOM_PLATFORM semantic role classifier.

Infers the semantic architecture role of each module using a multi-signal
heuristic engine. Every decision is recorded in the node's explainability trace.

Signals used:
- File path / name patterns
- Import content (e.g., fastapi → API_LAYER)
- Class base names and decorators
- Function decorator patterns
- AST structural patterns
"""

from __future__ import annotations

import logging
import re
from dataclasses import dataclass, field
from typing import Optional

from atom_platform.core.contracts.interfaces import ISemanticClassifier
from atom_platform.core.shared.models import (
    ASTMetadata,
    ExplainabilityEntry,
    GraphNode,
    SemanticRole,
)

logger = logging.getLogger("atom.semantic.classifier")


@dataclass
class ClassificationRule:
    """A single classification rule with its triggering conditions."""

    rule_id: str
    role: SemanticRole
    description: str
    confidence: float = 1.0
    heuristic: str = ""


_IMPORT_RULES: list[tuple[list[str], SemanticRole, str, str]] = [
    (["fastapi", "flask", "django.views", "starlette", "aiohttp", "sanic", "tornado.web"],
     SemanticRole.API_LAYER, "API framework import detected", "import_api_framework"),

    (["sqlalchemy", "django.db", "peewee", "tortoise", "motor", "pymongo", "redis",
      "psycopg", "asyncpg", "aiosqlite", "databases"],
     SemanticRole.DATA_MODEL, "Database/ORM import detected", "import_database_layer"),

    (["celery", "dramatiq", "rq", "arq", "apscheduler", "asyncio", "concurrent",
      "multiprocessing", "threading"],
     SemanticRole.EVENT_PROCESSOR, "Async/task framework import detected", "import_async_queue"),

    (["networkx", "neo4j", "py2neo", "igraph", "graph_tool"],
     SemanticRole.GRAPH_ENGINE, "Graph library import detected", "import_graph_lib"),

    (["pluggy", "stevedore", "importlib", "pkg_resources", "setuptools.entry_points"],
     SemanticRole.PLUGIN_SYSTEM, "Plugin management import detected", "import_plugin_system"),

    (["pytest", "unittest", "hypothesis", "faker", "factory_boy", "mock", "responses"],
     SemanticRole.TESTING, "Testing framework import detected", "import_testing_framework"),

    (["pydantic", "dataclasses", "attrs", "marshmallow", "cattrs"],
     SemanticRole.DATA_MODEL, "Data model/validation library import detected", "import_data_model"),

    (["os", "pathlib", "subprocess", "shutil", "socket", "boto3", "paramiko",
      "fabric", "ansible"],
     SemanticRole.INFRASTRUCTURE, "Infrastructure/IO library import detected", "import_infra"),

    (["click", "typer", "argparse", "docopt", "fire"],
     SemanticRole.INFRASTRUCTURE, "CLI framework import detected", "import_cli"),

    (["logging", "structlog", "loguru", "sentry_sdk", "opentelemetry"],
     SemanticRole.INFRASTRUCTURE, "Observability library import detected", "import_observability"),
]

_PATH_RULES: list[tuple[list[str], SemanticRole, str, str]] = [
    (["test_", "_test", "tests/", "/tests/", "spec_", "_spec"],
     SemanticRole.TESTING, "Test file path pattern", "path_test"),

    (["api/", "/api/", "routes/", "/routes/", "views/", "/views/", "endpoints/"],
     SemanticRole.API_LAYER, "API route path pattern", "path_api"),

    (["service", "services/", "/services/"],
     SemanticRole.SERVICE_LAYER, "Service layer path pattern", "path_service"),

    (["model", "models/", "/models/", "schema", "schemas/", "entity", "domain"],
     SemanticRole.DATA_MODEL, "Data model path pattern", "path_model"),

    (["config", "settings", "conf.py", "configuration"],
     SemanticRole.CONFIGURATION, "Configuration file path pattern", "path_config"),

    (["util", "utils/", "/utils/", "helper", "helpers/", "common/"],
     SemanticRole.UTILITY, "Utility path pattern", "path_utility"),

    (["infra", "infrastructure/", "deploy", "docker", "cloud", "aws", "gcp"],
     SemanticRole.INFRASTRUCTURE, "Infrastructure path pattern", "path_infra"),

    (["graph/", "/graph/", "graph_", "_graph"],
     SemanticRole.GRAPH_ENGINE, "Graph engine path pattern", "path_graph"),

    (["event", "events/", "/events/", "bus", "pubsub", "queue", "broker"],
     SemanticRole.EVENT_PROCESSOR, "Event system path pattern", "path_event"),

    (["plugin", "plugins/", "/plugins/", "extension", "extensions/"],
     SemanticRole.PLUGIN_SYSTEM, "Plugin system path pattern", "path_plugin"),
]

_DECORATOR_API_MARKERS = {"app.get", "app.post", "app.put", "app.delete", "app.patch",
                           "router.get", "router.post", "router.put", "router.delete",
                           "route", "endpoint", "api_view", "require_http_methods"}

_DECORATOR_ASYNC_MARKERS = {"task", "shared_task", "periodic_task", "job", "event_handler",
                             "on_event", "receiver", "signal"}


class SemanticClassifier(ISemanticClassifier):
    """
    Multi-signal semantic role classifier with full explainability trace.

    Every classification decision records which rules fired, what evidence was
    observed, and the confidence level so it can be surfaced in the UI.
    """

    def classify(self, node: GraphNode, ast: ASTMetadata) -> GraphNode:
        scores: dict[SemanticRole, float] = {}
        evidence_map: dict[SemanticRole, list[ExplainabilityEntry]] = {}

        def add_signal(
            role: SemanticRole,
            confidence: float,
            rule_id: str,
            description: str,
            evidence: list[str],
            heuristic: str,
        ) -> None:
            scores[role] = scores.get(role, 0.0) + confidence
            entry = ExplainabilityEntry(
                rule_id=rule_id,
                description=description,
                evidence=evidence,
                heuristic=heuristic,
                confidence=confidence,
            )
            evidence_map.setdefault(role, []).append(entry)

        file_path_lower = node.file_path.lower()

        for patterns, role, desc, rule_id in _PATH_RULES:
            hits = [p for p in patterns if p in file_path_lower]
            if hits:
                add_signal(role, 0.6, rule_id, desc, hits, "path_pattern_match")

        all_imports = [imp.module for imp in ast.imports]
        all_import_names = [name for imp in ast.imports for name in imp.names]
        all_import_str = " ".join(all_imports + all_import_names).lower()

        for libs, role, desc, rule_id in _IMPORT_RULES:
            hits = [lib for lib in libs if lib.lower() in all_import_str]
            if hits:
                add_signal(role, 0.9, rule_id, desc, hits, "import_presence_match")

        func_decorators = {d for f in ast.functions for d in f.decorators}
        cls_decorators = {d for c in ast.classes for d in c.decorators}
        all_decorators = func_decorators | cls_decorators | set(ast.decorators)

        api_dec_hits = [d for d in all_decorators if any(m in d for m in _DECORATOR_API_MARKERS)]
        if api_dec_hits:
            add_signal(
                SemanticRole.API_LAYER, 1.2,
                "decorator_api", "API route decorator detected",
                api_dec_hits, "decorator_pattern_match",
            )

        async_dec_hits = [d for d in all_decorators if any(m in d for m in _DECORATOR_ASYNC_MARKERS)]
        if async_dec_hits:
            add_signal(
                SemanticRole.EVENT_PROCESSOR, 0.9,
                "decorator_event", "Event/task decorator detected",
                async_dec_hits, "decorator_pattern_match",
            )

        has_async = any(f.is_async for f in ast.functions)
        if has_async:
            add_signal(
                SemanticRole.SERVICE_LAYER, 0.3,
                "async_functions", "Module contains async functions",
                ["async def detected"], "structural_signal",
            )

        abc_bases = [b for c in ast.classes for b in c.bases if "ABC" in b or "Abstract" in b]
        if abc_bases:
            add_signal(
                SemanticRole.CORE_LOGIC, 0.5,
                "abstract_classes", "Abstract base classes detected",
                abc_bases, "structural_signal",
            )

        if not scores:
            node.semantic_role = SemanticRole.UNKNOWN
            node.explainability.append(
                ExplainabilityEntry(
                    rule_id="no_match",
                    description="No classification rules matched",
                    evidence=[node.file_path],
                    heuristic="fallback",
                    confidence=0.0,
                )
            )
            return node

        best_role = max(scores, key=lambda r: scores[r])
        node.semantic_role = best_role
        node.explainability.extend(evidence_map.get(best_role, []))

        for role, entries in evidence_map.items():
            if role != best_role:
                node.explainability.extend(entries)

        logger.debug(
            "Classified %s → %s (score=%.2f)",
            node.file_path,
            best_role.value,
            scores[best_role],
        )
        return node
