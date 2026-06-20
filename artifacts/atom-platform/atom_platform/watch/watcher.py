"""
ATOM_PLATFORM filesystem watch mode.

Implements real-time repository monitoring using watchdog.
Supports:
- Incremental rescans on file change
- Debounce handling (configurable)
- Graph regeneration
- Event emission on change
- Graceful shutdown
"""

from __future__ import annotations

import logging
import threading
import time
from pathlib import Path
from typing import Callable, Optional

from watchdog.events import (
    FileCreatedEvent,
    FileDeletedEvent,
    FileModifiedEvent,
    FileMovedEvent,
    FileSystemEvent,
    FileSystemEventHandler,
)
from watchdog.observers import Observer

from atom_platform.core.events.bus import EventType, get_event_bus
from atom_platform.core.shared.models import ScanConfig, ScanResult

logger = logging.getLogger("atom.watch")


class _ChangeHandler(FileSystemEventHandler):
    """
    Debounced watchdog event handler.
    Collects file changes and fires the rescan callback after debounce period.
    """

    def __init__(
        self,
        config: ScanConfig,
        on_change: Callable[[list[str]], None],
        debounce: float = 1.5,
    ) -> None:
        super().__init__()
        self._config = config
        self._on_change = on_change
        self._debounce = debounce
        self._pending: set[str] = set()
        self._timer: Optional[threading.Timer] = None
        self._lock = threading.Lock()
        self._bus = get_event_bus()

    def on_modified(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._schedule(event.src_path)

    def on_created(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._schedule(event.src_path)

    def on_deleted(self, event: FileSystemEvent) -> None:
        if not event.is_directory:
            self._schedule(event.src_path)

    def on_moved(self, event: FileMovedEvent) -> None:
        if not event.is_directory:
            self._schedule(event.dest_path)

    def _schedule(self, file_path: str) -> None:
        path = Path(file_path)
        if path.suffix.lower() not in self._config.include_extensions:
            return
        if any(excl in str(path) for excl in self._config.exclude_dirs):
            return

        with self._lock:
            self._pending.add(str(path))
            if self._timer is not None:
                self._timer.cancel()
            self._timer = threading.Timer(self._debounce, self._fire)
            self._timer.start()

    def _fire(self) -> None:
        with self._lock:
            changed = list(self._pending)
            self._pending.clear()
            self._timer = None

        if changed:
            self._bus.emit_simple(
                EventType.WATCH_TRIGGERED,
                "watcher",
                changed_files=changed,
                count=len(changed),
            )
            logger.info("Watch triggered: %d file(s) changed", len(changed))
            try:
                self._on_change(changed)
            except Exception as exc:
                logger.error("Rescan callback failed: %s", exc)


class WatchMode:
    """
    Repository watch mode controller.

    Usage:
        watcher = WatchMode(config, rescan_callback)
        watcher.start()
        # ... blocking or backgrounded
        watcher.stop()
    """

    def __init__(
        self,
        config: ScanConfig,
        on_rescan: Callable[[list[str]], None],
    ) -> None:
        self._config = config
        self._on_rescan = on_rescan
        self._observer: Optional[Observer] = None
        self._running = False

    def start(self) -> None:
        if self._running:
            logger.warning("WatchMode is already running.")
            return

        handler = _ChangeHandler(
            config=self._config,
            on_change=self._on_rescan,
            debounce=self._config.watch_debounce_seconds,
        )
        self._observer = Observer()
        self._observer.schedule(handler, str(self._config.root_path), recursive=True)
        self._observer.start()
        self._running = True
        logger.info(
            "WatchMode started. Monitoring: %s (debounce=%.1fs)",
            self._config.root_path,
            self._config.watch_debounce_seconds,
        )

    def stop(self) -> None:
        if self._observer and self._running:
            self._observer.stop()
            self._observer.join(timeout=5.0)
            self._running = False
            logger.info("WatchMode stopped.")

    def is_running(self) -> bool:
        return self._running

    def run_blocking(self) -> None:
        """Block the calling thread until KeyboardInterrupt."""
        self.start()
        try:
            while self._running:
                time.sleep(0.5)
        except KeyboardInterrupt:
            logger.info("Received interrupt, stopping watch mode.")
        finally:
            self.stop()


def build_watch_rescan(config: ScanConfig, on_result: Callable[[ScanResult], None]) -> Callable:
    """
    Factory that returns a rescan callback suitable for WatchMode.
    Performs a fresh incremental scan and calls on_result with the new ScanResult.
    """
    from atom_platform.pipeline.orchestrator import AnalysisPipeline

    pipeline = AnalysisPipeline()

    def rescan(changed_files: list[str]) -> None:
        logger.info("Incremental rescan triggered for %d file(s)", len(changed_files))
        incremental_config = ScanConfig(
            root_path=config.root_path,
            include_extensions=config.include_extensions,
            exclude_dirs=config.exclude_dirs,
            incremental=True,
            cache_dir=config.cache_dir,
            output_dir=config.output_dir,
            export_formats=config.export_formats,
        )
        result = pipeline.run(incremental_config)
        on_result(result)

    return rescan
