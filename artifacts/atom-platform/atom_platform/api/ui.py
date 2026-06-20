"""ATOM_PLATFORM browser dashboard — single-file SPA served at /ui."""

UI_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ATOM_PLATFORM</title>
<script src="https://cdnjs.cloudflare.com/ajax/libs/cytoscape/3.28.1/cytoscape.min.js"
        integrity="sha512-IFLq08DVW0VdgkA5I0AZ2kAGNFNkH4vFBj+0YUEnKg8xptzpKpgz8xzFrHbKHFuXIeJbGTQPFfUCsF/CfkUQ=="
        crossorigin="anonymous" referrerpolicy="no-referrer"></script>
<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

:root {
  --bg:         #0d1117;
  --bg2:        #161b22;
  --bg3:        #1c2128;
  --border:     #30363d;
  --text:       #e6edf3;
  --text2:      #8b949e;
  --text3:      #6e7681;
  --accent:     #58a6ff;
  --green:      #3fb950;
  --orange:     #d29922;
  --red:        #f85149;
  --purple:     #bc8cff;
  --cyan:       #39d0c8;
  --radius:     6px;

  --role-api:    #3b82f6;
  --role-svc:    #22c55e;
  --role-data:   #a855f7;
  --role-infra:  #f97316;
  --role-cfg:    #eab308;
  --role-test:   #64748b;
  --role-graph:  #06b6d4;
  --role-event:  #ef4444;
  --role-plugin: #ec4899;
  --role-core:   #84cc16;
  --role-util:   #94a3b8;
  --role-unk:    #374151;
}

html, body { height: 100%; overflow: hidden; background: var(--bg); color: var(--text); font-family: 'Segoe UI', system-ui, sans-serif; font-size: 13px; }

/* ── Layout ────────────────────────────────────────────────────────── */
#app { display: grid; grid-template-rows: 52px 1fr; height: 100vh; }

header {
  display: flex; align-items: center; gap: 12px;
  padding: 0 16px; background: var(--bg2); border-bottom: 1px solid var(--border);
  z-index: 10;
}
header .logo { font-size: 15px; font-weight: 700; letter-spacing: .5px; color: var(--accent); }
header .logo span { color: var(--text2); font-weight: 400; font-size: 12px; margin-left: 6px; }
#status-badge {
  margin-left: auto; padding: 3px 10px; border-radius: 12px; font-size: 11px;
  font-weight: 600; letter-spacing: .4px; text-transform: uppercase;
  background: var(--bg3); border: 1px solid var(--border); color: var(--text2);
}
#status-badge.scanning { background: #1c3358; border-color: #3b82f6; color: #93c5fd; }
#status-badge.complete { background: #0d2a1c; border-color: #22c55e; color: #86efac; }
#status-badge.error    { background: #2d1515; border-color: #f85149; color: #fca5a5; }

#main { display: grid; grid-template-columns: 300px 1fr 340px; overflow: hidden; }

/* ── Panels ─────────────────────────────────────────────────────────── */
.panel {
  background: var(--bg2); border-right: 1px solid var(--border);
  display: flex; flex-direction: column; overflow: hidden;
}
.panel:last-child { border-right: none; border-left: 1px solid var(--border); }

.panel-section { padding: 14px 14px 10px; border-bottom: 1px solid var(--border); }
.panel-section:last-child { border-bottom: none; flex: 1; overflow: hidden; display: flex; flex-direction: column; }
.panel-title { font-size: 10px; font-weight: 700; letter-spacing: 1px; text-transform: uppercase; color: var(--text3); margin-bottom: 10px; }

/* ── Scan Input ──────────────────────────────────────────────────────── */
#path-input {
  width: 100%; padding: 7px 10px; background: var(--bg3); border: 1px solid var(--border);
  border-radius: var(--radius); color: var(--text); font-size: 12px; font-family: 'Courier New', monospace;
  outline: none; transition: border-color .15s;
}
#path-input:focus { border-color: var(--accent); }

#scan-btn {
  width: 100%; margin-top: 8px; padding: 8px; background: var(--accent); color: #0d1117;
  border: none; border-radius: var(--radius); font-size: 12px; font-weight: 700;
  cursor: pointer; transition: opacity .15s;
}
#scan-btn:hover:not(:disabled) { opacity: .88; }
#scan-btn:disabled { opacity: .4; cursor: not-allowed; }

#scan-progress { margin-top: 8px; font-size: 11px; color: var(--text2); min-height: 16px; }

/* ── Metrics ─────────────────────────────────────────────────────────── */
#metrics-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
.metric-card {
  background: var(--bg3); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 10px; text-align: center;
}
.metric-val { font-size: 20px; font-weight: 700; color: var(--accent); line-height: 1.2; }
.metric-lbl { font-size: 10px; color: var(--text3); margin-top: 2px; text-transform: uppercase; letter-spacing: .5px; }

/* ── Legend ──────────────────────────────────────────────────────────── */
#legend { padding: 10px 14px; border-top: 1px solid var(--border); }
.legend-row { display: flex; align-items: center; gap: 6px; margin-bottom: 4px; font-size: 11px; color: var(--text2); }
.legend-dot { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }

/* ── Graph ───────────────────────────────────────────────────────────── */
#graph-wrap { background: var(--bg); position: relative; overflow: hidden; }
#cy { width: 100%; height: 100%; }

#graph-controls {
  position: absolute; top: 10px; right: 10px; display: flex; flex-direction: column; gap: 6px; z-index: 5;
}
.ctrl-btn {
  padding: 5px 10px; background: var(--bg2); border: 1px solid var(--border);
  border-radius: var(--radius); color: var(--text2); font-size: 11px; cursor: pointer;
  transition: color .15s, border-color .15s;
}
.ctrl-btn:hover { color: var(--text); border-color: var(--accent); }
#layout-select {
  padding: 5px 8px; background: var(--bg2); border: 1px solid var(--border);
  border-radius: var(--radius); color: var(--text2); font-size: 11px; cursor: pointer; outline: none;
}

#graph-empty {
  position: absolute; inset: 0; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 8px; pointer-events: none;
}
#graph-empty .empty-icon { font-size: 48px; opacity: .15; }
#graph-empty .empty-text { font-size: 13px; color: var(--text3); }

/* ── Inspector ───────────────────────────────────────────────────────── */
#inspector-content { flex: 1; overflow-y: auto; padding: 12px 14px; }
#inspector-empty { text-align: center; padding: 30px 0; color: var(--text3); font-size: 12px; }

.insp-label { font-size: 10px; text-transform: uppercase; letter-spacing: .8px; color: var(--text3); margin-top: 12px; margin-bottom: 4px; }
.insp-label:first-child { margin-top: 0; }
.insp-value { color: var(--text); font-size: 12px; word-break: break-all; }
.insp-role {
  display: inline-block; padding: 2px 8px; border-radius: 10px;
  font-size: 11px; font-weight: 600; color: #fff;
}

.trait-badge {
  display: inline-block; padding: 2px 7px; margin: 2px; border-radius: 10px;
  font-size: 10px; font-weight: 600; background: var(--bg3); border: 1px solid var(--border);
  color: var(--text2);
}

.score-bar-wrap { background: var(--bg3); border-radius: 3px; height: 6px; overflow: hidden; margin-top: 3px; }
.score-bar { height: 100%; border-radius: 3px; transition: width .3s; }

.explain-trace { margin-top: 4px; }
.trace-item {
  background: var(--bg3); border: 1px solid var(--border); border-radius: var(--radius);
  padding: 8px; margin-bottom: 6px; font-size: 11px;
}
.trace-rule { font-weight: 700; color: var(--accent); margin-bottom: 3px; }
.trace-evidence { color: var(--text2); }
.trace-conf { float: right; color: var(--green); font-weight: 600; }

/* ── Event Console ───────────────────────────────────────────────────── */
#event-log {
  flex: 1; overflow-y: auto; padding: 8px; font-family: 'Courier New', monospace;
  font-size: 11px; background: var(--bg);
}
.evt { display: flex; gap: 8px; padding: 3px 4px; border-radius: 3px; margin-bottom: 2px; line-height: 1.5; }
.evt:hover { background: var(--bg3); }
.evt-ts { color: var(--text3); flex-shrink: 0; width: 78px; }
.evt-type { flex-shrink: 0; width: 130px; font-weight: 700; }
.evt-body { color: var(--text2); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.evt-SCAN_STARTED    .evt-type { color: var(--accent); }
.evt-SCAN_COMPLETED  .evt-type { color: var(--green); }
.evt-FILE_PARSED     .evt-type { color: #7ee787; }
.evt-NODE_DISCOVERED .evt-type { color: var(--purple); }
.evt-TRAIT_ASSIGNED  .evt-type { color: #ffa657; }
.evt-SEMANTIC_CLASSIFIED .evt-type { color: var(--cyan); }
.evt-GRAPH_BUILT     .evt-type { color: var(--green); }
.evt-GRAPH_UPDATED   .evt-type { color: var(--cyan); }
.evt-IMPORT_DETECTED .evt-type { color: #f0883e; }
.evt-SCAN_ERROR      .evt-type { color: var(--red); }
.evt-CACHE_HIT       .evt-type { color: var(--text3); }
.evt-CACHE_MISS      .evt-type { color: var(--text3); }
.evt-EXPORT_GENERATED .evt-type { color: var(--green); }
.evt-METRIC_COMPUTED .evt-type { color: var(--purple); }
.evt-PLUGIN_LOADED   .evt-type { color: var(--orange); }
.evt-PING            .evt-type { color: var(--text3); }

#ws-status {
  padding: 5px 14px; font-size: 10px; color: var(--text3);
  border-top: 1px solid var(--border); display: flex; align-items: center; gap: 5px;
}
.ws-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--text3); }
.ws-dot.connected { background: var(--green); box-shadow: 0 0 4px var(--green); }
.ws-dot.error { background: var(--red); }

/* ── Scrollbars ──────────────────────────────────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border); border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #484f58; }
</style>
</head>
<body>
<div id="app">

  <header>
    <div class="logo">ATOM_PLATFORM <span>Architecture Intelligence Engine</span></div>
    <div id="status-badge">IDLE</div>
  </header>

  <div id="main">

    <!-- LEFT PANEL -->
    <div class="panel">
      <div class="panel-section">
        <div class="panel-title">Scan Target</div>
        <input id="path-input" type="text" placeholder="demo/sample_repo"
               value="demo/sample_repo" autocomplete="off" spellcheck="false" />
        <button id="scan-btn" onclick="startScan()">▶ Run Scan</button>
        <div id="scan-progress"></div>
      </div>

      <div class="panel-section" id="metrics-section">
        <div class="panel-title">Graph Metrics</div>
        <div id="metrics-grid">
          <div class="metric-card"><div class="metric-val" id="m-nodes">—</div><div class="metric-lbl">Nodes</div></div>
          <div class="metric-card"><div class="metric-val" id="m-edges">—</div><div class="metric-lbl">Edges</div></div>
          <div class="metric-card"><div class="metric-val" id="m-density">—</div><div class="metric-lbl">Density</div></div>
          <div class="metric-card"><div class="metric-val" id="m-comp">—</div><div class="metric-lbl">Components</div></div>
          <div class="metric-card"><div class="metric-val" id="m-avg-imp">—</div><div class="metric-lbl">Avg Importance</div></div>
          <div class="metric-card"><div class="metric-val" id="m-avg-risk">—</div><div class="metric-lbl">Avg Risk</div></div>
        </div>
        <div id="role-dist" style="margin-top:10px;display:none">
          <div class="panel-title" style="margin-bottom:6px">Role Distribution</div>
          <div id="role-dist-bars"></div>
        </div>
        <div id="trait-dist" style="margin-top:8px;display:none">
          <div class="panel-title" style="margin-bottom:6px">Trait Distribution</div>
          <div id="trait-dist-bars"></div>
        </div>
      </div>

      <div id="legend">
        <div class="panel-title" style="margin-bottom:8px">Role Legend</div>
        <div id="legend-items"></div>
      </div>
    </div>

    <!-- CENTER: GRAPH -->
    <div id="graph-wrap">
      <div id="cy"></div>
      <div id="graph-empty">
        <div class="empty-icon">⬡</div>
        <div class="empty-text">Run a scan to visualize the architecture graph</div>
      </div>
      <div id="graph-controls">
        <select id="layout-select" onchange="applyLayout(this.value)">
          <option value="cose">Force (cose)</option>
          <option value="breadthfirst">Hierarchy</option>
          <option value="circle">Circle</option>
          <option value="grid">Grid</option>
          <option value="concentric">Concentric</option>
        </select>
        <button class="ctrl-btn" onclick="cy && cy.fit()">⊕ Fit</button>
        <button class="ctrl-btn" onclick="cy && cy.zoom(cy.zoom() * 1.25)">＋ Zoom</button>
        <button class="ctrl-btn" onclick="cy && cy.zoom(cy.zoom() * 0.8)">－ Zoom</button>
        <button class="ctrl-btn" onclick="cy && cy.reset()">⌂ Reset</button>
      </div>
    </div>

    <!-- RIGHT PANEL -->
    <div class="panel">
      <div class="panel-section" style="flex:0 0 auto; max-height:55%; overflow:hidden; display:flex; flex-direction:column;">
        <div class="panel-title">Node Inspector</div>
        <div id="inspector-content">
          <div id="inspector-empty">Click a node in the graph<br>to inspect its details</div>
        </div>
      </div>

      <div class="panel-section" style="flex:1; overflow:hidden; display:flex; flex-direction:column; border-bottom:none;">
        <div class="panel-title">Event Console</div>
        <div id="event-log"></div>
        <div id="ws-status">
          <div class="ws-dot" id="ws-dot"></div>
          <span id="ws-label">Disconnected</span>
        </div>
      </div>
    </div>

  </div>
</div>

<script>
'use strict';

// ─── Constants ──────────────────────────────────────────────────────────────

const ROLE_COLORS = {
  API_LAYER:    '#3b82f6',
  SERVICE_LAYER:'#22c55e',
  DATA_MODEL:   '#a855f7',
  INFRASTRUCTURE:'#f97316',
  CONFIGURATION:'#eab308',
  TESTING:      '#64748b',
  GRAPH_ENGINE: '#06b6d4',
  EVENT_PROCESSOR:'#ef4444',
  PLUGIN_SYSTEM:'#ec4899',
  CORE_LOGIC:   '#84cc16',
  UTILITY:      '#94a3b8',
  UNKNOWN:      '#374151',
};

function roleColor(role) { return ROLE_COLORS[role] || ROLE_COLORS.UNKNOWN; }

// ─── State ───────────────────────────────────────────────────────────────────

let cy        = null;
let ws        = null;
let wsRetry   = null;
let scanId    = null;
let pollTimer = null;
let status    = 'idle';

// ─── Legend ──────────────────────────────────────────────────────────────────

function buildLegend() {
  const el = document.getElementById('legend-items');
  el.innerHTML = Object.entries(ROLE_COLORS).map(([role, color]) =>
    `<div class="legend-row">
      <div class="legend-dot" style="background:${color}"></div>
      <span>${role.replace(/_/g,' ')}</span>
    </div>`
  ).join('');
}

// ─── Status badge ─────────────────────────────────────────────────────────────

function setStatus(s, label) {
  status = s;
  const el = document.getElementById('status-badge');
  el.className = s;
  el.textContent = label || s.toUpperCase();
}

// ─── Scan ─────────────────────────────────────────────────────────────────────

async function startScan() {
  const path = document.getElementById('path-input').value.trim();
  if (!path) { alert('Enter a repository path'); return; }

  document.getElementById('scan-btn').disabled = true;
  setStatus('scanning', 'SCANNING');
  setScanProgress('Starting scan…');
  clearGraph();

  try {
    const res = await fetch('/api/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ root_path: path }),
    });
    if (!res.ok) {
      const err = await res.json();
      throw new Error(err.detail || res.statusText);
    }
    const data = await res.json();
    scanId = data.scan_id;
    logEvent('system', 'SCAN_STARTED', `scan_id=${scanId}  path=${path}`);
    connectWS();
    pollScanStatus();
  } catch (e) {
    setStatus('error', 'ERROR');
    setScanProgress('Error: ' + e.message);
    document.getElementById('scan-btn').disabled = false;
  }
}

function setScanProgress(msg) {
  document.getElementById('scan-progress').textContent = msg;
}

// ─── Poll scan status ─────────────────────────────────────────────────────────

function pollScanStatus() {
  if (pollTimer) clearTimeout(pollTimer);
  pollTimer = setTimeout(async () => {
    if (!scanId) return;
    try {
      const res = await fetch(`/api/scan/${scanId}`);
      const data = await res.json();
      if (data.status === 'complete') {
        setScanProgress(`✓ Scanned ${data.files_scanned} files · ${data.node_count} nodes · ${data.edge_count} edges · ${data.duration_seconds?.toFixed(2)}s`);
        setStatus('complete', 'COMPLETE');
        document.getElementById('scan-btn').disabled = false;
        await loadGraph();
        await loadMetrics();
      } else if (data.status === 'error') {
        setScanProgress('Error: ' + (data.error || 'unknown'));
        setStatus('error', 'ERROR');
        document.getElementById('scan-btn').disabled = false;
      } else {
        pollScanStatus(); // still running
      }
    } catch (e) {
      pollScanStatus(); // retry
    }
  }, 600);
}

// ─── WebSocket ────────────────────────────────────────────────────────────────

function connectWS() {
  if (ws) { try { ws.close(); } catch(_) {} }
  const proto = location.protocol === 'https:' ? 'wss:' : 'ws:';
  const url = `${proto}//${location.host}/ws/events`;
  ws = new WebSocket(url);

  ws.onopen = () => {
    setWsStatus('connected', 'Live · /ws/events');
  };

  ws.onmessage = (msg) => {
    try {
      const evt = JSON.parse(msg.data);
      const type = evt.event_type || 'UNKNOWN';
      if (type === 'PING') return;
      const payload = evt.payload || {};
      const body = summarisePayload(type, payload);
      logEvent(evt.source || '', type, body);

      // Re-render graph on GRAPH_BUILT
      if (type === 'GRAPH_BUILT' || type === 'SCAN_COMPLETED') {
        loadGraph();
        loadMetrics();
      }
    } catch(_) {}
  };

  ws.onerror  = () => setWsStatus('error', 'Connection error');
  ws.onclose  = () => {
    setWsStatus('', 'Disconnected');
    // auto-reconnect while scanning
    if (status === 'scanning') {
      wsRetry = setTimeout(connectWS, 2000);
    }
  };
}

function setWsStatus(cls, label) {
  const dot = document.getElementById('ws-dot');
  const lbl = document.getElementById('ws-label');
  dot.className = 'ws-dot ' + (cls || '');
  lbl.textContent = label;
}

// ─── Event console ────────────────────────────────────────────────────────────

function summarisePayload(type, payload) {
  if (type === 'FILE_PARSED')   return payload.file_path ? `${shorten(payload.file_path)} (${payload.language || ''})` : JSON.stringify(payload).slice(0,80);
  if (type === 'TRAIT_ASSIGNED')return `${shorten(payload.file_path||'')}  trait=${payload.trait||''}`;
  if (type === 'SEMANTIC_CLASSIFIED') return `${shorten(payload.file_path||'')}  role=${payload.role||''}`;
  if (type === 'GRAPH_BUILT')   return `nodes=${payload.node_count||'?'}  edges=${payload.edge_count||'?'}`;
  if (type === 'METRIC_COMPUTED') return `${payload.metric||''}=${payload.value||''}`;
  if (type === 'CACHE_HIT')     return `layer=${payload.layer||''}`;
  if (type === 'CACHE_MISS')    return `layer=${payload.layer||''}`;
  if (type === 'EXPORT_GENERATED') return `${payload.format||payload.fmt||''}  →  ${shorten(payload.path||'')}`;
  return JSON.stringify(payload).slice(0, 100);
}

function shorten(path) {
  const parts = path.replace(/\\/g,'/').split('/');
  return parts.slice(-2).join('/');
}

let evtCount = 0;
function logEvent(source, type, body) {
  const log = document.getElementById('event-log');
  const ts = new Date().toLocaleTimeString('en', { hour12:false, hour:'2-digit', minute:'2-digit', second:'2-digit' });
  const div = document.createElement('div');
  div.className = `evt evt-${type}`;
  div.innerHTML = `<span class="evt-ts">${ts}</span><span class="evt-type">${type}</span><span class="evt-body">${escHtml(body)}</span>`;
  log.appendChild(div);
  evtCount++;
  // Keep at most 500 events
  if (evtCount > 500) { log.removeChild(log.firstChild); evtCount--; }
  log.scrollTop = log.scrollHeight;
}

function escHtml(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
}

// ─── Load Graph ───────────────────────────────────────────────────────────────

async function loadGraph() {
  try {
    const [nodesRes, edgesRes] = await Promise.all([
      fetch('/api/graph/nodes?limit=500'),
      fetch('/api/graph/edges?limit=2000'),
    ]);
    if (!nodesRes.ok || !edgesRes.ok) return;
    const { nodes } = await nodesRes.json();
    const { edges } = await edgesRes.json();
    renderGraph(nodes, edges);
  } catch(e) {
    console.error('loadGraph error', e);
  }
}

// ─── Cytoscape render ─────────────────────────────────────────────────────────

function clearGraph() {
  if (cy) { cy.destroy(); cy = null; }
  document.getElementById('graph-empty').style.display = 'flex';
}

function renderGraph(nodes, edges) {
  document.getElementById('graph-empty').style.display = 'none';

  const elements = [
    ...nodes.map(n => ({
      data: {
        id:         n.node_id,
        label:      n.label,
        role:       n.semantic_role,
        traits:     n.traits || [],
        importance: n.importance_score,
        risk:       n.risk_score,
        centrality: n.centrality,
        instability:n.instability,
        coupling:   n.coupling,
        file_path:  n.file_path,
        language:   n.language,
        kind:       n.kind,
        line_count: n.line_count,
        classes:    n.classes || [],
        functions:  n.functions || [],
        imports:    n.imports || [],
        color:      roleColor(n.semantic_role),
        size:       20 + Math.round((n.importance_score || 0) * 30),
      }
    })),
    ...edges
      .filter(e => e.source_id !== e.target_id)
      .map(e => ({
        data: {
          id:     `${e.source_id}__${e.target_id}`,
          source: e.source_id,
          target: e.target_id,
          type:   e.relation,
          weight: e.weight,
        }
      })),
  ];

  if (cy) cy.destroy();

  cy = cytoscape({
    container: document.getElementById('cy'),
    elements,
    style: [
      {
        selector: 'node',
        style: {
          'background-color':   'data(color)',
          'border-color':       '#30363d',
          'border-width':       1.5,
          'width':              'data(size)',
          'height':             'data(size)',
          'label':              'data(label)',
          'font-size':          10,
          'font-family':        "'Courier New', monospace",
          'color':              '#e6edf3',
          'text-valign':        'bottom',
          'text-halign':        'center',
          'text-margin-y':      4,
          'text-outline-width': 2,
          'text-outline-color': '#0d1117',
          'min-zoomed-font-size': 8,
          'overlay-padding':    4,
        }
      },
      {
        selector: 'node:selected',
        style: {
          'border-color': '#58a6ff',
          'border-width':  3,
          'overlay-color':'#58a6ff',
          'overlay-opacity': 0.12,
        }
      },
      {
        selector: 'edge',
        style: {
          'width':              1.5,
          'line-color':         '#30363d',
          'target-arrow-color': '#484f58',
          'target-arrow-shape':'triangle',
          'curve-style':        'bezier',
          'arrow-scale':        0.8,
          'opacity':            0.65,
        }
      },
      {
        selector: 'edge:selected',
        style: {
          'line-color':   '#58a6ff',
          'opacity':      1,
          'width':        2,
        }
      },
      {
        selector: 'edge[type = "INHERITS"]',
        style: { 'line-color': '#a855f7', 'target-arrow-color': '#a855f7', 'line-style': 'dashed' }
      },
      {
        selector: 'edge[type = "CALLS"]',
        style: { 'line-color': '#22c55e', 'target-arrow-color': '#22c55e' }
      },
    ],
    layout: { name: 'cose', animate: true, animationDuration: 600, randomize: false, nodeRepulsion: 4096, padding: 40 },
    minZoom: 0.1,
    maxZoom: 5,
    wheelSensitivity: 0.3,
  });

  cy.on('tap', 'node', e => inspectNode(e.target.data()));
  cy.on('tap', evt  => { if (evt.target === cy) clearInspector(); });
}

function applyLayout(name) {
  if (!cy) return;
  const opts = { name, animate: true, animationDuration: 500, padding: 40, fit: true };
  if (name === 'cose') { opts.nodeRepulsion = 4096; opts.randomize = false; }
  if (name === 'breadthfirst') { opts.directed = true; opts.spacingFactor = 1.4; }
  if (name === 'concentric') { opts.concentric = n => n.data('importance') * 100; opts.levelWidth = () => 2; }
  cy.layout(opts).run();
}

// ─── Node Inspector ───────────────────────────────────────────────────────────

async function inspectNode(data) {
  const ic = document.getElementById('inspector-content');

  const imp  = (data.importance || 0);
  const risk = (data.risk       || 0);
  const impColor  = imp  > .7 ? '#58a6ff' : imp  > .4 ? '#d29922' : '#22c55e';
  const riskColor = risk > .7 ? '#f85149' : risk > .4 ? '#d29922' : '#22c55e';

  ic.innerHTML = `
    <div class="insp-label">Label</div>
    <div class="insp-value" style="font-family:monospace;font-size:13px;font-weight:700">${escHtml(data.label)}</div>

    <div class="insp-label">Semantic Role</div>
    <div><span class="insp-role" style="background:${roleColor(data.role)}">${data.role}</span></div>

    <div class="insp-label">Traits</div>
    <div>${(data.traits||[]).map(t=>`<span class="trait-badge">${t.replace(/_/g,' ')}</span>`).join('') || '<span style="color:var(--text3)">none</span>'}</div>

    <div class="insp-label">Importance</div>
    <div style="color:${impColor};font-weight:700;font-size:15px">${imp.toFixed(4)}</div>
    <div class="score-bar-wrap"><div class="score-bar" style="width:${imp*100}%;background:${impColor}"></div></div>

    <div class="insp-label">Risk</div>
    <div style="color:${riskColor};font-weight:700;font-size:15px">${risk.toFixed(4)}</div>
    <div class="score-bar-wrap"><div class="score-bar" style="width:${risk*100}%;background:${riskColor}"></div></div>

    <div class="insp-label">Graph Position</div>
    <div style="font-size:11px;color:var(--text2);display:grid;grid-template-columns:1fr 1fr;gap:4px;margin-top:2px">
      <div>Centrality <strong style="color:var(--text)">${(data.centrality||0).toFixed(4)}</strong></div>
      <div>Instability <strong style="color:var(--text)">${(data.instability||0).toFixed(4)}</strong></div>
      <div>Coupling <strong style="color:var(--text)">${(data.coupling||0).toFixed(4)}</strong></div>
      <div>Lines <strong style="color:var(--text)">${data.line_count||0}</strong></div>
    </div>

    <div class="insp-label">File</div>
    <div class="insp-value" style="font-family:monospace;font-size:10px;color:var(--text2)">${escHtml(data.file_path||'')}</div>

    <div class="insp-label" style="margin-top:14px">Explainability
      <span style="font-size:9px;color:var(--text3);float:right;font-weight:400;letter-spacing:0">loading…</span>
    </div>
    <div class="explain-trace" id="explain-trace"><div style="color:var(--text3);font-size:11px">Fetching trace…</div></div>
  `;

  // fetch explain async
  try {
    const res = await fetch(`/api/explain/${data.id}`);
    if (res.ok) {
      const ex = await res.json();
      renderExplain(ex);
    }
  } catch(e) {
    const t = document.getElementById('explain-trace');
    if (t) t.innerHTML = '<div style="color:var(--red);font-size:11px">Failed to load trace</div>';
  }
}

function renderExplain(ex) {
  const el = document.getElementById('explain-trace');
  if (!el) return;
  const allTrace = [...(ex.classification_trace||[]), ...(ex.trait_trace||[])];
  if (!allTrace.length) {
    el.innerHTML = '<div style="color:var(--text3);font-size:11px">No trace available</div>';
    return;
  }
  el.innerHTML = allTrace.map(t => `
    <div class="trace-item">
      <div class="trace-rule">${escHtml(t.rule_id||'rule')}
        <span class="trace-conf">${((t.confidence||0)*100).toFixed(0)}%</span>
      </div>
      <div class="trace-evidence">${escHtml((t.evidence||[]).join(', '))} · <em>${escHtml(t.heuristic||'')}</em></div>
    </div>
  `).join('');
  // update loading label
  const hdr = document.querySelector('#inspector-content .insp-label:last-of-type span');
  if (hdr) hdr.textContent = `${allTrace.length} rules`;
}

function clearInspector() {
  document.getElementById('inspector-content').innerHTML =
    '<div id="inspector-empty">Click a node in the graph<br>to inspect its details</div>';
}

// ─── Metrics ──────────────────────────────────────────────────────────────────

async function loadMetrics() {
  try {
    const res = await fetch('/api/metrics');
    if (!res.ok) return;
    const m = await res.json();
    set('m-nodes',   m.node_count   ?? '—');
    set('m-edges',   m.edge_count   ?? '—');
    set('m-density', m.density      != null ? m.density.toFixed(4)   : '—');
    set('m-comp',    m.connected_components ?? '—');
    set('m-avg-imp', m.avg_importance != null ? m.avg_importance.toFixed(3) : '—');
    set('m-avg-risk',m.avg_risk      != null ? m.avg_risk.toFixed(3)      : '—');

    if (m.role_distribution && Object.keys(m.role_distribution).length) {
      renderDistBars('role-dist', 'role-dist-bars', m.role_distribution, roleColor);
    }
    if (m.trait_distribution && Object.keys(m.trait_distribution).length) {
      renderDistBars('trait-dist', 'trait-dist-bars', m.trait_distribution, () => '#58a6ff');
    }
  } catch(e) { console.error('loadMetrics', e); }
}

function renderDistBars(wrapId, barsId, dist, colorFn) {
  const wrap = document.getElementById(wrapId);
  const el   = document.getElementById(barsId);
  if (!wrap || !el) return;
  const total = Object.values(dist).reduce((a,b) => a+b, 0);
  const sorted = Object.entries(dist).sort((a,b) => b[1]-a[1]);
  el.innerHTML = sorted.map(([key, count]) => {
    const pct = total ? (count/total*100).toFixed(0) : 0;
    const color = colorFn(key);
    return `<div style="margin-bottom:5px">
      <div style="display:flex;justify-content:space-between;font-size:10px;color:var(--text2);margin-bottom:2px">
        <span>${key.replace(/_/g,' ')}</span><span style="color:var(--text3)">${count}</span>
      </div>
      <div style="background:var(--bg3);border-radius:3px;height:5px;overflow:hidden">
        <div style="width:${pct}%;height:100%;background:${color};border-radius:3px;transition:width .4s"></div>
      </div>
    </div>`;
  }).join('');
  wrap.style.display = 'block';
}

function set(id, val) {
  const el = document.getElementById(id);
  if (el) el.textContent = val;
}

// ─── Init ─────────────────────────────────────────────────────────────────────

buildLegend();

// Auto-load if a previous scan result exists in the server
(async () => {
  try {
    const res = await fetch('/api/metrics');
    if (res.ok) {
      const m = await res.json();
      if (m.node_count > 0) {
        setStatus('complete', 'LOADED');
        await loadGraph();
        await loadMetrics();
        setScanProgress(`Graph loaded: ${m.node_count} nodes · ${m.edge_count} edges`);
      }
    }
  } catch(_) {}
})();
</script>
</body>
</html>
"""
