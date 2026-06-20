# ATOM_PLATFORM Plugin System

## Overview

Plugins extend ATOM_PLATFORM analysis without modifying core code.
Every plugin implements `IPlugin` and is registered in the `PluginRegistry`.

## Lifecycle

```
register() → on_load()
  → on_file_discovered(file_path)       [per file]
  → on_file_parsed(file_path, ast)      [per parsed file]
  → on_node_created(node)               [per graph node]
  → augment_node(node, ast) → node      [augmentation hook, returns node]
  → on_graph_built(state)               [once, after full graph]
  → on_scan_complete(result)            [once, after pipeline]
unregister() → on_unload()
```

## Minimal Plugin Example

```python
from atom_platform.core.contracts.interfaces import IPlugin
from atom_platform.core.shared.models import GraphNode, ASTMetadata

class ComplexityPlugin(IPlugin):
    @property
    def name(self) -> str:
        return "complexity_scorer"

    @property
    def version(self) -> str:
        return "1.0.0"

    def augment_node(self, node: GraphNode, ast: ASTMetadata) -> GraphNode:
        total = sum(f.complexity for f in ast.functions)
        avg = total / max(len(ast.functions), 1)
        node.metadata["avg_complexity"] = round(avg, 2)
        if avg > 10:
            node.metadata["complexity_warning"] = "HIGH"
        return node
```

## Loading Plugins

```python
from atom_platform.core.plugins.registry import PluginRegistry

registry = PluginRegistry()
registry.register(ComplexityPlugin())          # Direct registration
registry.load_from_directory("./my_plugins/")  # Directory scan
```

## Plugin File Conventions

- Place plugin files in a directory (e.g., `./plugins/`)
- Name files without leading underscore (`my_plugin.py`, not `_private.py`)
- Each file may contain multiple `IPlugin` subclasses — all will be loaded
- Plugins that raise in `on_load()` are skipped with a `PluginError` logged
- Plugins that raise in lifecycle hooks are logged but do NOT halt the pipeline
