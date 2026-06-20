"""
Unit tests for the event bus.
"""

from __future__ import annotations

import pytest

from atom_platform.core.events.bus import Event, EventBus, EventType


@pytest.fixture
def bus() -> EventBus:
    return EventBus()


def test_emit_and_receive(bus: EventBus) -> None:
    received: list[Event] = []
    bus.subscribe(EventType.FILE_PARSED, lambda e: received.append(e))
    bus.emit(Event(EventType.FILE_PARSED, "test", {"file": "a.py"}))
    assert len(received) == 1
    assert received[0].payload["file"] == "a.py"


def test_wildcard_subscription(bus: EventBus) -> None:
    all_events: list[Event] = []
    bus.subscribe_all(lambda e: all_events.append(e))
    bus.emit(Event(EventType.FILE_PARSED, "test"))
    bus.emit(Event(EventType.GRAPH_BUILT, "test"))
    assert len(all_events) == 2


def test_multiple_handlers(bus: EventBus) -> None:
    results: list[int] = []
    bus.subscribe(EventType.SCAN_STARTED, lambda e: results.append(1))
    bus.subscribe(EventType.SCAN_STARTED, lambda e: results.append(2))
    bus.emit(Event(EventType.SCAN_STARTED, "test"))
    assert sorted(results) == [1, 2]


def test_failing_handler_does_not_halt_others(bus: EventBus) -> None:
    results: list[int] = []

    def bad_handler(e: Event) -> None:
        raise RuntimeError("intentional failure")

    bus.subscribe(EventType.FILE_PARSED, bad_handler)
    bus.subscribe(EventType.FILE_PARSED, lambda e: results.append(99))
    bus.emit(Event(EventType.FILE_PARSED, "test"))
    assert 99 in results


def test_event_history(bus: EventBus) -> None:
    bus.emit(Event(EventType.FILE_PARSED, "test"))
    bus.emit(Event(EventType.GRAPH_BUILT, "test"))
    history = bus.history()
    assert len(history) == 2


def test_history_filtered(bus: EventBus) -> None:
    bus.emit(Event(EventType.FILE_PARSED, "test"))
    bus.emit(Event(EventType.GRAPH_BUILT, "test"))
    bus.emit(Event(EventType.FILE_PARSED, "test"))
    parsed = bus.history(EventType.FILE_PARSED)
    assert len(parsed) == 2


def test_unsubscribe(bus: EventBus) -> None:
    results: list[int] = []
    handler = lambda e: results.append(1)
    bus.subscribe(EventType.SCAN_STARTED, handler)
    bus.unsubscribe(EventType.SCAN_STARTED, handler)
    bus.emit(Event(EventType.SCAN_STARTED, "test"))
    assert len(results) == 0


def test_emit_simple(bus: EventBus) -> None:
    received: list[Event] = []
    bus.subscribe(EventType.CACHE_HIT, lambda e: received.append(e))
    bus.emit_simple(EventType.CACHE_HIT, "cache", layer="ast", key="test_key")
    assert len(received) == 1
    assert received[0].payload["layer"] == "ast"


def test_stats(bus: EventBus) -> None:
    bus.emit(Event(EventType.FILE_PARSED, "test"))
    bus.emit(Event(EventType.FILE_PARSED, "test"))
    stats = bus.stats()
    assert stats["total_emitted"] == 2
    assert stats["by_type"].get(EventType.FILE_PARSED.value, 0) == 2
