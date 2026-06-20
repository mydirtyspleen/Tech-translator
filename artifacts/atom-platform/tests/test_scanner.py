"""
Unit tests for the filesystem scanner.
Tests file discovery, language detection, exclusion rules, and boundary detection.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

from atom_platform.core.shared.models import Language, ScanConfig
from atom_platform.scanners.filesystem import FilesystemScanner


@pytest.fixture
def tmp_repo(tmp_path: Path) -> Path:
    """Create a minimal fake repository for scanner tests."""
    (tmp_path / "main.py").write_text("# main\n")
    (tmp_path / "utils.py").write_text("# utils\n")
    (tmp_path / "README.md").write_text("# README\n")
    subdir = tmp_path / "subpkg"
    subdir.mkdir()
    (subdir / "__init__.py").write_text("")
    (subdir / "service.py").write_text("# service\n")
    ignored = tmp_path / "__pycache__"
    ignored.mkdir()
    (ignored / "main.cpython-311.pyc").write_bytes(b"")
    venv = tmp_path / "venv"
    venv.mkdir()
    (venv / "site.py").write_text("# venv site\n")
    return tmp_path


def test_discovers_python_files(tmp_repo: Path) -> None:
    scanner = FilesystemScanner()
    config = ScanConfig(root_path=str(tmp_repo))
    discovered = list(scanner.discover_files(config))
    py_files = [f for f in discovered if f.endswith(".py")]
    assert len(py_files) >= 3


def test_excludes_pycache(tmp_repo: Path) -> None:
    scanner = FilesystemScanner()
    config = ScanConfig(root_path=str(tmp_repo))
    discovered = list(scanner.discover_files(config))
    assert not any("__pycache__" in f for f in discovered)


def test_excludes_venv(tmp_repo: Path) -> None:
    scanner = FilesystemScanner()
    config = ScanConfig(root_path=str(tmp_repo))
    discovered = list(scanner.discover_files(config))
    venv_prefix = str(tmp_repo / "venv") + os.sep
    assert not any(f.startswith(venv_prefix) for f in discovered)


def test_respects_extension_filter(tmp_repo: Path) -> None:
    scanner = FilesystemScanner()
    config = ScanConfig(root_path=str(tmp_repo), include_extensions=[".md"])
    discovered = list(scanner.discover_files(config))
    assert all(f.endswith(".md") for f in discovered)
    assert len(discovered) >= 1


def test_nonexistent_root_raises() -> None:
    scanner = FilesystemScanner()
    config = ScanConfig(root_path="/nonexistent/path/that/does/not/exist")
    with pytest.raises(FileNotFoundError):
        list(scanner.discover_files(config))


def test_language_detection() -> None:
    scanner = FilesystemScanner()
    assert scanner.detect_language("foo.py") == Language.PYTHON
    assert scanner.detect_language("foo.js") == Language.JAVASCRIPT
    assert scanner.detect_language("foo.ts") == Language.TYPESCRIPT
    assert scanner.detect_language("foo.go") == Language.GO
    assert scanner.detect_language("foo.rs") == Language.RUST
    assert scanner.detect_language("foo.java") == Language.JAVA
    assert scanner.detect_language("foo.xyz") == Language.UNKNOWN


def test_max_file_size_filter(tmp_path: Path) -> None:
    large_file = tmp_path / "big.py"
    large_file.write_bytes(b"x" * 600 * 1024)
    small_file = tmp_path / "small.py"
    small_file.write_text("# small\n")
    scanner = FilesystemScanner()
    config = ScanConfig(root_path=str(tmp_path), max_file_size_kb=512)
    discovered = list(scanner.discover_files(config))
    assert str(small_file) in discovered
    assert str(large_file) not in discovered


def test_custom_exclude_dir(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("# main\n")
    (tmp_path / "vendor").mkdir()
    (tmp_path / "vendor" / "lib.py").write_text("# lib\n")
    scanner = FilesystemScanner()
    config = ScanConfig(root_path=str(tmp_path), exclude_dirs=[".git", "vendor"])
    discovered = list(scanner.discover_files(config))
    assert not any("vendor" in f for f in discovered)
    assert any("src" in f for f in discovered)
