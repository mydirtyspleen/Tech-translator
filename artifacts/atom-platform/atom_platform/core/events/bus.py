"""
ATOM_PLATFORM internal event bus.
Provides typed event emission, subscription, and plugin hook dispatch.
All major pipeline operations emit events through this bus.
"""

from __future__ import annotations

import logging
import traceback
from collections import defaultdict
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Callable, Optional

logger = logging.getLogger("atom.events")


class EventType(str, Enum):
    NODE_DISCOVERED = "NODE_DISCOVERED"
    FILE_PARSED = "FILE_PARSED"
    IMPORT_DETECTED = "IMPORT_DETECTED"
    TRAIT_ASSIGNED = "TRAIT_ASSIGNED"
    SEMANTIC_CLASSIFIED = "SEMANTIC_CLASSIFIED"
    GRAPH_UPDATED = "GRAPH_UPDATED"
    GRAPH_BUILT = "GRAPH_BUILT"
    EXPORT_GENERATED = "EXPORT_GENERATED"
    SCAN_STARTED = "SCAN_STARTED"
    SCAN_COMPLETED = "SCAN_COMPLETED"
    SCAN_ERROR = "SCAN_ERROR"
    WATCH_TRIGGERED = "WATCH_TRIGGERED"
    PLUGIN_LOADED = "PLUGIN_LOADED"
    PLUGIN_ERROR = "PLUGIN_ERROR"
    CACHE_HIT = "CACHE_HIT"
    CACHE_MISS = "CACHE_MISS"
    METRIC_COMPUTED = "METRIC_COMPUTED"


@dataclass
class Event:
    """An event emitted by the ATOM_PLATFORM pipeline."""

    event_type: EventType
    source: str
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: Optional[float] = None

    def __post_init__(self) -> None:
        if self.timestamp is None:
            import time
            self.timestamp = time.time()


HandlerFn = Callable[[Event], None]


class EventBus:
    """
    Central event bus for ATOM_PLATFORM.

    Supports:
    - sync handler registration per event type
    - wildcard (ALL) subscriptions
    - error-isolated dispatch (one failing handler doesn't halt others)
    - event history for audit/debugging
    """

    _MAX_HISTORY = 1000

    def __init__(self) -> None:
        self._handlers: dict[str, list[HandlerFn]] = defaultdict(list)
        self._history: list[Event] = []
        self._emit_count: int = 0

    def subscribe(self, event_type: EventType, handler: HandlerFn) -> None:
        """Register a handler for a specific event type."""
        self._handlers[event_type.value].append(handler)
        logger.debug("Subscribed handler '%s' to %s", handler.__name__, event_type.value)

    def subscribe_all(self, handler: HandlerFn) -> None:
        """Register a handler that receives every event."""
        self._handlers["*"].append(handler)

    def unsubscribe(self, event_type: EventType, handler: HandlerFn) -> None:
        """Remove a specific handler from an event type."""
        handlers = self._handlers.get(event_type.value, [])
        self._handlers[event_type.value] = [h for h in handlers if h is not handler]

    def emit(self, event: Event) -> None:
        """Dispatch an event to all registered handlers."""
        self._emit_count += 1

        if len(self._history) >= self._MAX_HISTORY:
            self._history.pop(0)
        self._history.append(event)

        targets = (
            self._handlers.get(event.event_type.value, [])
            + self._handlers.get("*", [])
        )
        for handler in targets:
            try:
                handler(event)
            except Exception:
                logger.error(
                    "Handler '%s' raised an exception processing event %s:\n%s",
                    getattr(handler, "__name__", repr(handler)),
                    event.event_type.value,
                    traceback.format_exc(),
                )

    def emit_simple(
        self,
        event_type: EventType,
        source: str,
        **payload: Any,
    ) -> None:
        """Convenience method to emit without constructing an Event manually."""
        self.emit(Event(event_type=event_type, source=source, payload=payload))

    def history(self, event_type: Optional[EventType] = None) -> list[Event]:
        """Return event history, optionally filtered by type."""
        if event_type is None:
            return list(self._history)
        return [e for e in self._history if e.event_type == event_type]

    def stats(self) -> dict[str, Any]:
        """Return emission statistics."""
        by_type: dict[str, int] = defaultdict(int)
        for e in self._history:
            by_type[e.event_type.value] += 1
        return {
            "total_emitted": self._emit_count,
            "history_size": len(self._history),
            "by_type": dict(by_type),
            "handler_registrations": {k: len(v) for k, v in self._handlers.items()},
        }

    def clear_history(self) -> None:
        self._history.clear()


_global_bus: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """Return the process-level singleton event bus."""
    global _global_bus
    if _global_bus is None:
        _global_bus = EventBus()
    return _global_bus


def reset_event_bus() -> None:
    """Reset the global event bus (used in tests)."""
    global _global_bus
    _global_bus = EventBus()
