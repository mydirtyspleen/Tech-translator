"""
ATOM_PLATFORM filesystem scanner.

Implements IScanner to recursively discover source files, apply ignore rules,
detect languages, and emit NODE_DISCOVERED events.
"""

from __future__ import annotations

import fnmatch
import logging
import os
from pathlib import Path
from typing import Iterator

from atom_platform.core.contracts.interfaces import IScanner
from atom_platform.core.events.bus import EventType, get_event_bus
from atom_platform.core.shared.models import Language, ScanConfig

logger = logging.getLogger("atom.scanner.filesystem")

_EXTENSION_MAP: dict[str, Language] = {
    ".py": Language.PYTHON,
    ".pyw": Language.PYTHON,
    ".js": Language.JAVASCRIPT,
    ".mjs": Language.JAVASCRIPT,
    ".cjs": Language.JAVASCRIPT,
    ".ts": Language.TYPESCRIPT,
    ".tsx": Language.TYPESCRIPT,
    ".java": Language.JAVA,
    ".go": Language.GO,
    ".rs": Language.RUST,
}

_REPO_BOUNDARY_MARKERS = {
    ".git", "package.json", "pyproject.toml", "Cargo.toml", "go.mod",
    "pom.xml", "build.gradle",
}


class FilesystemScanner(IScanner):
    """
    Recursive filesystem scanner with language detection and boundary awareness.

    Implements:
    - Configurable ignore patterns (glob and exact)
    - File size filtering
    - Symlink control
    - Repository boundary detection
    - Event emission on discovery
    """

    def __init__(self) -> None:
        self._bus = get_event_bus()

    def discover_files(self, config: ScanConfig) -> Iterator[str]:
        """
        Yield absolute paths of eligible source files under config.root_path.
        Respects exclude_dirs, max_file_size_kb, follow_symlinks.
        """
        root = Path(config.root_path).resolve()
        if not root.exists():
            raise FileNotFoundError(f"Scan root does not exist: {root}")
        if not root.is_dir():
            raise NotADirectoryError(f"Scan root is not a directory: {root}")

        logger.info("Starting filesystem scan from: %s", root)
        yield from self._walk(root, root, config)

    def _walk(self, current: Path, root: Path, config: ScanConfig) -> Iterator[str]:
        try:
            entries = list(os.scandir(current))
        except PermissionError:
            logger.warning("Permission denied scanning: %s", current)
            return

        for entry in sorted(entries, key=lambda e: e.name):
            path = Path(entry.path)

            if not config.follow_symlinks and path.is_symlink():
                continue

            if entry.is_dir(follow_symlinks=config.follow_symlinks):
                if self._should_exclude_dir(path.name, config):
                    logger.debug("Excluding directory: %s", path)
                    continue
                yield from self._walk(path, root, config)

            elif entry.is_file(follow_symlinks=config.follow_symlinks):
                if not self._is_eligible_file(path, config):
                    continue
                abs_path = str(path.resolve())
                self._bus.emit_simple(
                    EventType.NODE_DISCOVERED,
                    "filesystem_scanner",
                    file_path=abs_path,
                    language=self.detect_language(abs_path).value,
                )
                yield abs_path

    def _should_exclude_dir(self, dirname: str, config: ScanConfig) -> bool:
        for pattern in config.exclude_dirs:
            if fnmatch.fnmatch(dirname, pattern) or dirname == pattern:
                return True
        return False

    def _is_eligible_file(self, path: Path, config: ScanConfig) -> bool:
        suffix = path.suffix.lower()
        if suffix not in config.include_extensions:
            return False

        try:
            size_kb = path.stat().st_size / 1024
            if size_kb > config.max_file_size_kb:
                logger.debug("Skipping oversized file (%d KB): %s", int(size_kb), path)
                return False
        except OSError:
            return False

        return True

    def detect_language(self, file_path: str) -> Language:
        """Return the detected language for a file based on its extension."""
        suffix = Path(file_path).suffix.lower()
        return _EXTENSION_MAP.get(suffix, Language.UNKNOWN)

    def find_repo_boundaries(self, root: str) -> list[str]:
        """
        Detect repository root markers within a directory tree.
        Returns list of subdirectory paths that appear to be separate repositories.
        """
        boundaries: list[str] = []
        for dirpath, dirnames, filenames in os.walk(root):
            for marker in _REPO_BOUNDARY_MARKERS:
                if marker in filenames or marker in dirnames:
                    boundaries.append(dirpath)
                    dirnames.clear()
                    break
        return boundaries

    def count_files(self, config: ScanConfig) -> int:
        """Pre-scan count of eligible files (used for progress bar initialization)."""
        return sum(1 for _ in self.discover_files(config))
