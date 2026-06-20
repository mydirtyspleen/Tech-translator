"""
ATOM_PLATFORM plugin registry and lifecycle manager.

Plugins extend the analysis pipeline without modifying core code.
Supports loading from:
- Python package entry points
- Directory scan of .py files implementing IPlugin
- Explicit class registration

Lifecycle:
1. register()   → on_load()
2. ...pipeline hooks...
3. unregister() → on_unload()
"""

from __future__ import annotations

import importlib.util
import inspect
import logging
import sys
import traceback
from pathlib import Path
from typing import Optional, Type

from atom_platform.core.contracts.interfaces import IPlugin
from atom_platform.core.events.bus import EventType, get_event_bus
from atom_platform.core.shared.models import ASTMetadata, GraphNode, GraphState, ScanResult

logger = logging.getLogger("atom.plugins")


class PluginError(Exception):
    """Raised when a plugin fails to load or execute a lifecycle hook."""


class PluginRegistry:
    """
    Central registry for ATOM_PLATFORM plugins.
    Manages registration, lifecycle dispatch, and hook invocation.
    """

    def __init__(self) -> None:
        self._plugins: dict[str, IPlugin] = {}
        self._bus = get_event_bus()

    def register(self, plugin: IPlugin) -> None:
        """Register and activate a plugin instance."""
        if plugin.name in self._plugins:
            logger.warning("Plugin '%s' already registered; skipping duplicate.", plugin.name)
            return
        try:
            plugin.on_load()
            self._plugins[plugin.name] = plugin
            self._bus.emit_simple(
                EventType.PLUGIN_LOADED,
                "plugin_registry",
                plugin_name=plugin.name,
                plugin_version=plugin.version,
            )
            logger.info("Plugin '%s' v%s loaded.", plugin.name, plugin.version)
        except Exception as exc:
            self._bus.emit_simple(
                EventType.PLUGIN_ERROR,
                "plugin_registry",
                plugin_name=plugin.name,
                error=str(exc),
            )
            raise PluginError(f"Plugin '{plugin.name}' failed on_load: {exc}") from exc

    def unregister(self, plugin_name: str) -> None:
        """Deactivate and remove a plugin."""
        plugin = self._plugins.pop(plugin_name, None)
        if plugin is None:
            logger.warning("Attempted to unregister unknown plugin: '%s'", plugin_name)
            return
        try:
            plugin.on_unload()
        except Exception as exc:
            logger.error("Plugin '%s' raised during on_unload: %s", plugin_name, exc)
        logger.info("Plugin '%s' unloaded.", plugin_name)

    def load_from_directory(self, directory: str) -> list[str]:
        """
        Scan a directory for Python files containing IPlugin subclasses.
        Returns list of successfully loaded plugin names.
        """
        loaded: list[str] = []
        plugin_dir = Path(directory)
        if not plugin_dir.is_dir():
            logger.warning("Plugin directory '%s' not found.", directory)
            return loaded

        for py_file in plugin_dir.glob("*.py"):
            if py_file.name.startswith("_"):
                continue
            try:
                module_name = f"atom_plugin_{py_file.stem}"
                spec = importlib.util.spec_from_file_location(module_name, py_file)
                if spec is None or spec.loader is None:
                    continue
                module = importlib.util.module_from_spec(spec)
                sys.modules[module_name] = module
                spec.loader.exec_module(module)  # type: ignore[union-attr]

                for _, obj in inspect.getmembers(module, inspect.isclass):
                    if (
                        issubclass(obj, IPlugin)
                        and obj is not IPlugin
                        and not inspect.isabstract(obj)
                    ):
                        instance: IPlugin = obj()
                        self.register(instance)
                        loaded.append(instance.name)
            except Exception:
                logger.error(
                    "Failed to load plugin from '%s':\n%s",
                    py_file,
                    traceback.format_exc(),
                )
        return loaded

    def dispatch_file_discovered(self, file_path: str) -> None:
        for plugin in self._plugins.values():
            self._safe_dispatch(plugin, "on_file_discovered", file_path)

    def dispatch_file_parsed(self, file_path: str, ast: ASTMetadata) -> None:
        for plugin in self._plugins.values():
            self._safe_dispatch(plugin, "on_file_parsed", file_path, ast)

    def dispatch_node_created(self, node: GraphNode) -> None:
        for plugin in self._plugins.values():
            self._safe_dispatch(plugin, "on_node_created", node)

    def dispatch_graph_built(self, state: GraphState) -> None:
        for plugin in self._plugins.values():
            self._safe_dispatch(plugin, "on_graph_built", state)

    def dispatch_scan_complete(self, result: ScanResult) -> None:
        for plugin in self._plugins.values():
            self._safe_dispatch(plugin, "on_scan_complete", result)

    def augment_node(self, node: GraphNode, ast: ASTMetadata) -> GraphNode:
        """Run all plugin augmentation hooks against a node."""
        for plugin in self._plugins.values():
            try:
                node = plugin.augment_node(node, ast)
            except Exception:
                logger.error(
                    "Plugin '%s' failed augment_node:\n%s",
                    plugin.name,
                    traceback.format_exc(),
                )
        return node

    def _safe_dispatch(self, plugin: IPlugin, method: str, *args: object) -> None:
        try:
            getattr(plugin, method)(*args)
        except Exception:
            logger.error(
                "Plugin '%s' raised in '%s':\n%s",
                plugin.name,
                method,
                traceback.format_exc(),
            )

    def list_plugins(self) -> list[dict[str, str]]:
        return [
            {"name": p.name, "version": p.version}
            for p in self._plugins.values()
        ]

    def __len__(self) -> int:
        return len(self._plugins)
