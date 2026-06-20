"""
ATOM_PLATFORM pipeline orchestrator.

The orchestrator wires all subsystems together into a single, ordered
analysis pipeline executed against a ScanContext.

Pipeline stages (in order):
1. DISCOVERY     — filesystem scan, file enumeration
2. PARSING       — AST extraction per file
3. NODE_BUILD    — GraphNode construction from AST metadata
4. GRAPH_BUILD   — edge resolution, graph construction
5. SEMANTIC      — semantic role classification
6. TRAITS        — trait detection
7. SCORING       — importance and risk scoring
8. EXPLAINABILITY — reasoning trace attachment
9. EXPORT        — graph artifact generation

Every stage emits events via the EventBus and delegates plugin hooks.
"""

from __future__ import annotations

import logging
import time
from pathlib import Path
from typing import Optional

from atom_platform.core.caching.cache import AtomCache
from atom_platform.core.engine.scan_context import ScanContext
from atom_platform.core.events.bus import EventType, get_event_bus
from atom_platform.core.explainability.engine import ExplainabilityEngine
from atom_platform.core.plugins.registry import PluginRegistry
from atom_platform.core.relationships.graph_builder import GraphBuilder
from atom_platform.core.semantic.classifier import SemanticClassifier
from atom_platform.core.shared.models import (
    ASTMetadata,
    GraphNode,
    Language,
    NodeKind,
    ScanConfig,
    ScanResult,
)
from atom_platform.core.traits.detector import TraitDetector
from atom_platform.core.weights.scorer import WeightScorer
from atom_platform.scanners.filesystem import FilesystemScanner
from atom_platform.scanners.python_ast import PythonASTParser

logger = logging.getLogger("atom.pipeline")


class AnalysisPipeline:
    """
    Full ATOM_PLATFORM analysis pipeline.

    Usage:
        config = ScanConfig(root_path="/path/to/repo")
        result = AnalysisPipeline().run(config)
    """

    def __init__(
        self,
        cache: Optional[AtomCache] = None,
        plugins: Optional[PluginRegistry] = None,
        progress_callback: Optional[callable] = None,
    ) -> None:
        self._fs_scanner = FilesystemScanner()
        self._py_parser = PythonASTParser()
        self._graph_builder = GraphBuilder()
        self._semantic = SemanticClassifier()
        self._traits = TraitDetector()
        self._scorer = WeightScorer()
        self._explainability = ExplainabilityEngine()
        self._cache = cache
        self._plugins = plugins
        self._progress = progress_callback or (lambda *a, **kw: None)
        self._bus = get_event_bus()

    def run(self, config: ScanConfig) -> ScanResult:
        ctx = ScanContext(
            config=config,
            cache=self._cache or AtomCache(
                cache_dir=config.cache_dir if config.incremental else None
            ),
            plugins=self._plugins or PluginRegistry(),
        )

        self._bus.emit_simple(EventType.SCAN_STARTED, "pipeline", root=config.root_path)
        logger.info("Pipeline starting. scan_id=%s root=%s", ctx.scan_id, config.root_path)

        try:
            self._stage_discover(ctx)
            self._stage_parse(ctx)
            self._stage_build_nodes(ctx)
            self._stage_build_graph(ctx)
            self._stage_classify(ctx)
            self._stage_detect_traits(ctx)
            self._stage_score(ctx)
            self._stage_export(ctx, config)
        except Exception as exc:
            logger.exception("Pipeline fatal error: %s", exc)
            self._bus.emit_simple(
                EventType.SCAN_ERROR, "pipeline",
                error=str(exc), scan_id=ctx.scan_id,
            )
            raise

        duration = ctx.elapsed()
        result = ScanResult(
            graph=ctx.graph,
            config=config,
            duration_seconds=round(duration, 3),
            files_scanned=len(ctx.ast_metadata),
            files_skipped=len(ctx._skipped_files),
            parse_errors=len(ctx._parse_errors),
            warnings=ctx.all_warnings(),
        )
        ctx.plugins.dispatch_scan_complete(result)
        self._bus.emit_simple(
            EventType.SCAN_COMPLETED, "pipeline",
            scan_id=ctx.scan_id,
            duration=duration,
            nodes=ctx.graph.node_count(),
            edges=ctx.graph.edge_count(),
        )
        logger.info(
            "Pipeline complete. nodes=%d edges=%d errors=%d duration=%.2fs",
            ctx.graph.node_count(), ctx.graph.edge_count(),
            result.parse_errors, duration,
        )
        return result

    def _stage_discover(self, ctx: ScanContext) -> None:
        stage = ctx.begin_stage("DISCOVERY")
        discovered: list[str] = []

        for file_path in self._fs_scanner.discover_files(ctx.config):
            discovered.append(file_path)
            ctx.plugins.dispatch_file_discovered(file_path)
            stage.items_processed += 1
            self._progress("discover", file_path, stage.items_processed)

        ctx._discovered_files = discovered
        ctx.graph.file_count = len(discovered)
        stage.finish()
        logger.info("Discovery: %d files found", len(discovered))

    def _stage_parse(self, ctx: ScanContext) -> None:
        stage = ctx.begin_stage("PARSING")
        discovered = getattr(ctx, "_discovered_files", [])

        for file_path in discovered:
            lang = self._fs_scanner.detect_language(file_path)
            content_hash = ctx.cache.file_hash(file_path)

            cached = ctx.cache.get_ast(file_path, content_hash)
            if cached is not None:
                ctx.ast_metadata[file_path] = cached
                stage.items_processed += 1
                continue

            try:
                with open(file_path, encoding="utf-8", errors="replace") as f:
                    source = f.read()
            except OSError as exc:
                ctx.record_parse_error(file_path, f"Read error: {exc}")
                stage.errors.append(file_path)
                continue

            if lang == Language.PYTHON:
                ast_meta = self._py_parser.parse(file_path, source)
            else:
                ast_meta = ASTMetadata.empty(file_path, lang)

            if ast_meta.parse_errors:
                for err in ast_meta.parse_errors:
                    ctx.record_parse_error(file_path, err)

            ctx.ast_metadata[file_path] = ast_meta
            ctx.cache.set_ast(file_path, content_hash, ast_meta)
            ctx.plugins.dispatch_file_parsed(file_path, ast_meta)
            stage.items_processed += 1
            self._progress("parse", file_path, stage.items_processed)

            self._bus.emit_simple(
                EventType.FILE_PARSED, "pipeline",
                file_path=file_path,
                language=lang.value,
                classes=len(ast_meta.classes),
                functions=len(ast_meta.functions),
                imports=len(ast_meta.imports),
            )

        stage.finish()
        logger.info("Parsing: %d files parsed, %d errors", stage.items_processed, len(stage.errors))

    def _stage_build_nodes(self, ctx: ScanContext) -> None:
        stage = ctx.begin_stage("NODE_BUILD")
        nodes: dict[str, GraphNode] = {}

        for file_path, ast_meta in ctx.ast_metadata.items():
            node_id = GraphNode.make_id(file_path)
            label = Path(file_path).name
            lang = self._fs_scanner.detect_language(file_path)

            node = GraphNode(
                node_id=node_id,
                label=label,
                kind=NodeKind.MODULE,
                file_path=file_path,
                language=lang,
                imports=[imp.module for imp in ast_meta.imports],
                classes=[c.name for c in ast_meta.classes],
                functions=[f.name for f in ast_meta.functions],
                line_count=ast_meta.line_count,
            )
            nodes[node_id] = node
            ctx.plugins.dispatch_node_created(node)
            stage.items_processed += 1

        ctx._nodes = nodes
        stage.finish()
        logger.info("Node build: %d nodes created", len(nodes))

    def _stage_build_graph(self, ctx: ScanContext) -> None:
        stage = ctx.begin_stage("GRAPH_BUILD")
        nodes = getattr(ctx, "_nodes", {})
        graph_state = self._graph_builder.build(nodes, ctx.ast_metadata)
        ctx.graph.nodes = graph_state.nodes
        ctx.graph.edges = graph_state.edges
        ctx.graph.metrics.update(graph_state.metrics)
        ctx.plugins.dispatch_graph_built(ctx.graph)
        stage.items_processed = ctx.graph.node_count()
        stage.finish()
        self._bus.emit_simple(
            EventType.GRAPH_UPDATED, "pipeline",
            nodes=ctx.graph.node_count(),
            edges=ctx.graph.edge_count(),
        )
        logger.info("Graph built: %d nodes, %d edges", ctx.graph.node_count(), ctx.graph.edge_count())

    def _stage_classify(self, ctx: ScanContext) -> None:
        stage = ctx.begin_stage("SEMANTIC")
        for node_id, node in ctx.graph.nodes.items():
            ast_meta = ctx.ast_metadata.get(node.file_path, ASTMetadata.empty(node.file_path, node.language))
            self._semantic.classify(node, ast_meta)
            node = ctx.plugins.augment_node(node, ast_meta)
            ctx.graph.nodes[node_id] = node
            stage.items_processed += 1
            self._bus.emit_simple(
                EventType.SEMANTIC_CLASSIFIED, "pipeline",
                node_id=node_id,
                role=node.semantic_role.value,
            )
        stage.finish()
        logger.info("Semantic classification: %d nodes classified", stage.items_processed)

    def _stage_detect_traits(self, ctx: ScanContext) -> None:
        stage = ctx.begin_stage("TRAITS")
        for node_id, node in ctx.graph.nodes.items():
            ast_meta = ctx.ast_metadata.get(node.file_path, ASTMetadata.empty(node.file_path, node.language))
            self._traits.detect(node, ast_meta)
            stage.items_processed += 1
            if node.traits:
                self._bus.emit_simple(
                    EventType.TRAIT_ASSIGNED, "pipeline",
                    node_id=node_id,
                    traits=[t.value for t in node.traits],
                )
        stage.finish()
        logger.info("Trait detection: %d nodes processed", stage.items_processed)

    def _stage_score(self, ctx: ScanContext) -> None:
        stage = ctx.begin_stage("SCORING")
        self._scorer.score_all(ctx.graph)
        stage.items_processed = ctx.graph.node_count()
        stage.finish()
        logger.info("Scoring complete")

    def _stage_export(self, ctx: ScanContext, config: ScanConfig) -> None:
        from atom_platform.exporters.json_exporter import JsonExporter
        from atom_platform.exporters.dot_exporter import DotExporter
        from atom_platform.exporters.graphml_exporter import GraphMLExporter
        from atom_platform.exporters.markdown_exporter import MarkdownExporter
        from atom_platform.exporters.html_exporter import HtmlExporter

        stage = ctx.begin_stage("EXPORT")
        import os
        os.makedirs(config.output_dir, exist_ok=True)

        exporters = {
            "json": JsonExporter(),
            "dot": DotExporter(),
            "graphml": GraphMLExporter(),
            "markdown": MarkdownExporter(),
            "html": HtmlExporter(),
        }
        exports: dict[str, str] = {}
        for fmt in config.export_formats:
            exporter = exporters.get(fmt)
            if exporter is None:
                continue
            try:
                out_path = exporter.export(ctx.graph, config.output_dir)
                exports[fmt] = out_path
                self._bus.emit_simple(
                    EventType.EXPORT_GENERATED, "pipeline",
                    format=fmt, path=out_path,
                )
                logger.info("Exported %s → %s", fmt, out_path)
            except Exception as exc:
                logger.error("Export failed for format '%s': %s", fmt, exc)
                stage.errors.append(f"{fmt}: {exc}")

        ctx.graph.metrics["exports"] = exports
        stage.items_processed = len(exports)
        stage.finish()
