"""
ATOM_PLATFORM multi-layer caching system.

Supports:
- In-memory LRU cache for hot data
- Disk-based persistent cache keyed by file path + content hash
- Per-layer invalidation
- Cache statistics

Cache layers:
1. AST cache   — parsed AST metadata keyed by (file_path, content_hash)
2. Scan cache  — list of discovered files for a root path
3. Graph cache — serialized GraphState for a repository
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import pickle
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Generic, Optional, TypeVar

from atom_platform.core.events.bus import EventType, get_event_bus

logger = logging.getLogger("atom.cache")

T = TypeVar("T")


class LRUCache(Generic[T]):
    """Thread-unsafe in-memory LRU cache."""

    def __init__(self, capacity: int = 512) -> None:
        self._capacity = capacity
        self._data: OrderedDict[str, T] = OrderedDict()
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Optional[T]:
        if key not in self._data:
            self._misses += 1
            return None
        self._data.move_to_end(key)
        self._hits += 1
        return self._data[key]

    def set(self, key: str, value: T) -> None:
        if key in self._data:
            self._data.move_to_end(key)
        self._data[key] = value
        if len(self._data) > self._capacity:
            evicted = self._data.popitem(last=False)
            logger.debug("LRU evicted key: %s", evicted[0])

    def delete(self, key: str) -> None:
        self._data.pop(key, None)

    def clear(self) -> None:
        self._data.clear()

    def stats(self) -> dict[str, Any]:
        total = self._hits + self._misses
        return {
            "size": len(self._data),
            "capacity": self._capacity,
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": round(self._hits / total, 3) if total else 0.0,
        }


@dataclass
class CacheEntry:
    """Wrapper for disk cache entries."""

    key: str
    value: Any
    created_at: float = field(default_factory=time.time)
    ttl_seconds: Optional[float] = None

    def is_expired(self) -> bool:
        if self.ttl_seconds is None:
            return False
        return (time.time() - self.created_at) > self.ttl_seconds


class DiskCache:
    """Persistent disk cache backed by pickle files."""

    def __init__(self, cache_dir: str) -> None:
        self._dir = Path(cache_dir)
        self._dir.mkdir(parents=True, exist_ok=True)
        self._hits = 0
        self._misses = 0

    def _key_path(self, key: str) -> Path:
        safe = hashlib.sha256(key.encode()).hexdigest()
        return self._dir / f"{safe}.pkl"

    def get(self, key: str) -> Optional[Any]:
        path = self._key_path(key)
        if not path.exists():
            self._misses += 1
            return None
        try:
            with path.open("rb") as f:
                entry: CacheEntry = pickle.load(f)
            if entry.is_expired():
                path.unlink(missing_ok=True)
                self._misses += 1
                return None
            self._hits += 1
            return entry.value
        except Exception as exc:
            logger.warning("DiskCache read error for key '%s': %s", key, exc)
            self._misses += 1
            return None

    def set(self, key: str, value: Any, ttl_seconds: Optional[float] = None) -> None:
        path = self._key_path(key)
        entry = CacheEntry(key=key, value=value, ttl_seconds=ttl_seconds)
        try:
            with path.open("wb") as f:
                pickle.dump(entry, f)
        except Exception as exc:
            logger.warning("DiskCache write error for key '%s': %s", key, exc)

    def delete(self, key: str) -> None:
        self._key_path(key).unlink(missing_ok=True)

    def clear(self) -> None:
        for p in self._dir.glob("*.pkl"):
            p.unlink(missing_ok=True)

    def stats(self) -> dict[str, Any]:
        files = list(self._dir.glob("*.pkl"))
        total = self._hits + self._misses
        return {
            "entries": len(files),
            "cache_dir": str(self._dir),
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": round(self._hits / total, 3) if total else 0.0,
        }


class AtomCache:
    """
    Unified ATOM_PLATFORM cache.
    Composes LRU (memory) + DiskCache (persistent) with a shared key scheme.
    """

    def __init__(self, cache_dir: Optional[str] = None) -> None:
        self._ast_lru: LRUCache[Any] = LRUCache(capacity=1024)
        self._scan_lru: LRUCache[Any] = LRUCache(capacity=64)
        self._graph_lru: LRUCache[Any] = LRUCache(capacity=16)
        self._disk: Optional[DiskCache] = None
        if cache_dir:
            self._disk = DiskCache(cache_dir)
        self._bus = get_event_bus()

    @staticmethod
    def file_hash(file_path: str) -> str:
        try:
            with open(file_path, "rb") as f:
                return hashlib.md5(f.read()).hexdigest()
        except OSError:
            return ""

    def ast_key(self, file_path: str, content_hash: str) -> str:
        return f"ast::{file_path}::{content_hash}"

    def get_ast(self, file_path: str, content_hash: str) -> Optional[Any]:
        key = self.ast_key(file_path, content_hash)
        result = self._ast_lru.get(key)
        if result is not None:
            self._bus.emit_simple(EventType.CACHE_HIT, "cache", layer="ast", key=key)
            return result
        if self._disk:
            result = self._disk.get(key)
            if result is not None:
                self._ast_lru.set(key, result)
                self._bus.emit_simple(EventType.CACHE_HIT, "cache", layer="ast_disk", key=key)
                return result
        self._bus.emit_simple(EventType.CACHE_MISS, "cache", layer="ast", key=key)
        return None

    def set_ast(self, file_path: str, content_hash: str, ast_metadata: Any) -> None:
        key = self.ast_key(file_path, content_hash)
        self._ast_lru.set(key, ast_metadata)
        if self._disk:
            self._disk.set(key, ast_metadata, ttl_seconds=86400.0)

    def get_graph(self, root_path: str) -> Optional[Any]:
        key = f"graph::{root_path}"
        result = self._graph_lru.get(key)
        if result:
            self._bus.emit_simple(EventType.CACHE_HIT, "cache", layer="graph", key=key)
        else:
            self._bus.emit_simple(EventType.CACHE_MISS, "cache", layer="graph", key=key)
        return result

    def set_graph(self, root_path: str, graph_state: Any) -> None:
        key = f"graph::{root_path}"
        self._graph_lru.set(key, graph_state)
        if self._disk:
            self._disk.set(key, graph_state, ttl_seconds=3600.0)

    def invalidate_file(self, file_path: str) -> None:
        """Invalidate all cache entries related to a specific file."""
        prefix = f"ast::{file_path}::"
        keys_to_delete = [k for k in list(self._ast_lru._data.keys()) if k.startswith(prefix)]
        for key in keys_to_delete:
            self._ast_lru.delete(key)
            if self._disk:
                self._disk.delete(key)

    def stats(self) -> dict[str, Any]:
        result: dict[str, Any] = {
            "ast_lru": self._ast_lru.stats(),
            "scan_lru": self._scan_lru.stats(),
            "graph_lru": self._graph_lru.stats(),
        }
        if self._disk:
            result["disk"] = self._disk.stats()
        return result
