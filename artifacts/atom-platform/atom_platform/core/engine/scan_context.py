"""
ATOM_PLATFORM ScanContext — the shared state envelope passed through the entire pipeline.

Every pipeline stage reads from and writes to a single ScanContext instance,
ensuring the system behaves as ONE CONTINUOUS INTELLIGENCE PIPELINE.
"""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from atom_platform.core.caching.cache import AtomCache
from atom_platform.core.events.bus import EventBus, get_event_bus
from atom_platform.core.plugins.registry import PluginRegistry
from atom_platform.core.shared.models import (
    ASTMetadata,
    GraphState,
    ScanConfig,
)


@dataclass
class PipelineStageResult:
    """Records the outcome of a single pipeline stage execution."""

    stage_name: str
    started_at: float
    finished_at: float = 0.0
    items_processed: int = 0
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def duration(self) -> float:
        return self.finished_at - self.started_at

    def finish(self) -> None:
        self.finished_at = time.time()


class ScanContext:
    """
    Central shared context envelope for one scan lifecycle.

    Contains:
    - ScanConfig
    - Raw AST metadata per file
    - Accumulated GraphState
    - EventBus reference
    - AtomCache reference
    - PluginRegistry reference
    - Pipeline execution trace
    - Error telemetry
    """

    def __init__(
        self,
        config: ScanConfig,
        cache: Optional[AtomCache] = None,
        plugins: Optional[PluginRegistry] = None,
        bus: Optional[EventBus] = None,
    ) -> None:
        self.scan_id: str = str(uuid.uuid4())[:8]
        self.config = config
        self.started_at: float = time.time()

        self.bus: EventBus = bus or get_event_bus()
        self.cache: AtomCache = cache or AtomCache(
            cache_dir=config.cache_dir if config.incremental else None
        )
        self.plugins: PluginRegistry = plugins or PluginRegistry()

        self.ast_metadata: dict[str, ASTMetadata] = {}
        self.graph: GraphState = GraphState(
            scan_root=config.root_path,
            scan_id=self.scan_id,
        )

        self._stage_results: list[PipelineStageResult] = []
        self._parse_errors: dict[str, str] = {}
        self._skipped_files: list[str] = []
        self._warnings: list[str] = []

    def record_parse_error(self, file_path: str, error: str) -> None:
        self._parse_errors[file_path] = error
        self.graph.error_count += 1

    def record_skip(self, file_path: str, reason: str) -> None:
        self._skipped_files.append(file_path)
        self._warnings.append(f"Skipped {file_path}: {reason}")

    def warn(self, message: str) -> None:
        self._warnings.append(message)

    def begin_stage(self, stage_name: str) -> PipelineStageResult:
        result = PipelineStageResult(stage_name=stage_name, started_at=time.time())
        self._stage_results.append(result)
        return result

    def elapsed(self) -> float:
        return time.time() - self.started_at

    def summary(self) -> dict[str, Any]:
        return {
            "scan_id": self.scan_id,
            "root": self.config.root_path,
            "elapsed_seconds": round(self.elapsed(), 3),
            "files_parsed": len(self.ast_metadata),
            "files_skipped": len(self._skipped_files),
            "parse_errors": len(self._parse_errors),
            "graph_nodes": self.graph.node_count(),
            "graph_edges": self.graph.edge_count(),
            "warnings": len(self._warnings),
            "stages": [
                {
                    "name": s.stage_name,
                    "duration_ms": round(s.duration * 1000, 1),
                    "items": s.items_processed,
                    "errors": len(s.errors),
                }
                for s in self._stage_results
            ],
        }

    def all_errors(self) -> dict[str, str]:
        return dict(self._parse_errors)

    def all_warnings(self) -> list[str]:
        return list(self._warnings)

    def root_path(self) -> Path:
        return Path(self.config.root_path)
