"""
ATOM_PLATFORM interactive HTML dashboard exporter.

Generates a fully self-contained, dark-themed Cytoscape.js visualization with:
- Node inspection panel
- Semantic role coloring
- Trait badges
- Metric overlays
- Graph filtering controls
- Zoom/pan/select
- Edge relationship labels
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from atom_platform.core.contracts.interfaces import IExporter
from atom_platform.core.shared.models import GraphState, SemanticRole, Trait

_ROLE_COLORS: dict[str, str] = {
    SemanticRole.API_LAYER.value: "#4FC3F7",
    SemanticRole.SERVICE_LAYER.value: "#81C784",
    SemanticRole.CORE_LOGIC.value: "#FFB74D",
    SemanticRole.DATA_MODEL.value: "#CE93D8",
    SemanticRole.INFRASTRUCTURE.value: "#90A4AE",
    SemanticRole.TESTING.value: "#A5D6A7",
    SemanticRole.CONFIGURATION.value: "#FFCC02",
    SemanticRole.UTILITY.value: "#B0BEC5",
    SemanticRole.GRAPH_ENGINE.value: "#FF8A65",
    SemanticRole.EVENT_PROCESSOR.value: "#F48FB1",
    SemanticRole.PLUGIN_SYSTEM.value: "#80DEEA",
    SemanticRole.UNKNOWN.value: "#616161",
}

_EDGE_COLORS: dict[str, str] = {
    "IMPORTS": "#64B5F6",
    "INHERITS": "#FFB74D",
    "CALLS": "#A5D6A7",
}


class HtmlExporter(IExporter):
    @property
    def format_name(self) -> str:
        return "html"

    def export(self, state: GraphState, output_path: str) -> str:
        cy_nodes: list[dict[str, Any]] = []
        cy_edges: list[dict[str, Any]] = []

        for node in state.nodes.values():
            color = _ROLE_COLORS.get(node.semantic_role.value, "#616161")
            size = max(20, min(80, int(node.importance_score * 120 + 20)))
            cy_nodes.append({
                "data": {
                    "id": node.node_id,
                    "label": node.label,
                    "file_path": node.file_path,
                    "semantic_role": node.semantic_role.value,
                    "traits": [t.value for t in node.traits],
                    "line_count": node.line_count,
                    "importance_score": node.importance_score,
                    "risk_score": node.risk_score,
                    "centrality": node.centrality,
                    "instability": node.instability,
                    "coupling": node.coupling,
                    "classes": node.classes[:10],
                    "functions": node.functions[:10],
                    "color": color,
                    "size": size,
                }
            })

        seen_edges: set[tuple[str, str, str]] = set()
        for edge in state.edges:
            key = (edge.source_id, edge.target_id, edge.relation)
            if key in seen_edges:
                continue
            seen_edges.add(key)
            edge_color = _EDGE_COLORS.get(edge.relation, "#546E7A")
            cy_edges.append({
                "data": {
                    "id": f"{edge.source_id}_{edge.target_id}_{edge.relation}",
                    "source": edge.source_id,
                    "target": edge.target_id,
                    "relation": edge.relation,
                    "weight": edge.weight,
                    "color": edge_color,
                }
            })

        all_roles = list({n["data"]["semantic_role"] for n in cy_nodes})
        metrics_summary = {
            k: v for k, v in state.metrics.items()
            if isinstance(v, (int, float, str))
        }

        graph_json = json.dumps({"nodes": cy_nodes, "edges": cy_edges}, indent=2)
        roles_json = json.dumps(all_roles)
        metrics_json = json.dumps(metrics_summary, indent=2)
        role_colors_json = json.dumps(_ROLE_COLORS)

        html = _DASHBOARD_TEMPLATE.format(
            scan_id=state.scan_id,
            scan_root=state.scan_root,
            node_count=state.node_count(),
            edge_count=state.edge_count(),
            graph_json=graph_json,
            roles_json=roles_json,
            metrics_json=metrics_json,
            role_colors_json=role_colors_json,
        )

        out_file = Path(output_path) / "dashboard.html"
        with open(out_file, "w", encoding="utf-8") as f:
            f.write(html)
        return str(out_file)


_DASHBOARD_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ATOM_PLATFORM — Architecture Dashboard</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.28.1/cytoscape.min.js"></script>
<style>
  :root {{
    --bg: #0d0d1a;
    --surface: #1a1a2e;
    --surface2: #16213e;
    --border: #2a2a4a;
    --accent: #4fc3f7;
    --accent2: #81c784;
    --text: #e0e0e0;
    --text-dim: #9e9e9e;
    --danger: #ef5350;
    --warn: #ffb74d;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: var(--bg); color: var(--text); font-family: 'Segoe UI', system-ui, sans-serif; height: 100vh; display: flex; flex-direction: column; }}
  #header {{ background: var(--surface); border-bottom: 1px solid var(--border); padding: 12px 20px; display: flex; align-items: center; gap: 20px; flex-shrink: 0; }}
  #header h1 {{ font-size: 18px; font-weight: 700; color: var(--accent); letter-spacing: 1px; }}
  #header .meta {{ font-size: 12px; color: var(--text-dim); }}
  #header .stat {{ background: var(--surface2); border: 1px solid var(--border); border-radius: 6px; padding: 4px 12px; font-size: 13px; }}
  #header .stat span {{ color: var(--accent); font-weight: 600; }}
  #main {{ display: flex; flex: 1; overflow: hidden; }}
  #sidebar {{ width: 280px; background: var(--surface); border-right: 1px solid var(--border); display: flex; flex-direction: column; overflow: hidden; flex-shrink: 0; }}
  #controls {{ padding: 12px; border-bottom: 1px solid var(--border); }}
  #controls h3 {{ font-size: 12px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px; }}
  .filter-btn {{ background: var(--surface2); border: 1px solid var(--border); color: var(--text); padding: 4px 10px; border-radius: 4px; font-size: 12px; cursor: pointer; margin: 2px; transition: all 0.15s; }}
  .filter-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
  .filter-btn.active {{ background: var(--accent); color: #000; border-color: var(--accent); }}
  #inspector {{ flex: 1; overflow-y: auto; padding: 12px; }}
  #inspector h3 {{ font-size: 12px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px; }}
  #inspector-content {{ font-size: 12px; }}
  .prop-row {{ display: flex; gap: 8px; margin-bottom: 6px; border-bottom: 1px solid var(--border); padding-bottom: 6px; }}
  .prop-key {{ color: var(--text-dim); min-width: 90px; flex-shrink: 0; }}
  .prop-val {{ color: var(--text); word-break: break-all; }}
  .badge {{ display: inline-block; background: var(--surface2); border: 1px solid var(--border); border-radius: 3px; padding: 2px 6px; font-size: 10px; margin: 1px; }}
  .badge.trait {{ border-color: var(--accent2); color: var(--accent2); }}
  .score-bar {{ height: 4px; background: var(--surface2); border-radius: 2px; margin-top: 3px; }}
  .score-fill {{ height: 100%; border-radius: 2px; }}
  #metrics-panel {{ padding: 12px; border-bottom: 1px solid var(--border); max-height: 180px; overflow-y: auto; }}
  #metrics-panel h3 {{ font-size: 12px; color: var(--text-dim); text-transform: uppercase; letter-spacing: 1px; margin-bottom: 8px; }}
  .metric-row {{ display: flex; justify-content: space-between; font-size: 11px; margin-bottom: 4px; }}
  .metric-key {{ color: var(--text-dim); }}
  .metric-val {{ color: var(--accent); font-weight: 600; }}
  #graph-container {{ flex: 1; position: relative; }}
  #cy {{ width: 100%; height: 100%; }}
  #toolbar {{ position: absolute; top: 12px; right: 12px; display: flex; flex-direction: column; gap: 6px; }}
  .tool-btn {{ background: var(--surface); border: 1px solid var(--border); color: var(--text); width: 36px; height: 36px; border-radius: 6px; cursor: pointer; font-size: 16px; display: flex; align-items: center; justify-content: center; transition: all 0.15s; }}
  .tool-btn:hover {{ border-color: var(--accent); color: var(--accent); }}
  #legend {{ position: absolute; bottom: 12px; left: 12px; background: rgba(26,26,46,0.92); border: 1px solid var(--border); border-radius: 8px; padding: 10px 14px; font-size: 11px; }}
  #legend h4 {{ color: var(--text-dim); margin-bottom: 6px; font-size: 10px; text-transform: uppercase; }}
  .legend-item {{ display: flex; align-items: center; gap: 6px; margin-bottom: 3px; }}
  .legend-dot {{ width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }}
  #search-box {{ width: 100%; background: var(--surface2); border: 1px solid var(--border); color: var(--text); padding: 6px 10px; border-radius: 4px; font-size: 12px; margin-bottom: 8px; }}
  #search-box:focus {{ outline: none; border-color: var(--accent); }}
  .placeholder {{ color: var(--text-dim); font-size: 12px; padding: 20px 0; text-align: center; }}
  ::-webkit-scrollbar {{ width: 5px; }}
  ::-webkit-scrollbar-track {{ background: var(--surface); }}
  ::-webkit-scrollbar-thumb {{ background: var(--border); border-radius: 3px; }}
</style>
</head>
<body>
<div id="header">
  <h1>&#9881; ATOM_PLATFORM</h1>
  <div class="meta">Scan: <code>{scan_id}</code> &nbsp;&mdash;&nbsp; <code>{scan_root}</code></div>
  <div class="stat">Nodes: <span>{node_count}</span></div>
  <div class="stat">Edges: <span>{edge_count}</span></div>
</div>
<div id="main">
  <div id="sidebar">
    <div id="controls">
      <h3>Filter by Role</h3>
      <input id="search-box" type="text" placeholder="Search nodes..." oninput="filterBySearch(this.value)">
      <div id="role-filters"></div>
    </div>
    <div id="metrics-panel">
      <h3>Graph Metrics</h3>
      <div id="metrics-content"></div>
    </div>
    <div id="inspector">
      <h3>Node Inspector</h3>
      <div id="inspector-content"><p class="placeholder">Click a node to inspect it.</p></div>
    </div>
  </div>
  <div id="graph-container">
    <div id="cy"></div>
    <div id="toolbar">
      <button class="tool-btn" title="Fit graph" onclick="cy.fit()">&#8689;</button>
      <button class="tool-btn" title="Zoom in" onclick="cy.zoom(cy.zoom()*1.2)">+</button>
      <button class="tool-btn" title="Zoom out" onclick="cy.zoom(cy.zoom()*0.8)">&minus;</button>
      <button class="tool-btn" title="Reset layout" onclick="runLayout()">&#8635;</button>
    </div>
    <div id="legend">
      <h4>Semantic Roles</h4>
      <div id="legend-items"></div>
    </div>
  </div>
</div>

<script>
const GRAPH_DATA = {graph_json};
const ALL_ROLES = {roles_json};
const METRICS = {metrics_json};
const ROLE_COLORS = {role_colors_json};

let cy;
let activeRoles = new Set(ALL_ROLES);

function initCy() {{
  const stylesheet = [
    {{
      selector: 'node',
      style: {{
        'background-color': 'data(color)',
        'label': 'data(label)',
        'width': 'data(size)',
        'height': 'data(size)',
        'font-size': '10px',
        'color': '#e0e0e0',
        'text-valign': 'bottom',
        'text-halign': 'center',
        'text-margin-y': '4px',
        'text-outline-width': '2px',
        'text-outline-color': '#0d0d1a',
        'border-width': 1,
        'border-color': '#2a2a4a',
        'transition-property': 'border-color border-width',
        'transition-duration': '0.15s',
      }}
    }},
    {{
      selector: 'node:selected',
      style: {{
        'border-width': 3,
        'border-color': '#ffffff',
      }}
    }},
    {{
      selector: 'node.faded',
      style: {{ 'opacity': 0.2 }}
    }},
    {{
      selector: 'edge',
      style: {{
        'width': 'mapData(weight, 0.5, 2, 1, 3)',
        'line-color': 'data(color)',
        'target-arrow-color': 'data(color)',
        'target-arrow-shape': 'triangle',
        'curve-style': 'bezier',
        'opacity': 0.6,
        'label': '',
        'font-size': '9px',
        'color': '#9e9e9e',
        'text-rotation': 'autorotate',
      }}
    }},
    {{
      selector: 'edge:selected',
      style: {{
        'label': 'data(relation)',
        'opacity': 1.0,
        'width': 3,
      }}
    }},
    {{
      selector: 'edge.faded',
      style: {{ 'opacity': 0.05 }}
    }},
  ];

  cy = cytoscape({{
    container: document.getElementById('cy'),
    elements: GRAPH_DATA,
    style: stylesheet,
    layout: {{ name: 'cose', animate: false, randomize: true, nodeRepulsion: 8000, idealEdgeLength: 120, gravity: 1.0 }},
    minZoom: 0.05,
    maxZoom: 4,
  }});

  cy.on('tap', 'node', function(e) {{
    const node = e.target;
    inspectNode(node.data());
    cy.elements().addClass('faded');
    node.removeClass('faded');
    node.connectedEdges().removeClass('faded');
    node.connectedEdges().connectedNodes().removeClass('faded');
  }});

  cy.on('tap', function(e) {{
    if (e.target === cy) {{
      cy.elements().removeClass('faded');
      clearInspector();
    }}
  }});

  cy.on('tap', 'edge', function(e) {{
    const edge = e.target;
    showEdgeInfo(edge.data());
  }});
}}

function runLayout() {{
  cy.layout({{ name: 'cose', animate: true, animationDuration: 600, randomize: false, nodeRepulsion: 8000, idealEdgeLength: 120 }}).run();
}}

function inspectNode(data) {{
  const imp = (data.importance_score * 100).toFixed(1);
  const risk = (data.risk_score * 100).toFixed(1);
  const traitsHtml = data.traits.length
    ? data.traits.map(t => `<span class="badge trait">${{t}}</span>`).join('')
    : '<span class="badge">none</span>';
  const classesHtml = data.classes.length
    ? data.classes.map(c => `<span class="badge">${{c}}</span>`).join('')
    : '—';
  const funcsHtml = data.functions.length
    ? data.functions.map(f => `<span class="badge">${{f}}</span>`).join('')
    : '—';

  document.getElementById('inspector-content').innerHTML = `
    <div class="prop-row"><span class="prop-key">Label</span><span class="prop-val"><strong>${{data.label}}</strong></span></div>
    <div class="prop-row"><span class="prop-key">Role</span><span class="prop-val"><span class="badge" style="border-color:${{ROLE_COLORS[data.semantic_role] || '#666'}};color:${{ROLE_COLORS[data.semantic_role] || '#aaa'}}">${{data.semantic_role}}</span></span></div>
    <div class="prop-row"><span class="prop-key">Traits</span><span class="prop-val">${{traitsHtml}}</span></div>
    <div class="prop-row"><span class="prop-key">Lines</span><span class="prop-val">${{data.line_count}}</span></div>
    <div class="prop-row">
      <span class="prop-key">Importance</span>
      <span class="prop-val">
        ${{imp}}%
        <div class="score-bar"><div class="score-fill" style="width:${{imp}}%;background:#4fc3f7"></div></div>
      </span>
    </div>
    <div class="prop-row">
      <span class="prop-key">Risk</span>
      <span class="prop-val">
        ${{risk}}%
        <div class="score-bar"><div class="score-fill" style="width:${{risk}}%;background:${{data.risk_score > 0.6 ? '#ef5350' : data.risk_score > 0.3 ? '#ffb74d' : '#81c784'}}"></div></div>
      </span>
    </div>
    <div class="prop-row"><span class="prop-key">Centrality</span><span class="prop-val">${{data.centrality.toFixed(4)}}</span></div>
    <div class="prop-row"><span class="prop-key">Instability</span><span class="prop-val">${{data.instability.toFixed(4)}}</span></div>
    <div class="prop-row"><span class="prop-key">Coupling</span><span class="prop-val">${{data.coupling.toFixed(4)}}</span></div>
    <div class="prop-row"><span class="prop-key">Classes</span><span class="prop-val">${{classesHtml}}</span></div>
    <div class="prop-row"><span class="prop-key">Functions</span><span class="prop-val">${{funcsHtml}}</span></div>
    <div class="prop-row"><span class="prop-key">Path</span><span class="prop-val" style="font-size:10px;color:#90a4ae">${{data.file_path}}</span></div>
  `;
}}

function showEdgeInfo(data) {{
  document.getElementById('inspector-content').innerHTML = `
    <div class="prop-row"><span class="prop-key">Relation</span><span class="prop-val"><strong>${{data.relation}}</strong></span></div>
    <div class="prop-row"><span class="prop-key">Weight</span><span class="prop-val">${{data.weight}}</span></div>
    <div class="prop-row"><span class="prop-key">From</span><span class="prop-val" style="font-size:10px">${{data.source}}</span></div>
    <div class="prop-row"><span class="prop-key">To</span><span class="prop-val" style="font-size:10px">${{data.target}}</span></div>
  `;
}}

function clearInspector() {{
  document.getElementById('inspector-content').innerHTML = '<p class="placeholder">Click a node to inspect it.</p>';
}}

function filterByRole(role, btn) {{
  if (activeRoles.has(role)) {{
    activeRoles.delete(role);
    btn.classList.remove('active');
  }} else {{
    activeRoles.add(role);
    btn.classList.add('active');
  }}
  cy.nodes().forEach(n => {{
    if (activeRoles.has(n.data('semantic_role'))) {{
      n.style('display', 'element');
    }} else {{
      n.style('display', 'none');
    }}
  }});
}}

function filterBySearch(query) {{
  const q = query.toLowerCase().trim();
  if (!q) {{
    cy.nodes().style('display', 'element');
    return;
  }}
  cy.nodes().forEach(n => {{
    const label = n.data('label').toLowerCase();
    const role = n.data('semantic_role').toLowerCase();
    n.style('display', (label.includes(q) || role.includes(q)) ? 'element' : 'none');
  }});
}}

function buildRoleFilters() {{
  const container = document.getElementById('role-filters');
  ALL_ROLES.forEach(role => {{
    const btn = document.createElement('button');
    btn.className = 'filter-btn active';
    btn.textContent = role.replace('_', ' ');
    btn.style.borderColor = ROLE_COLORS[role] || '#666';
    btn.onclick = () => filterByRole(role, btn);
    container.appendChild(btn);
  }});
}}

function buildMetrics() {{
  const container = document.getElementById('metrics-content');
  const rows = [];
  for (const [k, v] of Object.entries(METRICS)) {{
    if (typeof v === 'number' || typeof v === 'string') {{
      rows.push(`<div class="metric-row"><span class="metric-key">${{k}}</span><span class="metric-val">${{typeof v === 'number' ? v.toFixed(4) : v}}</span></div>`);
    }}
  }}
  container.innerHTML = rows.join('') || '<p class="placeholder">No metrics.</p>';
}}

function buildLegend() {{
  const container = document.getElementById('legend-items');
  for (const [role, color] of Object.entries(ROLE_COLORS)) {{
    container.innerHTML += `<div class="legend-item"><div class="legend-dot" style="background:${{color}}"></div><span style="color:#ccc;font-size:10px">${{role.replace('_',' ')}}</span></div>`;
  }}
}}

window.addEventListener('DOMContentLoaded', () => {{
  initCy();
  buildRoleFilters();
  buildMetrics();
  buildLegend();
}});
</script>
</body>
</html>
"""
