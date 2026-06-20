"""
ATOM_PLATFORM CLI.

Rich-powered command-line interface with:
- Progress bars
- Scan summaries
- Metrics tables
- Export controls
- Watch mode
- Explain mode
- Semantic search
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Optional

import click
from rich.columns import Columns
from rich.console import Console
from rich.live import Live
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    MofNCompleteColumn,
    Progress,
    SpinnerColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.table import Table
from rich.text import Text

from atom_platform.core.caching.cache import AtomCache
from atom_platform.core.events.bus import get_event_bus, reset_event_bus
from atom_platform.core.explainability.engine import ExplainabilityEngine
from atom_platform.core.shared.models import ScanConfig
from atom_platform.pipeline.orchestrator import AnalysisPipeline

console = Console()


@click.group()
@click.version_option("1.0.0", prog_name="atom")
def cli() -> None:
    """ATOM_PLATFORM — AI-native semantic architecture intelligence engine."""


@cli.command("scan")
@click.argument("path", type=click.Path(exists=True, file_okay=False))
@click.option("--ext", multiple=True, default=[".py"], show_default=True, help="File extensions to scan")
@click.option("--output", "-o", default="./atom_output", show_default=True, help="Output directory")
@click.option("--export", multiple=True, default=["json", "html", "dot", "markdown", "graphml"], help="Export formats")
@click.option("--incremental", is_flag=True, help="Enable incremental scan with cache")
@click.option("--cache-dir", default="./.atom_cache", show_default=True, help="Cache directory")
@click.option("--no-cache", is_flag=True, help="Disable caching")
@click.option("--watch", is_flag=True, help="Enable watch mode after initial scan")
def cmd_scan(
    path: str,
    ext: tuple[str, ...],
    output: str,
    export: tuple[str, ...],
    incremental: bool,
    cache_dir: str,
    no_cache: bool,
    watch: bool,
) -> None:
    """Scan a repository and generate architecture intelligence."""
    reset_event_bus()
    bus = get_event_bus()

    console.print(Panel(
        f"[bold cyan]ATOM_PLATFORM[/bold cyan] [dim]v1.0.0[/dim]\n"
        f"[dim]Repository:[/dim] {path}\n"
        f"[dim]Output:[/dim] {output}\n"
        f"[dim]Formats:[/dim] {', '.join(export)}",
        border_style="cyan",
        title="[bold]Architecture Scan",
    ))

    config = ScanConfig(
        root_path=str(Path(path).resolve()),
        include_extensions=list(ext),
        output_dir=output,
        export_formats=list(export),
        incremental=incremental,
        cache_dir=None if no_cache else cache_dir,
        enable_watch=watch,
    )

    scan_cache = None if no_cache else AtomCache(cache_dir=cache_dir)

    progress = Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        TimeElapsedColumn(),
        console=console,
    )
    task_id = progress.add_task("Scanning...", total=None)
    stage_task = progress.add_task("Stage: DISCOVERY", total=None)
    counters = {"files": 0, "stage": "DISCOVERY"}

    def progress_callback(stage: str, file_path: str, count: int) -> None:
        counters["files"] = count
        counters["stage"] = stage.upper()
        progress.update(task_id, description=f"[cyan]{stage.upper()}[/cyan] — {Path(file_path).name}", advance=1)
        progress.update(stage_task, description=f"Stage: {stage.upper()}")

    pipeline = AnalysisPipeline(cache=scan_cache, progress_callback=progress_callback)

    start = time.time()
    with progress:
        result = pipeline.run(config)

    duration = time.time() - start

    _print_summary(result, duration)
    _print_metrics_table(result.graph)
    _print_top_nodes(result.graph)
    _print_exports(result.graph)

    if watch:
        _run_watch_mode(config, scan_cache)


def _run_watch_mode(config: ScanConfig, cache: Optional[AtomCache]) -> None:
    from atom_platform.watch.watcher import WatchMode, build_watch_rescan

    console.print(f"\n[bold yellow]Watch mode active.[/bold yellow] Monitoring [cyan]{config.root_path}[/cyan]")
    console.print("[dim]Press Ctrl+C to stop.[/dim]\n")

    def on_result(result) -> None:
        console.print(f"[green]✓ Rescan complete:[/green] {result.graph.node_count()} nodes, {result.graph.edge_count()} edges")
        _print_exports(result.graph)

    rescan_fn = build_watch_rescan(config, on_result)
    watcher = WatchMode(config, rescan_fn)
    watcher.run_blocking()


@cli.command("explain")
@click.argument("scan_output_dir", type=click.Path(exists=True))
@click.option("--node-id", help="Explain a specific node ID")
@click.option("--top", default=5, show_default=True, help="Number of nodes to explain")
@click.option("--sort-by", default="importance", type=click.Choice(["importance", "risk"]), show_default=True)
def cmd_explain(
    scan_output_dir: str,
    node_id: Optional[str],
    top: int,
    sort_by: str,
) -> None:
    """Show explainability traces from a completed scan."""
    graph_json = Path(scan_output_dir) / "graph.json"
    if not graph_json.exists():
        console.print(f"[red]graph.json not found in {scan_output_dir}[/red]")
        sys.exit(1)

    with open(graph_json, encoding="utf-8") as f:
        data = json.load(f)

    from atom_platform.core.shared.models import (
        ExplainabilityEntry, GraphNode, Language, NodeKind, SemanticRole, Trait
    )

    nodes: dict[str, GraphNode] = {}
    for nd in data["nodes"]:
        node = GraphNode(
            node_id=nd["node_id"],
            label=nd["label"],
            kind=NodeKind(nd["kind"]),
            file_path=nd["file_path"],
            language=Language(nd["language"]),
            importance_score=nd["importance_score"],
            risk_score=nd["risk_score"],
            centrality=nd["centrality"],
            instability=nd["instability"],
            coupling=nd["coupling"],
            line_count=nd["line_count"],
        )
        try:
            node.semantic_role = SemanticRole(nd["semantic_role"])
        except ValueError:
            pass
        for tv in nd.get("traits", []):
            try:
                node.traits.append(Trait(tv))
            except ValueError:
                pass
        for ev in nd.get("explainability", []):
            node.explainability.append(ExplainabilityEntry(**ev))
        nodes[node.node_id] = node

    explainer = ExplainabilityEngine()

    if node_id:
        if node_id not in nodes:
            console.print(f"[red]Node '{node_id}' not found.[/red]")
            sys.exit(1)
        report = explainer.explain(nodes[node_id])
        console.print(Panel(report.summary_markdown, title=f"[bold cyan]{report.label}[/bold cyan]", border_style="cyan"))
        return

    key_fn = (lambda n: n.importance_score) if sort_by == "importance" else (lambda n: n.risk_score)
    ranked = sorted(nodes.values(), key=key_fn, reverse=True)[:top]
    for node in ranked:
        report = explainer.explain(node)
        console.print(Panel(
            report.summary_markdown,
            title=f"[bold cyan]{report.label}[/bold cyan] — {report.semantic_role.value}",
            border_style="blue",
        ))


@cli.command("metrics")
@click.argument("scan_output_dir", type=click.Path(exists=True))
def cmd_metrics(scan_output_dir: str) -> None:
    """Display metrics from a completed scan."""
    graph_json = Path(scan_output_dir) / "graph.json"
    if not graph_json.exists():
        console.print(f"[red]graph.json not found in {scan_output_dir}[/red]")
        sys.exit(1)
    with open(graph_json, encoding="utf-8") as f:
        data = json.load(f)
    metrics = data.get("metrics", {})
    table = Table(title="Graph Metrics", show_header=True, header_style="bold cyan", border_style="dim")
    table.add_column("Metric", style="dim cyan", min_width=25)
    table.add_column("Value", style="white")
    for k, v in metrics.items():
        if isinstance(v, (int, float, str)):
            table.add_row(k, str(round(v, 6) if isinstance(v, float) else v))
    console.print(table)


@cli.command("watch")
@click.argument("path", type=click.Path(exists=True, file_okay=False))
@click.option("--ext", multiple=True, default=[".py"])
@click.option("--output", "-o", default="./atom_output")
@click.option("--debounce", default=1.5, show_default=True, help="Debounce interval in seconds")
def cmd_watch(path: str, ext: tuple[str, ...], output: str, debounce: float) -> None:
    """Monitor a repository and rescan on changes."""
    config = ScanConfig(
        root_path=str(Path(path).resolve()),
        include_extensions=list(ext),
        output_dir=output,
        watch_debounce_seconds=debounce,
    )
    console.print(f"[bold yellow]Watching[/bold yellow] [cyan]{path}[/cyan] — press Ctrl+C to stop.")

    def on_result(result) -> None:
        console.print(f"[green]Rescan:[/green] {result.graph.node_count()} nodes, {result.graph.edge_count()} edges, {result.duration_seconds:.2f}s")

    from atom_platform.watch.watcher import WatchMode, build_watch_rescan
    rescan_fn = build_watch_rescan(config, on_result)
    watcher = WatchMode(config, rescan_fn)
    watcher.run_blocking()


@cli.command("serve")
@click.option("--host", default="0.0.0.0", show_default=True)
@click.option("--port", default=8000, show_default=True)
@click.option("--reload", is_flag=True)
def cmd_serve(host: str, port: int, reload: bool) -> None:
    """Start the ATOM_PLATFORM FastAPI server."""
    import uvicorn
    console.print(f"[bold cyan]ATOM_PLATFORM API[/bold cyan] starting on [green]http://{host}:{port}[/green]")
    console.print(f"[dim]Docs: http://{host}:{port}/api/docs[/dim]")
    uvicorn.run("atom_platform.api.server:app", host=host, port=port, reload=reload)


def _print_summary(result, duration: float) -> None:
    grid = Table.grid(expand=True, padding=(0, 2))
    grid.add_column()
    grid.add_column()
    grid.add_row(
        Panel(f"[bold green]{result.files_scanned}[/bold green]\n[dim]Files Scanned[/dim]", border_style="green"),
        Panel(f"[bold cyan]{result.graph.node_count()}[/bold cyan]\n[dim]Graph Nodes[/dim]", border_style="cyan"),
    )
    grid.add_row(
        Panel(f"[bold blue]{result.graph.edge_count()}[/bold blue]\n[dim]Graph Edges[/dim]", border_style="blue"),
        Panel(f"[bold {'red' if result.parse_errors else 'green'}]{result.parse_errors}[/bold {'red' if result.parse_errors else 'green'}]\n[dim]Parse Errors[/dim]", border_style="red" if result.parse_errors else "green"),
    )
    grid.add_row(
        Panel(f"[bold yellow]{duration:.2f}s[/bold yellow]\n[dim]Duration[/dim]", border_style="yellow"),
        Panel(f"[bold]{result.files_skipped}[/bold]\n[dim]Skipped[/dim]", border_style="dim"),
    )
    console.print(Panel(grid, title="[bold]Scan Complete", border_style="cyan"))


def _print_metrics_table(graph) -> None:
    table = Table(title="Architecture Metrics", show_header=True, header_style="bold cyan", border_style="dim")
    table.add_column("Metric", style="dim cyan", min_width=22)
    table.add_column("Value", style="white")
    simple = {k: v for k, v in graph.metrics.items() if isinstance(v, (int, float, str))}
    for k, v in simple.items():
        table.add_row(k, str(round(v, 5) if isinstance(v, float) else v))
    console.print(table)


def _print_top_nodes(graph, top: int = 10) -> None:
    sorted_nodes = sorted(graph.nodes.values(), key=lambda n: n.importance_score, reverse=True)[:top]
    table = Table(title=f"Top {top} Nodes by Importance", show_header=True, header_style="bold magenta", border_style="dim")
    table.add_column("#", width=3)
    table.add_column("File", style="cyan")
    table.add_column("Role", style="yellow")
    table.add_column("Importance", justify="right")
    table.add_column("Risk", justify="right")
    table.add_column("Traits")
    for i, node in enumerate(sorted_nodes, 1):
        risk_color = "red" if node.risk_score > 0.6 else "yellow" if node.risk_score > 0.3 else "green"
        traits_str = ", ".join(t.value for t in node.traits[:3]) or "—"
        table.add_row(
            str(i),
            node.label,
            node.semantic_role.value,
            f"{node.importance_score:.4f}",
            f"[{risk_color}]{node.risk_score:.4f}[/{risk_color}]",
            traits_str,
        )
    console.print(table)


def _print_exports(graph) -> None:
    exports = graph.metrics.get("exports", {})
    if not exports:
        return
    table = Table(title="Exported Artifacts", show_header=True, header_style="bold green", border_style="dim")
    table.add_column("Format", style="cyan")
    table.add_column("Path", style="dim")
    for fmt, path in exports.items():
        table.add_row(fmt.upper(), path)
    console.print(table)


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
