"""
Unit tests for the caching subsystem.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from atom_platform.core.caching.cache import AtomCache, DiskCache, LRUCache
from atom_platform.core.shared.models import ASTMetadata, Language


def test_lru_basic_get_set() -> None:
    cache: LRUCache[str] = LRUCache(capacity=3)
    cache.set("a", "val_a")
    cache.set("b", "val_b")
    assert cache.get("a") == "val_a"
    assert cache.get("b") == "val_b"
    assert cache.get("z") is None


def test_lru_eviction() -> None:
    cache: LRUCache[str] = LRUCache(capacity=2)
    cache.set("a", "1")
    cache.set("b", "2")
    cache.set("c", "3")
    assert cache.get("a") is None
    assert cache.get("b") == "2"
    assert cache.get("c") == "3"


def test_lru_stats() -> None:
    cache: LRUCache[str] = LRUCache(capacity=10)
    cache.set("k", "v")
    cache.get("k")
    cache.get("missing")
    stats = cache.stats()
    assert stats["hits"] == 1
    assert stats["misses"] == 1
    assert stats["hit_rate"] == 0.5


def test_disk_cache_roundtrip(tmp_path: Path) -> None:
    disk = DiskCache(str(tmp_path / "cache"))
    disk.set("key1", {"data": [1, 2, 3]})
    result = disk.get("key1")
    assert result == {"data": [1, 2, 3]}


def test_disk_cache_miss(tmp_path: Path) -> None:
    disk = DiskCache(str(tmp_path / "cache"))
    assert disk.get("nonexistent") is None


def test_disk_cache_clear(tmp_path: Path) -> None:
    disk = DiskCache(str(tmp_path / "cache"))
    disk.set("k1", "v1")
    disk.set("k2", "v2")
    disk.clear()
    assert disk.get("k1") is None
    assert disk.get("k2") is None


def test_atom_cache_ast(tmp_path: Path) -> None:
    cache = AtomCache(cache_dir=str(tmp_path / "atom_cache"))
    ast = ASTMetadata(file_path="/repo/main.py", language=Language.PYTHON)
    ast.line_count = 42

    cache.set_ast("/repo/main.py", "abc123", ast)
    retrieved = cache.get_ast("/repo/main.py", "abc123")
    assert retrieved is not None
    assert retrieved.line_count == 42


def test_atom_cache_miss_different_hash(tmp_path: Path) -> None:
    cache = AtomCache(cache_dir=str(tmp_path / "atom_cache"))
    ast = ASTMetadata(file_path="/repo/main.py", language=Language.PYTHON)
    cache.set_ast("/repo/main.py", "hash_v1", ast)
    assert cache.get_ast("/repo/main.py", "hash_v2") is None


def test_atom_cache_invalidate_file(tmp_path: Path) -> None:
    cache = AtomCache(cache_dir=str(tmp_path / "atom_cache"))
    ast = ASTMetadata(file_path="/repo/main.py", language=Language.PYTHON)
    cache.set_ast("/repo/main.py", "abc123", ast)
    cache.invalidate_file("/repo/main.py")
    assert cache.get_ast("/repo/main.py", "abc123") is None


def test_atom_cache_stats(tmp_path: Path) -> None:
    cache = AtomCache(cache_dir=str(tmp_path / "atom_cache"))
    stats = cache.stats()
    assert "ast_lru" in stats
    assert "disk" in stats
