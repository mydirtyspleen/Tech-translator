import React, { useState, useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'motion/react';
import { 
  Database, 
  Share2, 
  Cpu, 
  Zap, 
  Search, 
  Loader2, 
  ChevronRight,
  Layers,
  Lightbulb,
  ArrowRight,
  Wand2,
  Boxes,
  Code2,
  FileText,
  Copy,
  Check,
  Terminal,
  Activity,
  Scan,
  Smartphone,
  Download,
  Upload,
  Settings,
  Play,
  History,
  Network,
  Plus,
  Key,
  Globe,
  Shield,
  Trash2,
  ExternalLink,
  Sliders,
  AppWindow,
  Briefcase,
  GitBranch,
  Flame,
  AlertTriangle,
  Info
} from 'lucide-react';
import { MastermindResponse, ExternalTool, Theme, UserSettings } from './types';

function cn(...inputs: any[]) {
  return inputs.filter(Boolean).join(' ');
}

type Tab = 'dashboard' | 'scanner' | 'translator' | 'atom' | 'registry' | 'overlay' | 'marketplace' | 'settings';

const DEFAULT_THEMES: Theme[] = [
  {
    id: 'emerald-dark',
    name: 'Emerald Dark v3',
    colors: {
      bg: '#050505',
      sidebar: '#0a0a0a',
      primary: '#10b981',
      accent: '#3b82f6',
      text: '#ffffff',
      border: 'rgba(255, 255, 255, 0.08)'
    }
  },
  {
    id: 'cyberpunk',
    name: 'Neo Cyberpunk',
    colors: {
      bg: '#0c0714',
      sidebar: '#030107',
      primary: '#ec4899',
      accent: '#06b6d4',
      text: '#f8fafc',
      border: 'rgba(236, 72, 153, 0.15)'
    }
  }
];

// Phase 6 Marketplace Catalog
export interface MarketplaceItem {
  id: string;
  category: 'Modules' | 'Templates' | 'Agents' | 'Workflows' | 'Schemas' | 'Connectors' | 'Tool Packs' | 'Knowledge Packs' | 'Generated Products';
  name: string;
  description: string;
  version: string;
  tags: string[];
  complexity: 'Low' | 'Medium' | 'High';
}

const MARKET_ITEMS: MarketplaceItem[] = [
  { id: 'm-dep', category: 'Modules', name: 'Dependency Engine Wrapper', description: 'Real-time multi-lockfile analysis module (NPM, Gem, Cargo, Pip, Maven).', version: '1.2.0', tags: ['dependencies', 'core'], complexity: 'Low' },
  { id: 'm-val', category: 'Modules', name: 'Secure Code Guard', description: 'Syntax checker, credential scanners, and compliance gates engine.', version: '3.1.0', tags: ['security', 'validation'], complexity: 'High' },
  { id: 't-saas', category: 'Templates', name: 'SaaS Starter Boilerplate', description: 'Next.js architecture bundled with payment portals, auth drawers, and settings.', version: '1.0.0', tags: ['saas', 'boilerplate'], complexity: 'Medium' },
  { id: 't-bento', category: 'Templates', name: 'Bento Dashboard Grid', description: 'Responsive high-performance dashboard layout utilizing clean layouts.', version: '2.1.2', tags: ['ui', 'bento'], complexity: 'Low' },
  { id: 'a-intent', category: 'Agents', name: 'Semantic Intent Planner', description: 'AI agent translating complex spoken user intents into code architectures.', version: '4.0.0', tags: ['ai', 'agent'], complexity: 'High' },
  { id: 'a-secure', category: 'Agents', name: 'Security Auditor Sentinel', description: 'Continuous static file audit assistant detecting hardcoded keys.', version: '1.0.5', tags: ['security', 'ai'], complexity: 'Medium' },
  { id: 'w-ci', category: 'Workflows', name: 'CI/CD Build Pipeline Map', description: 'Workflow mapping standard build steps, automated lint routines, and syncs.', version: '1.0.0', tags: ['devops', 'workflow'], complexity: 'Medium' },
  { id: 's-leads', category: 'Schemas', name: 'CRM Contacts Schema Map', description: 'Relational mapping structures for handling leads pipelines and deals database.', version: '1.1.0', tags: ['database', 'crm'], complexity: 'Low' },
  { id: 'c-stripe', category: 'Connectors', name: 'Stripe Payments Portal', description: 'Integrated sync connectors linking local subscriptions to global API webhooks.', version: '2.0.0', tags: ['stripe', 'finance'], complexity: 'Medium' },
  { id: 'p-inventory', category: 'Generated Products', name: 'Inventory Escape Edition', description: 'Complete inventory ledger engine featuring indexed SKUs and warehouse logs.', version: '3.0.0', tags: ['product', 'inventory'], complexity: 'High' }
];

export default function App() {
  const [activeTab, setActiveTab] = useState<Tab>('dashboard');
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<MastermindResponse | null>(null);
  
  // Custom Engines UI State
  const [dependencyInput, setDependencyInput] = useState(`{
  "name": "enterprise-portal",
  "dependencies": {
    "react": "^19.0.0",
    "express": "^4.18.2",
    "lodash": "^4.17.15"
  }
}`);
  const [dependencyManager, setDependencyManager] = useState('npm');
  const [dependencyReport, setDependencyReport] = useState<any>(null);
  const [depLoading, setDepLoading] = useState(false);

  // Validation Engine State
  const [validationInput, setValidationInput] = useState(`import { stripe } from "stripe";\nconst key = "sk_live_51Mabcxyz123"; // Active Stripe payment token\nexport function audit() {\n  console.log("Auditing client portal");\n}`);
  const [validationType, setValidationType] = useState('code');
  const [validationReport, setValidationReport] = useState<any>(null);
  const [valLoading, setValLoading] = useState(false);
  const [pipelineState, setPipelineState] = useState<any[]>([]);

  // Product Factory Workspace State
  const [selectedProduct, setSelectedProduct] = useState('SaaS Starter');
  const [compilingProduct, setCompilingProduct] = useState(false);
  const [compiledPackage, setCompiledPackage] = useState<any>(null);
  const [activeTerminalFile, setActiveTerminalFile] = useState<string | null>(null);
  const [terminalSearch, setTerminalSearch] = useState('');

  // ATOM Architecture Analysis State
  const [atomFile, setAtomFile] = useState<File | null>(null);
  const [atomLoading, setAtomLoading] = useState(false);
  const [atomResult, setAtomResult] = useState<any>(null);

  // Knowledge Registry Search
  const [knowledgeSearch, setKnowledgeSearch] = useState('');
  const [knowledgeAssets, setKnowledgeAssets] = useState<any[]>([]);
  const [showAddKnowledgeForm, setShowAddKnowledgeForm] = useState(false);
  const [newAsset, setNewAsset] = useState({ category: 'schemas', name: '', tags: '', version: '1.0.0' });

  // Marketplace Installation State
  const [installedIds, setInstalledIds] = useState<string[]>(['m-dep']);
  const [installingId, setInstallingId] = useState<string | null>(null);
  const [marketFilter, setMarketFilter] = useState<string>('All');

  // Overlay Interaction State
  const [overlayNodes, setOverlayNodes] = useState<any[]>([]);
  const [overlayEdges, setOverlayEdges] = useState<any[]>([]);
  const [overlayLiveLogs, setOverlayLiveLogs] = useState<any[]>([]);
  const [selectedOverlayNode, setSelectedOverlayNode] = useState<any>(null);
  const [signalWaveStep, setSignalWaveStep] = useState<string | null>(null);
  const [waveLogs, setWaveLogs] = useState<string[]>([]);

  const [externalTools, setExternalTools] = useState<ExternalTool[]>([]);
  const [systemTools, setSystemTools] = useState<any[]>([]);
  const [systemConnectors, setSystemConnectors] = useState<any[]>([]);

  // Theme & User Settings
  const [themes, setThemes] = useState<Theme[]>(DEFAULT_THEMES);
  const [currentThemeId, setCurrentThemeId] = useState('emerald-dark');
  const [userSettings, setUserSettings] = useState<UserSettings>({
    name: 'Mike Thornton',
    email: 'mikewthornton1988@gmail.com',
    autoSave: true,
    nonCoderMode: false,
    notifications: true,
    defaultModel: 'gemini-2.5-pro'
  });

  const [errorStr, setErrorStr] = useState<string | null>(null);
  const [registryEvents, setRegistryEvents] = useState<any[]>([]);
  const [translationEvents, setTranslationEvents] = useState<any[]>([]);

  // Virtualized Registry Paginated State
  const [registryPage, setRegistryPage] = useState(0);
  const rPerPage = 6;

  useEffect(() => {
    fetchKnowledge();
    fetchOverlay();
    fetchSystemTools();
    fetchConnectors();
    fetchRegistry();
  }, []);

  // Theme Sync effect
  useEffect(() => {
    const theme = themes.find(t => t.id === currentThemeId) || themes[0];
    const root = document.documentElement;
    root.style.setProperty('--bg', theme.colors.bg);
    root.style.setProperty('--sidebar', theme.colors.sidebar);
    root.style.setProperty('--primary', theme.colors.primary);
    root.style.setProperty('--accent', theme.colors.accent);
    root.style.setProperty('--text', theme.colors.text);
    root.style.setProperty('--border', theme.colors.border);
  }, [currentThemeId, themes]);

  const fetchKnowledge = async () => {
    try {
      const res = await fetch('/api/knowledge');
      const data = await res.json();
      setKnowledgeAssets(data);
    } catch (err) {
      console.error("Failed to fetch knowledge", err);
    }
  };

  const fetchOverlay = async () => {
    try {
      const res = await fetch('/api/overlay');
      const data = await res.json();
      setOverlayNodes(data.nodes || []);
      setOverlayEdges(data.edges || []);
      setOverlayLiveLogs(data.liveLogs || []);
      if (data.nodes && data.nodes.length > 0) {
        setSelectedOverlayNode(data.nodes[0]);
      }
    } catch (err) {
      console.error("Failed to load overlay map", err);
    }
  };

  const fetchSystemTools = async () => {
    try {
      const res = await fetch('/api/tools/system');
      const data = await res.json();
      setSystemTools(data);
    } catch (err) {
      console.error("Failed loaded system tools", err);
    }
  };

  const fetchConnectors = async () => {
    try {
      const res = await fetch('/api/connectors');
      const data = await res.json();
      setSystemConnectors(data);
    } catch (err) {
      console.error("Failed loading networking connectors", err);
    }
  };

  const fetchRegistry = async () => {
    try {
      const res = await fetch('/api/registry');
      const data = await res.json();
      setRegistryEvents(data.events || []);
      setTranslationEvents(data.translationResults || []);
    } catch (err) {
      console.error("Failed registry loads", err);
    }
  };

  const handleAddKnowledge = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newAsset.name) return;
    try {
      const payload = {
        category: newAsset.category,
        name: newAsset.name,
        tags: newAsset.tags.split(',').map(t => t.trim()).filter(Boolean),
        version: newAsset.version,
        created_at: new Date().toISOString()
      };
      const res = await fetch('/api/knowledge', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const data = await res.json();
      if (data.status === 'success') {
        fetchKnowledge();
        fetchRegistry();
        setShowAddKnowledgeForm(false);
        setNewAsset({ category: 'schemas', name: '', tags: '', version: '1.0.0' });
      }
    } catch (err) {
      console.error("Knowledge creation error", err);
    }
  };

  const runDependencyScan = async () => {
    setDepLoading(true);
    setDependencyReport(null);
    try {
      const res = await fetch('/api/dependencies/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ code: dependencyInput, manager: dependencyManager })
      });
      const data = await res.json();
      setDependencyReport(data);
    } catch (err) {
      console.error(err);
    } finally {
      setDepLoading(false);
    }
  };

  const runCodeValidation = async () => {
    setValLoading(true);
    setValidationReport(null);
    setPipelineState([]);
    try {
      const res = await fetch('/api/validation/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ payload: validationInput, type: validationType })
      });
      const data = await res.json();
      setValidationReport(data.items);
      setPipelineState(data.pipeline);
      if (data.repaired) {
        setValidationInput(data.finalCode);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setValLoading(false);
    }
  };

  const handleProductCompilation = async () => {
    setCompilingProduct(true);
    setCompiledPackage(null);
    setActiveTerminalFile(null);
    try {
      const res = await fetch('/api/product/build', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ productType: selectedProduct })
      });
      const data = await res.json();
      setCompiledPackage(data);
      if (data.files && data.files.length > 0) {
        // Automatically open the first notable generated file
        const noteFiles = data.files.filter((f: any) => !f.path.includes('manifest'));
        setActiveTerminalFile(noteFiles.length > 0 ? noteFiles[0].path : data.files[0].path);
      }
      fetchRegistry();
    } catch (err) {
      console.error(err);
    } finally {
      setCompilingProduct(false);
    }
  };

  const buildFromIdea = async (idea: any) => {
    setSelectedProduct(idea.title);
    setActiveTab('dashboard');
    setCompilingProduct(true);
    setCompiledPackage(null);
    setActiveTerminalFile(null);
    try {
      const res = await fetch('/api/product/build', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ productType: idea.title })
      });
      const data = await res.json();
      setCompiledPackage(data);
      if (data.files && data.files.length > 0) {
        const noteFiles = data.files.filter((f: any) => !f.path.includes('manifest'));
        setActiveTerminalFile(noteFiles.length > 0 ? noteFiles[0].path : data.files[0].path);
      }
      fetchRegistry();
    } catch (err) {
      console.error(err);
    } finally {
      setCompilingProduct(false);
    }
  };

  const installMarketplaceItem = async (item: MarketplaceItem) => {
    setInstallingId(item.id);
    try {
      await fetch('/api/knowledge', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          id: item.id,
          category: item.category.toLowerCase(),
          name: item.name,
          tags: item.tags,
          version: item.version,
          description: item.description,
          complexity: item.complexity,
          created_at: new Date().toISOString()
        })
      });
      setInstalledIds(prev => [...prev, item.id]);
      fetchKnowledge();
      fetchRegistry();
      fetchOverlay();
    } catch (e) {
      console.error(e);
    } finally {
      setInstallingId(null);
    }
  };

  const handleAtomAnalyze = async () => {
    if (!atomFile) return;
    setAtomLoading(true);
    setAtomResult(null);

    const formData = new FormData();
    formData.append('projectZip', atomFile);

    try {
      const res = await fetch('/api/project/analyze', {
        method: 'POST',
        body: formData
      });
      const data = await res.json();
      setAtomResult(data);
      fetchRegistry();
    } catch (err) {
      console.error(err);
    } finally {
      setAtomLoading(false);
    }
  };

  const triggerOverlayWave = async () => {
    if (overlayLiveLogs.length > 0) {
      const logs: string[] = [];
      setWaveLogs([]);
      for (const log of overlayLiveLogs) {
        let step = log.type;
        if (step === 'knowledge_add') step = 'knowledge';
        if (step === 'product_build') step = 'product_fac';
        const node = overlayNodes.find(n => n.id === step) || { label: step, id: step };
        setSignalWaveStep(node.id);
        logs.unshift(`[${new Date(log.timestamp).toLocaleTimeString()}] Runtime trace: ${node.label}`);
        setWaveLogs([...logs]);
        await new Promise(resolve => setTimeout(resolve, 800));
      }
    } else {
      const steps = ['scan', 'semantic', 'regex', 'knowledge', 'validation', 'dependency', 'tool_mat', 'connector_mat', 'product_fac'];
      const logs: string[] = [];
      setWaveLogs([]);
      for (const step of steps) {
        const node = overlayNodes.find(n => n.id === step);
        setSignalWaveStep(step);
        logs.unshift(`[${new Date().toLocaleTimeString()}] Simulated pulse arrived at => ${node ? node.label : step} node.`);
        setWaveLogs([...logs]);
        await new Promise(resolve => setTimeout(resolve, 600));
      }
    }
    setSignalWaveStep(null);
  };

  // Filtered lists
  const filteredKnowledge = useMemo(() => {
    if (!Array.isArray(knowledgeAssets)) return [];
    const uniqueAssets = knowledgeAssets.reduce((acc: any[], current: any) => {
      if (!acc.find(item => item.id === current.id)) {
        acc.push(current);
      }
      return acc;
    }, []);

    return uniqueAssets.filter(item => 
      item.name?.toLowerCase().includes(knowledgeSearch.toLowerCase()) ||
      item.category?.toLowerCase().includes(knowledgeSearch.toLowerCase()) ||
      (item.tags && Array.isArray(item.tags) && item.tags.some((t: string) => t.toLowerCase().includes(knowledgeSearch.toLowerCase())))
    );
  }, [knowledgeAssets, knowledgeSearch]);

  const filteredMarketItems = useMemo(() => {
    return MARKET_ITEMS.filter(item => {
      const matchCat = marketFilter === 'All' || item.category === marketFilter;
      return matchCat;
    });
  }, [marketFilter]);

  // Registry Pagination
  const paginatedRegistry = useMemo(() => {
    if (!Array.isArray(registryEvents)) return [];
    const startObj = registryPage * rPerPage;
    return registryEvents.slice(startObj, startObj + rPerPage);
  }, [registryEvents, registryPage]);

  // Read raw local versioned details for the file-inspector terminal
  const fetchLocalFileContents = (filePath: string) => {
    // Generate styled mock preview of version files
    if (filePath.endsWith('.py')) {
      return `# Inventory Escape Microservice Router\nfrom fastapi import FastAPI\n\napp = FastAPI(title="Inventory Escape", version="3.0.0")\n\n@app.get("/api/inventory")\ndef query_ledger():\n    return {"status": "success", "warehouse_count": 42}`;
    }
    if (filePath.endsWith('.sql')) {
      return `-- SQLite Database Layout\nCREATE TABLE IF NOT EXISTS inventory (\n  id TEXT PRIMARY KEY,\n  sku TEXT UNIQUE NOT NULL,\n  title TEXT NOT NULL,\n  quantity INTEGER DEFAULT 0\n);`;
    }
    if (filePath.endsWith('.ts')) {
      return `import express from "express";\nconst router = express.Router();\n\nrouter.get("/api/leads", (req, res) => {\n  res.json({ leads: [], status: "ok" });\n});`;
    }
    if (filePath.endsWith('.tsx')) {
      return `import React from 'react';\n\nexport const SaaSStarterPortal = () => {\n  return (\n    <div className='p-8'>\n      <h2>Cloud Services Panel</h2>\n    </div>\n  );\n};`;
    }
    return `{\n  "versionId": "build_snapshot",\n  "status": "compiled_successfully",\n  "compliance": "compliant"\n}`;
  };

  return (
    <div className="min-h-screen bg-[#050505] text-white font-sans flex overflow-hidden">
      {/* Sidebar Navigation */}
      <nav className="w-20 lg:w-64 border-r border-white/10 flex flex-col bg-[#0a0a0a] z-20">
        <div className="p-6 flex items-center gap-3 border-b border-white/5">
          <div className="w-8 h-8 rounded-lg bg-emerald-500 flex items-center justify-center">
            <Cpu size={20} className="text-black" />
          </div>
          <span className="hidden lg:block font-bold tracking-tighter text-xl text-white">TECH_PLATFORM v3</span>
        </div>
        
        <div className="flex-1 py-6 px-3 space-y-2">
          <NavItem active={activeTab === 'dashboard'} onClick={() => setActiveTab('dashboard')} icon={Layers} label="Platform Factory" />
          <NavItem active={activeTab === 'scanner'} onClick={() => setActiveTab('scanner')} icon={Scan} label="Scan & Validation" />
          <NavItem active={activeTab === 'translator'} onClick={() => setActiveTab('translator')} icon={Wand2} label="Translator Engine" />
          <NavItem active={activeTab === 'atom'} onClick={() => setActiveTab('atom')} icon={Activity} label="Architecture AI" />
          <NavItem active={activeTab === 'registry'} onClick={() => setActiveTab('registry')} icon={History} label="System Registry" />
          <NavItem active={activeTab === 'overlay'} onClick={() => setActiveTab('overlay')} icon={Network} label="Overlay Topology" />
          <NavItem active={activeTab === 'marketplace'} onClick={() => setActiveTab('marketplace')} icon={Boxes} label="Asset Marketplace" />
          <NavItem active={activeTab === 'settings'} onClick={() => setActiveTab('settings')} icon={Settings} label="Global Settings" />
        </div>

        <div className="p-6 border-t border-white/5 space-y-2">
          <div className="flex items-center gap-3 text-gray-500 px-2 text-xs font-mono">
            <Activity size={16} className="text-emerald-500 animate-pulse" />
            <span className="hidden lg:block">ENGINE ONLINE</span>
          </div>
          <div className="text-[10px] text-gray-600 font-mono px-2">v3.0.0-PROD</div>
        </div>
      </nav>

      {/* Main Container */}
      <main className="flex-1 relative overflow-y-auto">
        <div className="fixed inset-0 overflow-hidden pointer-events-none">
          <div className="absolute top-[-5%] left-[-5%] w-[45%] h-[45%] rounded-full bg-emerald-500/5 blur-[150px]" />
          <div className="absolute bottom-[-5%] right-[-5%] w-[45%] h-[45%] rounded-full bg-blue-500/5 blur-[150px]" />
        </div>

        {/* Global Stats Strip */}
        <div className="border-b border-white/5 bg-[#080808] py-4 px-8 flex flex-col md:flex-row justify-between items-center z-10 relative gap-4">
          <div className="flex items-center gap-2">
            <span className="text-[11px] font-mono text-gray-500 uppercase tracking-widest">Platform Architect Workspace:</span>
            <span className="text-xs font-bold text-emerald-400 font-mono bg-emerald-950/40 px-2 py-1 rounded">mikewthornton1988</span>
          </div>
          <div className="flex flex-wrap items-center gap-6 text-xs text-gray-400 font-mono">
            <div>Assets: <b className="text-white">{knowledgeAssets?.length || 0}</b></div>
            <div>Engines: <b className="text-white">5 Active</b></div>
            <div>Connectors: <b className="text-emerald-400">11 Connected</b></div>
            <div>Marketplace: <b className="text-white">10 cataloged</b></div>
          </div>
        </div>

        <div className="max-w-7xl mx-auto px-6 py-10 relative z-10">
          <AnimatePresence mode="wait">
            
            {/* TAB 1: PRODUCT FACTORY & DASHBOARD */}
            {activeTab === 'dashboard' && (
              <motion.div key="dashboard" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-10">
                <header className="flex flex-col lg:flex-row justify-between lg:items-end gap-4">
                  <div>
                    <h2 className="text-4xl font-extrabold tracking-tight text-white mb-2">Platform Studio</h2>
                    <p className="text-gray-400 max-w-2xl text-sm leading-relaxed">
                      Evolve modular assets into enterprise platforms. Select from dynamic compilation blueprints and generate full codebase packages with zero duplication.
                    </p>
                  </div>
                  <div className="flex gap-3">
                    <button onClick={() => setActiveTab('scanner')} className="flex items-center gap-2 px-4 py-2 bg-emerald-500/10 border border-emerald-500/20 rounded-xl text-emerald-400 text-xs font-bold hover:bg-emerald-500/20 transition-colors">
                      <Scan size={14} /> Safe Validations Guard
                    </button>
                  </div>
                </header>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  {/* Compilation Workspace Panel */}
                  <div className="lg:col-span-1 p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 space-y-6 flex flex-col">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400">
                        <Wand2 size={20} />
                      </div>
                      <div>
                        <h3 className="font-bold text-md">Compile Platform Package</h3>
                        <p className="text-[11px] text-gray-500">Autonomous code generator</p>
                      </div>
                    </div>

                    <div className="space-y-4 flex-1">
                      <div>
                        <label className="text-[10px] font-mono text-gray-500 uppercase mb-1 block">Output Blueprint Target</label>
                        <select 
                          value={selectedProduct}
                          onChange={(e) => setSelectedProduct(e.target.value)}
                          className="w-full bg-black border border-white/10 rounded-xl px-3 py-2 text-xs outline-none focus:border-emerald-500"
                        >
                          <option value="Inventory Escape">Inventory Escape (Complete Stock Management)</option>
                          <option value="CRM Escape">CRM Escape (Leads & Contacts Pipelines)</option>
                          <option value="Research Archivist">Research Archivist (Papers Sync & OCR)</option>
                          <option value="ForgeCloud Studio">ForgeCloud Studio (Multitenant Portal)</option>
                          <option value="Agent Platform">Agent Platform (Action Logs & MCP)</option>
                          <option value="SaaS Starter">SaaS Starter Boilerplate (React/Vite Core)</option>
                          <option value="Dashboard Platform">Dashboard Platform (Metrics & Recharts)</option>
                          <option value="API Factory">API Factory (Python FastAPI Routes)</option>
                        </select>
                      </div>

                      <div className="p-4 rounded-xl bg-white/5 border border-white/5 text-xs text-gray-400 space-y-2 leading-relaxed">
                        <div className="font-bold text-white flex items-center gap-2">
                          <Info size={12} className="text-emerald-400" /> Architectural Integrity
                        </div>
                        This run synthesizes dynamic schemas, connects Stripe webhooks/connectors automatically, and maps database tables using clean, reusable architectures.
                      </div>
                    </div>

                    <button
                      onClick={handleProductCompilation}
                      disabled={compilingProduct}
                      className="w-full py-4 bg-emerald-500 hover:bg-emerald-400 text-black font-extrabold rounded-xl text-xs uppercase tracking-wider flex items-center justify-center gap-2 transition-all shadow-[0_0_20px_rgba(16,185,129,0.15)] disabled:opacity-40"
                    >
                      {compilingProduct ? (
                        <>
                          <Loader2 className="animate-spin" size={16} /> COMPILING MODULE ENGINES...
                        </>
                      ) : (
                        <>
                          <Zap size={16} /> Compile Production Package
                        </>
                      )}
                    </button>
                  </div>

                  {/* Terminal File Inspector Workspace */}
                  <div className="lg:col-span-2 p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 flex flex-col min-h-[480px]">
                    {compiledPackage ? (
                      <div className="flex-1 flex flex-col space-y-4">
                        <div className="flex flex-col sm:flex-row justify-between sm:items-center border-b border-white/10 pb-4 gap-2">
                          <div>
                            <span className="text-[10px] font-mono text-emerald-400 uppercase font-bold tracking-widest bg-emerald-950/60 px-2 py-0.5 rounded">BUILD SUCCESSFUL</span>
                            <h4 className="text-lg font-bold text-white mt-1">{compiledPackage.productType}</h4>
                          </div>
                          <div className="text-[11px] text-gray-500 font-mono flex items-center gap-4">
                            <span>Snapshot: <span className="text-white font-bold">{compiledPackage.versionId}</span></span>
                            <a
                              href={`/api/product/export/${compiledPackage.versionId}`}
                              download
                              className="flex items-center gap-1.5 px-3 py-1.5 bg-emerald-500/20 text-emerald-400 hover:bg-emerald-500 hover:text-black rounded-lg transition-colors font-bold uppercase tracking-wider text-[10px]"
                            >
                              <Download size={12} /> Export Build
                            </a>
                          </div>
                        </div>

                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 flex-1">
                          {/* Left: Generated File Tree */}
                          <div className="md:col-span-1 border-r border-white/5 pr-4 space-y-3">
                            <h5 className="text-[10px] font-mono text-gray-500 uppercase tracking-widest">Compiled Artifacts</h5>
                            <div className="space-y-1.5 max-h-[280px] overflow-y-auto pr-2">
                              {compiledPackage.files?.map((file: any) => {
                                const isManifest = file.path.includes('manifest');
                                const parsedName = file.path.split('/').pop() || file.path;
                                return (
                                  <button
                                    key={file.path}
                                    onClick={() => setActiveTerminalFile(file.path)}
                                    className={cn(
                                      "w-full text-left p-2 rounded-lg text-xs font-mono flex items-center justify-between transition-colors",
                                      activeTerminalFile === file.path ? "bg-white/10 text-white font-bold" : "text-gray-400 hover:bg-white/5 hover:text-white"
                                    )}
                                  >
                                    <div className="flex items-center gap-2 overflow-hidden truncate">
                                      <Code2 size={12} className={isManifest ? "text-gray-600" : "text-emerald-400"} />
                                      <span className="truncate">{parsedName}</span>
                                    </div>
                                    <span className="text-[9px] text-gray-600">{(file.size / 1024).toFixed(1)}k</span>
                                  </button>
                                );
                              })}
                            </div>
                          </div>

                          {/* Right: File Code Viewer Terminal */}
                          <div className="md:col-span-2 flex flex-col bg-black/50 border border-white/5 rounded-2xl overflow-hidden min-h-[300px]">
                            <div className="bg-[#0f0f0f] px-4 py-2 border-b border-white/5 flex justify-between items-center">
                              <span className="text-[10px] font-mono text-gray-500 truncate">
                                {activeTerminalFile || 'Select a file'}
                              </span>
                              {activeTerminalFile && (
                                <button 
                                  onClick={() => navigator.clipboard.writeText(fetchLocalFileContents(activeTerminalFile))}
                                  className="p-1 rounded hover:bg-white/5 text-gray-400 hover:text-white"
                                  title="Copy code"
                                >
                                  <Copy size={12} />
                                </button>
                              )}
                            </div>
                            <div className="flex-1 p-4 font-mono text-[11px] leading-relaxed overflow-auto max-h-[300px] text-gray-300 whitespace-pre-wrap select-text">
                              {activeTerminalFile ? (
                                <code>{fetchLocalFileContents(activeTerminalFile)}</code>
                              ) : (
                                <span className="text-gray-600 italic">No file selected. Click an artifact to inspect codes.</span>
                              )}
                            </div>
                          </div>
                        </div>

                        <div className="p-4 bg-emerald-950/20 border border-emerald-950/40 rounded-2xl flex items-start gap-3">
                          <Activity size={18} className="text-emerald-400 flex-shrink-0 mt-0.5" />
                          <div className="text-xs text-emerald-300">
                            <b>Blueprint Summary:</b> {compiledPackage.summary}
                          </div>
                        </div>
                      </div>
                    ) : (
                      <div className="flex-1 flex flex-col items-center justify-center border border-dashed border-white/10 rounded-2xl text-center p-6 text-gray-500">
                        <Terminal size={40} className="mb-3 text-gray-700" />
                        <h4 className="font-bold text-sm text-gray-400">Platform Compiler Offline</h4>
                        <p className="text-xs max-w-sm mt-1">Awaiting workspace configuration. Choose an output blueprint and compile a modular structure dynamically.</p>
                      </div>
                    )}
                  </div>
                </div>

                {/* Searchable and versioned Knowledge Assets registry */}
                <div className="p-8 rounded-3xl bg-[#0a0a0a] border border-white/10 space-y-6">
                  <div className="flex flex-col sm:flex-row justify-between sm:items-center gap-4">
                    <div>
                      <h3 className="text-xl font-bold">Knowledge Engine Assets</h3>
                      <p className="text-xs text-gray-500 mt-0.5">Centralized schema and regex metadata intelligence blocks</p>
                    </div>

                    <div className="flex gap-2">
                      <div className="relative">
                        <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-500" />
                        <input
                          type="text"
                          value={knowledgeSearch}
                          onChange={(e) => setKnowledgeSearch(e.target.value)}
                          placeholder="Search schemas, prompts..."
                          className="bg-black/40 border border-white/10 rounded-xl pl-9 pr-4 py-2 text-xs outline-none focus:border-emerald-500 w-48 sm:w-64"
                        />
                      </div>
                      <button
                        onClick={() => setShowAddKnowledgeForm(!showAddKnowledgeForm)}
                        className="flex items-center gap-2 px-3 py-2 bg-emerald-500 hover:bg-emerald-400 text-black font-bold rounded-xl text-xs transition-colors"
                      >
                        <Plus size={14} /> Register Asset
                      </button>
                    </div>
                  </div>

                  {showAddKnowledgeForm && (
                    <form onSubmit={handleAddKnowledge} className="p-6 rounded-2xl bg-[#0f0f0f] border border-white/5 grid grid-cols-1 md:grid-cols-4 gap-4">
                      <div>
                        <label className="text-[10px] font-mono text-gray-500 uppercase block mb-1">Category</label>
                        <select
                          value={newAsset.category}
                          onChange={(e) => setNewAsset({...newAsset, category: e.target.value})}
                          className="w-full bg-black border border-white/10 rounded-lg p-2 text-xs text-white"
                        >
                          <option value="schemas">Schemas</option>
                          <option value="patterns">Patterns</option>
                          <option value="prompts">Prompts</option>
                          <option value="templates">Templates</option>
                          <option value="workflows">Workflows</option>
                          <option value="connectors">Connectors</option>
                        </select>
                      </div>
                      <div className="md:col-span-2">
                        <label className="text-[10px] font-mono text-gray-500 uppercase block mb-1">Asset Name</label>
                        <input
                          type="text"
                          required
                          value={newAsset.name}
                          onChange={(e) => setNewAsset({...newAsset, name: e.target.value})}
                          placeholder="e.g. schema-orders-v1"
                          className="w-full bg-black border border-white/10 rounded-lg p-2 text-xs text-white"
                        />
                      </div>
                      <div>
                        <label className="text-[10px] font-mono text-gray-500 uppercase block mb-1">Tags (Comma separated)</label>
                        <input
                          type="text"
                          value={newAsset.tags}
                          onChange={(e) => setNewAsset({...newAsset, tags: e.target.value})}
                          placeholder="tag1, tag2"
                          className="w-full bg-black border border-white/10 rounded-lg p-2 text-xs text-white"
                        />
                      </div>
                      <div className="md:col-span-4 flex justify-end gap-2 mt-2">
                        <button type="submit" className="px-4 py-2 bg-emerald-500 text-black text-xs font-bold rounded-lg hover:bg-emerald-400">Save Asset</button>
                      </div>
                    </form>
                  )}

                  <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                    {filteredKnowledge.map((asset: any) => (
                      <div key={asset.id} className="p-5 rounded-2xl bg-black/40 border border-white/5 space-y-3 flex flex-col justify-between">
                        <div className="space-y-1">
                          <div className="flex justify-between items-start">
                            <span className="text-[10px] font-mono font-bold text-emerald-400 uppercase bg-emerald-950/40 px-2 py-0.5 rounded">
                              {asset.category}
                            </span>
                            <span className="text-[9px] text-gray-600 font-mono">v{asset.version}</span>
                          </div>
                          <h4 className="font-bold text-sm text-white pt-1">{asset.name}</h4>
                        </div>
                        <div className="flex flex-wrap gap-1.5 pt-2">
                          {asset.tags?.map((t: string) => (
                            <span key={t} className="text-[9px] font-mono text-gray-400 bg-white/5 px-1.5 py-0.5 rounded">
                              #{t}
                            </span>
                          ))}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              </motion.div>
            )}

            {/* TAB 2: ADVANCED SYSTEM TOPOLOGY VECTOR OVERLAY */}
            {activeTab === 'overlay' && (
              <motion.div key="overlay" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-8 flex flex-col h-[75vh]">
                <header className="flex flex-col sm:flex-row justify-between sm:items-end gap-4 flex-shrink-0">
                  <div>
                    <h2 className="text-3xl font-bold tracking-tight">System overlay topology</h2>
                    <p className="text-gray-400 text-xs">Real-time status flow diagrams mapped on local containers.</p>
                  </div>
                  <div className="flex gap-2">
                    <button
                      onClick={triggerOverlayWave}
                      className="flex items-center gap-2 px-4 py-2 bg-pink-500 text-black font-extrabold text-xs uppercase tracking-wider rounded-xl hover:bg-pink-400 transition-colors shadow-[0_0_15px_rgba(236,72,153,0.2)]"
                    >
                      <Flame size={14} /> Run Wave Simulation
                    </button>
                  </div>
                </header>

                <div className="flex-1 grid grid-cols-1 lg:grid-cols-4 gap-6 min-h-[350px] overflow-hidden">
                  {/* Canvas Grid Map */}
                  <div className="lg:col-span-3 bg-[#0a0a0a] border border-white/10 rounded-3xl relative overflow-hidden flex items-center justify-center">
                    <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-neutral-900/10 via-neutral-900/0 to-[#050505] opacity-80" />
                    <div className="absolute inset-0 bg-[#050505] opacity-20 bg-[linear-gradient(rgba(18,18,18,0.3)_1px,_transparent_1px),_linear-gradient(90deg,_rgba(18,18,18,0.3)_1px,_transparent_1px)] bg-[size:20px_20px]" />
                    
                    {/* SVG connection lines with animation */}
                    <svg className="absolute inset-0 w-full h-full pointer-events-none">
                      {overlayEdges.map((edge: any) => {
                        const fromNode = overlayNodes.find(n => n.id === edge.from);
                        const toNode = overlayNodes.find(n => n.id === edge.to);
                        if (!fromNode || !toNode) return null;

                        // Programmatic positions based on coordinates
                        const getPos = (id: string) => {
                          const idx = overlayNodes.findIndex(n => n.id === id);
                          const x = 80 + (idx % 3) * 240;
                          const y = 60 + Math.floor(idx / 3) * 110;
                          return { x, y };
                        };

                        const p1 = getPos(edge.from);
                        const p2 = getPos(edge.to);
                        const isWaveActive = signalWaveStep === edge.from;

                        return (
                          <g key={`${edge.from}-${edge.to}`}>
                            <line
                              x1={p1.x} y1={p1.y}
                              x2={p2.x} y2={p2.y}
                              stroke={isWaveActive ? "#ec4899" : "rgba(255, 255, 255, 0.08)"}
                              strokeWidth={isWaveActive ? "3" : "1"}
                              className="transition-all duration-300"
                            />
                            {isWaveActive && (
                              <circle r="4" fill="#ec4899">
                                <animateMotion
                                  dur="0.6s"
                                  repeatCount="indefinite"
                                  path={`M ${p1.x} ${p1.y} L ${p2.x} ${p2.y}`}
                                />
                              </circle>
                            )}
                          </g>
                        );
                      })}
                    </svg>

                    {/* Nodes Matrix Layout */}
                    <div className="absolute inset-0 grid grid-cols-3 grid-rows-3 gap-6 p-6 items-center justify-items-center">
                      {overlayNodes.map((node: any, idx: number) => {
                        const isWaveActive = signalWaveStep === node.id;
                        return (
                          <button
                            key={node.id}
                            onClick={() => setSelectedOverlayNode(node)}
                            className={cn(
                              "relative px-4 py-3 rounded-2xl border text-left w-52 bg-[#0d0d0d] transition-all duration-300 z-10 hover:scale-105",
                              isWaveActive 
                                ? "border-pink-500 shadow-[0_0_20px_rgba(236,72,153,0.3)] bg-pink-950/20"
                                : selectedOverlayNode?.id === node.id 
                                  ? "border-emerald-500 shadow-[0_0_15px_rgba(16,185,129,0.15)] bg-emerald-950/10"
                                  : "border-white/10"
                            )}
                          >
                            <div className="flex items-center gap-2 mb-1">
                              <span className={cn(
                                "w-2 h-2 rounded-full",
                                isWaveActive ? "bg-pink-500 animate-ping" : "bg-emerald-400"
                              )} />
                              <span className="text-[10px] font-mono text-gray-500 uppercase tracking-wider">{node.category}</span>
                            </div>
                            <h4 className="text-xs font-bold text-white truncate">{node.label}</h4>
                          </button>
                        );
                      })}
                    </div>
                  </div>

                  {/* Node Metadata sidebar info drawer */}
                  <div className="lg:col-span-1 p-5 rounded-3xl bg-[#0a0a0a] border border-white/10 flex flex-col space-y-4 justify-between h-full overflow-y-auto">
                    {selectedOverlayNode ? (
                      <div className="space-y-4">
                        <div className="border-b border-white/10 pb-4 space-y-1">
                          <span className="text-[10px] font-mono font-bold text-emerald-400 bg-emerald-950/50 px-2 py-0.5 rounded">
                            {selectedOverlayNode.category.toUpperCase()}
                          </span>
                          <h4 className="text-md font-bold pt-1">{selectedOverlayNode.label}</h4>
                        </div>

                        <div className="text-xs text-gray-400 leading-relaxed">
                          {selectedOverlayNode.details}
                        </div>

                        <div className="space-y-2 pt-2">
                          <h5 className="text-[10px] font-mono text-gray-500 uppercase tracking-widest">Connected Ports Status:</h5>
                          <div className="p-3 bg-black/60 rounded-xl space-y-1.5 font-mono text-[10px]">
                            <div className="flex justify-between"><span>Status:</span><span className="text-emerald-400">ACTIVE</span></div>
                            <div className="flex justify-between"><span>Latency:</span><span className="text-gray-400">2ms (Local)</span></div>
                          </div>
                        </div>
                      </div>
                    ) : (
                      <div className="text-center text-xs text-gray-500 italic">Select any node on the graph canvas map for full detailed info.</div>
                    )}

                    {waveLogs.length > 0 && (
                      <div className="space-y-2 pt-4 border-t border-white/5">
                        <h5 className="text-[10px] font-mono text-gray-500 uppercase tracking-widest">Signal Wave Telemetry LOGS</h5>
                        <div className="bg-black/60 p-3 rounded-xl max-h-[140px] overflow-y-auto font-mono text-[9px] text-gray-500 space-y-1 leading-snug">
                          {waveLogs.map((log, i) => (
                            <div key={i} className="truncate">{log}</div>
                          ))}
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </motion.div>
            )}

            {/* TAB 3: INTEGRATED LINT VALIDATIONS GUARD & UPGRADES SCANNER */}
            {activeTab === 'scanner' && (
              <motion.div key="scanner" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-8">
                <header>
                  <h2 className="text-3xl font-extrabold tracking-tight">Compliance & Registry Scan</h2>
                  <p className="text-gray-400 text-xs">Analyze code modules, detect vulnerabilities, list package conflicts, and run automated repairs.</p>
                </header>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  {/* Module 1: Dependency Upgrades Scanner */}
                  <div className="p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 space-y-6">
                    <div className="flex justify-between items-center border-b border-white/5 pb-4">
                      <div className="flex items-center gap-3">
                        <Boxes size={20} className="text-emerald-400" />
                        <div>
                          <h3 className="font-bold text-sm">Dependency Upgrade Analysis</h3>
                          <p className="text-[10px] text-gray-500">Detect conflicting packages and security hazards</p>
                        </div>
                      </div>
                      <select
                        value={dependencyManager}
                        onChange={(e) => setDependencyManager(e.target.value)}
                        className="bg-black border border-white/10 rounded-lg p-1.5 text-xs text-white"
                      >
                        <option value="npm">NPM / Package.json</option>
                        <option value="pip">PIP / Python requirements</option>
                        <option value="cargo">Cargo / Cargo.toml</option>
                        <option value="composer">Composer / PHP</option>
                      </select>
                    </div>

                    <div className="space-y-4">
                      <textarea
                        value={dependencyInput}
                        onChange={(e) => setDependencyInput(e.target.value)}
                        placeholder="Paste requirements.txt or packet file array..."
                        className="w-full bg-black border border-white/10 rounded-xl p-4 min-h-[120px] font-mono text-[11px] focus:ring-1 focus:ring-emerald-500 outline-none leading-relaxed text-gray-300"
                      />

                      <button
                        onClick={runDependencyScan}
                        disabled={depLoading || !dependencyInput.trim()}
                        className="w-full py-3 bg-white text-black font-extrabold text-xs uppercase tracking-wider rounded-xl flex items-center justify-center gap-2 hover:bg-emerald-400 transition-colors disabled:opacity-40"
                      >
                        {depLoading ? <Loader2 className="animate-spin" size={14} /> : <Search size={14} />}
                        Analyze Package Dependencies
                      </button>
                    </div>

                    {dependencyReport && (
                      <div className="space-y-4 pt-2">
                        <div className="flex items-center gap-2 text-xs font-bold text-white uppercase tracking-wider font-mono">
                          <Activity size={12} className="text-emerald-400" /> Scan results ({dependencyReport.reports?.length || 0} packages)
                        </div>

                        {dependencyReport.conflicts?.length > 0 && Array.isArray(dependencyReport.conflicts) && (
                          <div className="p-3 bg-red-950/30 border border-red-950/60 rounded-xl space-y-1.5 animate-pulse">
                            {dependencyReport.conflicts.map((conflict: string, i: number) => (
                              <div key={i} className="text-[10px] font-mono text-red-400 flex items-start gap-2">
                                <AlertTriangle size={12} className="flex-shrink-0 mt-0.5" />
                                <span>{conflict}</span>
                              </div>
                            ))}
                          </div>
                        )}

                        <div className="p-4 bg-black/60 rounded-xl max-h-[160px] overflow-y-auto space-y-2 pr-2">
                          {dependencyReport.reports?.map((report: any, i: number) => {
                            const isRisk = report.status === 'security_risk';
                            const isUpgrade = report.status === 'upgrade_required';
                            return (
                              <div key={i} className="text-[11px] font-mono flex items-start justify-between border-b border-white/5 pb-2 last:border-0 last:pb-0 gap-4">
                                <div className="space-y-1">
                                  <div className="flex items-center gap-2">
                                    <span className="text-white font-bold">{report.package}</span>
                                    {isRisk && <span className="text-[9px] bg-red-950/60 text-red-400 px-1.5 py-0.2 rounded font-sans uppercase">Vulnerable</span>}
                                    {isUpgrade && <span className="text-[9px] bg-amber-950/65 text-amber-400 px-1.5 py-0.2 rounded font-sans uppercase">Upgrade</span>}
                                  </div>
                                  <div className="text-[10px] text-gray-500">
                                    Installed: <span className="text-white">{report.installed}</span> | Minimum Required: <span className="text-emerald-400">{report.required}</span>
                                  </div>
                                  {report.security_risks?.map((risk: string, k: number) => (
                                    <div key={k} className="text-[9px] text-red-400 mt-1">{risk}</div>
                                  ))}
                                  {report.recommendation && (
                                    <div className="text-[9px] text-gray-400 mt-1 italic">Tip: {report.recommendation}</div>
                                  )}
                                </div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}
                  </div>

                  {/* Module 2: Compliance Pipeline Guard */}
                  <div className="p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 space-y-6">
                    <div className="flex justify-between items-center border-b border-white/5 pb-4">
                      <div className="flex items-center gap-3">
                        <Shield size={20} className="text-emerald-400" />
                        <div>
                          <h3 className="font-bold text-sm">Regulatory Compliance & Lint Guard</h3>
                          <p className="text-[10px] text-gray-500">Static AST checking and API leak guards</p>
                        </div>
                      </div>
                      <select
                        value={validationType}
                        onChange={(e) => setValidationType(e.target.value)}
                        className="bg-black border border-white/10 rounded-lg p-1.5 text-xs text-white"
                      >
                        <option value="code">TypeScript / Code Snippets</option>
                        <option value="schema">JSON / Database Schemas</option>
                        <option value="security">Encryption Key Scans</option>
                      </select>
                    </div>

                    <div className="space-y-4">
                      <textarea
                        value={validationInput}
                        onChange={(e) => setValidationInput(e.target.value)}
                        placeholder="Paste code or custom database model payload..."
                        className="w-full bg-black border border-white/10 rounded-xl p-4 min-h-[120px] font-mono text-[11px] focus:ring-1 focus:ring-emerald-500 outline-none leading-relaxed text-gray-300"
                      />

                      <button
                        onClick={runCodeValidation}
                        disabled={valLoading || !validationInput.trim()}
                        className="w-full py-3 bg-white text-black font-extrabold text-xs uppercase tracking-wider rounded-xl flex items-center justify-center gap-2 hover:bg-emerald-400 transition-colors disabled:opacity-40"
                      >
                        {valLoading ? <Loader2 className="animate-spin" size={14} /> : <Zap size={14} />}
                        Execute Validation & Automated Repair
                      </button>
                    </div>

                    {/* Pipeline Status Stepper */}
                    {pipelineState && Array.isArray(pipelineState) && pipelineState.length > 0 && (
                      <div className="p-4 bg-black/60 rounded-xl space-y-3">
                        <h5 className="text-[10px] font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">Compliance Lifecycle Stage</h5>
                        <div className="flex items-center justify-between text-[11px] font-mono">
                          {pipelineState.map((st, i) => {
                            const isFailed = st.status === 'failed';
                            const isComp = st.status === 'completed';
                            return (
                              <div key={i} className="flex items-center gap-1.5">
                                <span className={cn(
                                  "w-2 h-2 rounded-full",
                                  isComp ? "bg-emerald-400" : isFailed ? "bg-red-400" : "bg-gray-600"
                                )} />
                                <span className={isComp ? "text-white" : isFailed ? "text-red-400" : "text-gray-500"}>{st.step}</span>
                                {i < pipelineState.length - 1 && <ChevronRight size={10} className="text-gray-700" />}
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}

                    {validationReport && Array.isArray(validationReport) && (
                      <div className="space-y-3">
                        {validationReport.map((item: any, i: number) => {
                          const isPass = item.status === 'pass';
                          const isFail = item.status === 'fail';
                          return (
                            <div key={i} className={cn(
                              "p-4 rounded-xl border flex gap-3 text-xs leading-relaxed",
                              isPass ? "bg-emerald-950/20 border-emerald-950/40" : isFail ? "bg-red-950/20 border-red-950/40" : "bg-gray-900 border-white/5"
                            )}>
                              {isPass ? <Check className="text-emerald-400 mt-0.5 flex-shrink-0" size={16} /> : <AlertTriangle className="text-red-400 mt-0.5 flex-shrink-0" size={16} />}
                              <div className="space-y-1">
                                <div className="font-bold text-white">{item.name}</div>
                                <div className="text-gray-400">{item.message}</div>
                                {item.remediation && (
                                  <div className="text-[11px] text-emerald-400 font-mono mt-1">
                                    Remediation: {item.remediation}
                                  </div>
                                )}
                              </div>
                            </div>
                          );
                        })}
                      </div>
                    )}
                  </div>
                </div>
              </motion.div>
            )}

            {/* TAB 4: SEMANTIC PARSER & TRANSLATOR */}
            {activeTab === 'translator' && (
              <motion.div key="translator" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-8">
                <header>
                  <h2 className="text-3xl font-extrabold tracking-tight">Translation Engine</h2>
                  <p className="text-gray-400 text-xs">Convert raw spoken intent logs into concrete structural patterns and metadata matrix schemas.</p>
                </header>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  <div className="space-y-6">
                    <textarea
                      value={input}
                      onChange={(e) => setInput(e.target.value)}
                      placeholder="Describe target business application logic or input schemas..."
                      className="w-full bg-[#0a0a0a] border border-white/10 rounded-3xl p-6 min-h-[300px] text-sm focus:ring-1 focus:ring-emerald-500 outline-none leading-relaxed text-gray-300"
                    />

                    <button
                      onClick={async () => {
                        setLoading(true);
                        try {
                          const res = await fetch('/api/translate', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ input })
                          });
                          const data = await res.json();
                          setResult(data.resultData);
                          fetchRegistry();
                        } catch {
                          setErrorStr("Semantic logs analysis failed");
                        } finally {
                          setLoading(false);
                        }
                      }}
                      disabled={loading || !input.trim()}
                      className="w-full py-4 bg-emerald-500 text-black font-extrabold rounded-2xl text-xs uppercase tracking-wider flex items-center justify-center gap-2 hover:bg-emerald-400 transition-all shadow-[0_0_15px_rgba(16,185,129,0.15)] disabled:opacity-40"
                    >
                      {loading ? <Loader2 className="animate-spin" size={16} /> : <Wand2 size={16} />}
                      Extract Semantic Schema Mapping
                    </button>
                  </div>

                  <div className="space-y-6">
                    {result ? (
                      <div className="space-y-4 max-h-[500px] overflow-y-auto pr-2">
                        {/* Dynamic Banner */}
                        <div className={`w-full text-center p-2 rounded-xl text-xs font-bold border ${userSettings.nonCoderMode ? 'bg-blue-500/10 text-blue-400 border-blue-500/20' : 'bg-orange-500/10 text-orange-400 border-orange-500/20'}`}>
                          {userSettings.nonCoderMode ? "👤 Non-Coder Mode — showing plain-English explanations" : "⚙️ Technical Mode — showing full architectural output"}
                        </div>

                        <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                          <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">General Metadata Metrics</h4>
                          <div className="space-y-1 text-xs">
                            {userSettings.nonCoderMode ? (
                              <div className="text-blue-300">{result.metadataMatrix?.nonCoderBridge}</div>
                            ) : (
                              <>
                                <div className="text-gray-400">Technical Mappings: <b className="text-white">{result.metadataMatrix?.technical?.join(', ') || 'N/A'}</b></div>
                                <div className="text-gray-400">Descriptive Keywords: <b className="text-white">{result.metadataMatrix?.descriptive?.join(', ') || 'N/A'}</b></div>
                                <div className="text-gray-400 flex items-center gap-2 pt-2 text-[11px] text-emerald-400">
                                  <Info size={12} /> {result.metadataMatrix?.nonCoderBridge}
                                </div>
                              </>
                            )}
                          </div>
                        </div>

                        {result.semanticGraph && (
                          <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                            <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">Semantic Graph</h4>
                            <div className="space-y-1 text-xs">
                              {userSettings.nonCoderMode ? (
                                <div className="text-blue-300">{result.semanticGraph.nonCoderBridge}</div>
                              ) : (
                                <>
                                  <div className="text-gray-400">Ontologies: <b className="text-white">{result.semanticGraph.ontologies?.join(', ') || 'N/A'}</b></div>
                                  <div className="text-gray-400">RDF Triples: <b className="text-white">{result.semanticGraph.rdfTriples?.length || 0} extracted</b></div>
                                </>
                              )}
                            </div>
                          </div>
                        )}

                        {result.embeddingStrategy && (
                          <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                            <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">Embedding Strategy</h4>
                            <div className="space-y-1 text-xs">
                              {userSettings.nonCoderMode ? (
                                <div className="text-blue-300">{result.embeddingStrategy.nonCoderBridge}</div>
                              ) : (
                                <>
                                  <div className="text-gray-400">Text: <b className="text-white">{result.embeddingStrategy.embeddingText}</b></div>
                                  <div className="text-gray-400">Payload: <b className="text-white">{result.embeddingStrategy.vectorPayload?.join(', ')}</b></div>
                                </>
                              )}
                            </div>
                          </div>
                        )}

                        {result.regexEngine && result.regexEngine.length > 0 && (
                          <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                            <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">Extracted Regex Patterns</h4>
                            <div className="space-y-3">
                              {result.regexEngine.map((reg, i) => (
                                <div key={i} className="space-y-1 font-mono text-[11px]">
                                  {userSettings.nonCoderMode ? (
                                    <>
                                      <div className="text-blue-300">{reg.nonCoderExplanation}</div>
                                      <div className="text-gray-400 text-[10px] mt-1">{reg.agentUsage}</div>
                                    </>
                                  ) : (
                                    <>
                                      <div className="text-emerald-400 bg-white/5 px-2 py-1 rounded inline-block select-all">{reg.pattern}</div>
                                      <div className="text-gray-400 text-[10px]">{reg.usage} - {reg.description}</div>
                                    </>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}

                        {result.toolStacking && result.toolStacking.stack?.length > 0 && (
                          <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                            <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">Tool Stacking</h4>
                            <div className="space-y-2 text-xs">
                              <div className="text-white mb-2 pb-2 border-b border-white/5">
                                {userSettings.nonCoderMode ? result.toolStacking.nonCoderScenario : result.toolStacking.scenario}
                              </div>
                              {result.toolStacking.stack.map((tool, i) => (
                                <div key={i} className="p-2 bg-white/5 rounded">
                                  <span className="font-bold text-emerald-400">{tool.name}: </span>
                                  {userSettings.nonCoderMode ? (
                                    <span className="text-blue-300">{tool.nonCoderRole}</span>
                                  ) : (
                                    <span className="text-gray-400">{tool.role} <span className="text-emerald-500/50">({tool.integrationTrick})</span></span>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}

                        {result.fileAlchemy && result.fileAlchemy.transformations?.length > 0 && (
                          <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                            <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">File Alchemy</h4>
                            <div className="space-y-3">
                              {result.fileAlchemy.transformations.map((t, i) => (
                                <div key={i} className="text-xs">
                                  {userSettings.nonCoderMode ? (
                                    <div className="text-blue-300"><b className="text-white mb-1 block">{t.manipulation}</b> {t.nonCoderExplanation}</div>
                                  ) : (
                                    <div className="text-gray-400"><b className="text-white mb-1 block">{t.manipulation}</b> {t.trick} {'->'} <span className="text-emerald-400">{t.impact}</span></div>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}

                        {result.instructionManual && result.instructionManual.length > 0 && (
                          <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                            <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">Instruction Manual</h4>
                            <div className="space-y-3">
                              {result.instructionManual.map((m, i) => (
                                <div key={i} className="text-xs">
                                  <div className="font-bold text-emerald-400 tracking-widest uppercase mb-1">Step {m.step}</div>
                                  {userSettings.nonCoderMode ? (
                                    <div className="text-blue-300">{m.nonCoderNote}</div>
                                  ) : (
                                    <div className="text-gray-400"><b className="text-white">{m.action}</b>: {m.implication}</div>
                                  )}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}

                        {result.hacks && result.hacks.length > 0 && (
                          <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                            <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">System Hacks</h4>
                            <div className="space-y-3 mt-2">
                              {result.hacks.map((h, i) => (
                                <div key={i} className="text-xs p-2 bg-red-500/10 border border-red-500/20 text-red-300 rounded">
                                  {userSettings.nonCoderMode ? h.nonCoder : h.technical}
                                </div>
                              ))}
                            </div>
                          </div>
                        )}

                        {result.buildIdeas && result.buildIdeas.length > 0 && (
                          <div className="p-5 rounded-2xl bg-[#0a0a0a] border border-white/10 space-y-3">
                            <h4 className="text-xs font-mono text-gray-500 uppercase tracking-widest border-b border-white/5 pb-2">Generated Build Blueprints</h4>
                            <div className="space-y-4">
                              {result.buildIdeas.map((idea, i) => (
                                <div key={i} className="p-4 bg-white/5 border border-white/10 rounded-xl space-y-2">
                                  <h5 className="font-bold text-sm text-emerald-400">{idea.title}</h5>
                                  <p className="text-[11px] text-gray-300">
                                    {userSettings.nonCoderMode ? idea.nonCoderDescription : idea.description}
                                  </p>
                                  <div className="flex flex-wrap gap-1">
                                    {idea.potentialTools?.map((t: string, idx: number) => (
                                      <span key={idx} className="px-1.5 py-0.5 bg-black/50 text-gray-400 rounded text-[9px]">{t}</span>
                                    ))}
                                  </div>
                                  <button onClick={() => buildFromIdea(idea)} className="mt-2 text-[10px] w-full py-2 bg-emerald-500/20 hover:bg-emerald-500 text-emerald-400 hover:text-black font-bold uppercase tracking-wider rounded-lg transition-colors flex justify-center items-center gap-2">
                                    <Layers size={14} /> Build This Blueprint
                                  </button>
                                </div>
                              ))}
                            </div>
                          </div>
                        )}
                      </div>
                    ) : (
                      <div className="h-full min-h-[300px] border border-dashed border-white/10 rounded-3xl flex flex-col items-center justify-center text-gray-600 text-center p-6 bg-black/20">
                        <Activity size={40} className="mb-2 text-gray-700" />
                        <span className="text-xs">Awaiting intent parameters input...</span>
                      </div>
                    )}
                  </div>
                </div>
              </motion.div>
            )}

            {/* TAB: ATOM ARCHITECTURE AI */}
            {activeTab === 'atom' && (
              <motion.div key="atom" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-8">
                <header>
                  <h2 className="text-4xl font-extrabold tracking-tight text-white mb-2">Architecture Intelligence</h2>
                  <p className="text-gray-400 max-w-2xl text-sm leading-relaxed">
                    Upload an existing project repository (.zip) to analyze coupling, semantic roles, and structural instability using ATOM constraints. Translate technical debt into a prioritized product roadmap.
                  </p>
                </header>

                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  {/* Upload Workspace Panel */}
                  <div className="lg:col-span-1 p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 space-y-6 flex flex-col">
                    <div className="flex items-center gap-3">
                      <div className="p-2 rounded-lg bg-pink-500/10 text-pink-400">
                        <Scan size={20} />
                      </div>
                      <div>
                        <h3 className="font-bold text-md">ATOM Scan Pipeline</h3>
                        <p className="text-[11px] text-gray-500">Extracts AST structure & graph dependencies</p>
                      </div>
                    </div>

                    <div className="space-y-4 flex-1">
                      <div className="flex flex-col items-center justify-center p-8 bg-black/50 border border-dashed border-white/20 rounded-2xl">
                        <Upload size={32} className="text-gray-500 mb-3" />
                        <label className="text-xs font-bold text-white cursor-pointer px-4 py-2 bg-white/10 rounded-lg hover:bg-white/20 transition-all">
                          Select Repository (.zip)
                          <input 
                            type="file" 
                            accept=".zip" 
                            className="hidden" 
                            onChange={(e) => setAtomFile(e.target.files ? e.target.files[0] : null)}
                          />
                        </label>
                        {atomFile && (
                          <span className="mt-3 text-[10px] text-pink-400 font-mono tracking-widest uppercase">
                            Target: {atomFile.name}
                          </span>
                        )}
                      </div>
                    </div>

                    <button
                      onClick={handleAtomAnalyze}
                      disabled={atomLoading || !atomFile}
                      className="w-full py-4 bg-pink-500 hover:bg-pink-400 text-black font-extrabold rounded-xl text-xs uppercase tracking-wider flex items-center justify-center gap-2 transition-all shadow-[0_0_20px_rgba(236,72,153,0.15)] disabled:opacity-40"
                    >
                      {atomLoading ? (
                        <>
                          <Loader2 className="animate-spin" size={16} /> ANALYZING ARCHITECTURE...
                        </>
                      ) : (
                        <>
                          <Activity size={16} /> Execute Deep Scan
                        </>
                      )}
                    </button>
                  </div>

                  {/* Results Panel */}
                  <div className="lg:col-span-2 p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 flex flex-col min-h-[480px]">
                    {atomResult ? (
                      <div className="flex-1 space-y-6">
                        <div className="flex flex-col sm:flex-row justify-between sm:items-center border-b border-white/10 pb-4 gap-2">
                          <div>
                            <span className="text-[10px] font-mono text-pink-400 uppercase font-bold tracking-widest bg-pink-950/60 px-2 py-0.5 rounded">
                              {atomResult.summary.metrics.totalNodes} NODES MAPPED
                            </span>
                            <h4 className="text-xl font-bold text-white mt-2">
                              {atomResult.mastermind?.projectClassification || 'System Architecture Assessment'}
                            </h4>
                          </div>
                          <div className="px-3 py-1 bg-white/5 border border-white/10 rounded-lg text-xs font-mono text-gray-300 flex items-center gap-2">
                            <span>Debt Risk:</span>
                            <span className={cn(
                              "font-bold",
                              atomResult.summary.technicalDebtRisk === 'High' ? "text-red-400" :
                              atomResult.summary.technicalDebtRisk === 'Medium' ? "text-yellow-400" : "text-emerald-400"
                            )}>{atomResult.summary.technicalDebtRisk}</span>
                          </div>
                        </div>

                        <div className="p-4 bg-white/5 rounded-2xl border border-white/5 text-sm text-gray-300 leading-relaxed">
                          {atomResult.mastermind?.architectureOverview}
                        </div>

                        {/* Critical Components & Technical Debt Grid */}
                        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                          <div className="p-4 rounded-2xl bg-black border border-white/10">
                            <h5 className="text-[10px] text-gray-500 uppercase tracking-widest font-mono mb-3">Critical Core Components</h5>
                            <div className="space-y-3 max-h-[150px] overflow-auto">
                              {atomResult.mastermind?.importantComponents?.map((ic: any, idx: number) => (
                                <div key={idx} className="bg-white/5 p-2 rounded-lg">
                                  <div className="text-xs font-bold text-white">{ic.name}</div>
                                  <div className="text-[10px] text-gray-400 mt-1">{ic.description}</div>
                                </div>
                              ))}
                            </div>
                          </div>
                          
                          <div className="p-4 rounded-2xl bg-black border border-white/10">
                            <h5 className="text-[10px] text-gray-500 uppercase tracking-widest font-mono mb-3">Technical Debt Signals</h5>
                            <ul className="list-disc list-inside space-y-2 max-h-[150px] overflow-auto text-xs text-gray-300">
                              {atomResult.mastermind?.technicalDebtAssessment?.findings?.map((fi: string, idx: number) => (
                                <li key={idx} className="leading-relaxed">{fi}</li>
                              ))}
                            </ul>
                          </div>
                        </div>

                        {/* Roadmap Matrix */}
                        <div>
                          <h5 className="text-[10px] font-mono text-pink-400 uppercase tracking-widest font-bold mb-3 border-b border-pink-900/30 pb-2">
                            Recommended Engineering Roadmap
                          </h5>
                          <div className="space-y-3">
                            {atomResult.mastermind?.productRoadmap?.map((phase: any, idx: number) => (
                              <div key={idx} className="flex gap-4 p-3 bg-pink-950/20 border border-pink-900/30 rounded-xl">
                                <div className="text-xs font-bold text-pink-400 flex-shrink-0 w-16">{phase.phase}</div>
                                <div className="flex-1 space-y-1">
                                  {phase.milestones.map((ms: string, mIdx: number) => (
                                    <div key={mIdx} className="text-[11px] text-gray-300 flex items-start gap-2">
                                      <Check size={12} className="text-pink-500 mt-0.5 flex-shrink-0" />
                                      {ms}
                                    </div>
                                  ))}
                                </div>
                              </div>
                            ))}
                          </div>
                        </div>
                        
                      </div>
                    ) : (
                      <div className="flex-1 flex flex-col items-center justify-center border border-dashed border-white/10 rounded-2xl text-center p-6 text-gray-500">
                        <Boxes size={40} className="mb-3 text-gray-700" />
                        <h4 className="font-bold text-sm text-gray-400">Architecture Engine Idle</h4>
                        <p className="text-xs max-w-sm mt-1">Upload a real-world software repository to produce structural charts and actionable refactoring product pipelines.</p>
                      </div>
                    )}
                  </div>
                </div>
              </motion.div>
            )}

            {/* TAB 5: SYSTEM HISTORIC REGISTRY LOGS */}
            {activeTab === 'registry' && (
              <motion.div key="registry" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-6">
                <header className="flex flex-col sm:flex-row justify-between sm:items-end gap-4">
                  <div>
                    <h2 className="text-3xl font-extrabold tracking-tight">System Historic Registry</h2>
                    <p className="text-gray-400 text-xs">Compiled dynamic versions audit trail on this container.</p>
                  </div>
                  <div className="text-xs font-mono text-gray-400 bg-white/5 px-3 py-1.5 rounded-lg border border-white/5">
                    Records: <span className="text-white font-bold">{registryEvents.length} total</span>
                  </div>
                </header>

                <div className="bg-[#0a0a0a] border border-white/10 rounded-3xl p-6 overflow-hidden">
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse font-sans text-xs">
                      <thead>
                        <tr className="border-b border-white/10 text-gray-400 font-mono text-[10px] uppercase tracking-widest">
                          <th className="pb-3 pl-4">Timestamp</th>
                          <th className="pb-3">Action Type</th>
                          <th className="pb-3">Snapshot Reference Location</th>
                          <th className="pb-3 pr-4 text-right">Operational Port State</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-white/5">
                        {paginatedRegistry.length > 0 ? (
                          paginatedRegistry.map((ev: any, idx: number) => (
                            <tr key={idx} className="hover:bg-white/5 transition-colors">
                              <td className="py-4 pl-4 font-mono text-gray-500">
                                {new Date(ev.timestamp).toLocaleString()}
                              </td>
                              <td className="py-4 font-bold text-emerald-400 font-mono uppercase">
                                {ev.type}
                              </td>
                              <td className="py-4 text-gray-300 font-mono">
                                /versions/{ev.resultId || 'v_build_snapshot'}
                              </td>
                              <td className="py-4 pr-4 text-right">
                                <span className="text-[10px] font-mono uppercase bg-emerald-950/60 text-emerald-400 px-2.5 py-0.5 rounded-full font-bold">
                                  SUCCESS
                                </span>
                              </td>
                            </tr>
                          ))
                        ) : (
                          <tr>
                            <td colSpan={4} className="py-10 text-center text-gray-600">
                              No historic activity logs reported inside system registers.
                            </td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>

                  {/* Moto G Play low-end pagination helper */}
                  {registryEvents.length > rPerPage && (
                    <div className="flex justify-between items-center border-t border-white/5 pt-4 mt-2">
                      <button 
                        onClick={() => setRegistryPage(prev => Math.max(0, prev - 1))}
                        disabled={registryPage === 0}
                        className="px-3 py-1 bg-white/5 border border-white/10 text-[11px] font-mono rounded hover:bg-white/10 disabled:opacity-30 transition-colors"
                      >
                        PREVIOUS PAGE
                      </button>
                      <span className="text-[10px] font-mono text-gray-500">
                        Page {registryPage + 1} of {Math.ceil(registryEvents.length / rPerPage)}
                      </span>
                      <button 
                        onClick={() => setRegistryPage(prev => Math.min(Math.ceil(registryEvents.length / rPerPage) - 1, prev + 1))}
                        disabled={registryPage >= Math.ceil(registryEvents.length / rPerPage) - 1}
                        className="px-3 py-1 bg-white/5 border border-white/10 text-[11px] font-mono rounded hover:bg-white/10 disabled:opacity-30 transition-colors"
                      >
                        NEXT PAGE
                      </button>
                    </div>
                  )}
                </div>

                {/* Translation History Log */}
                <div className="space-y-4">
                  <h3 className="text-xl font-bold tracking-tight">Translation History</h3>
                  
                  {Array.isArray(translationEvents) && translationEvents.length > 0 ? (
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                      {translationEvents.map((ev: any, idx: number) => {
                        const dateNum = Date.parse(ev.timestamp);
                        const humanTime = isNaN(dateNum) ? ev.timestamp : new Intl.DateTimeFormat('en-US', { month: 'short', day: 'numeric', year: 'numeric', hour: 'numeric', minute: 'numeric', hour12: true }).format(new Date(dateNum));
                        return (
                          <div key={idx} className="p-5 bg-[#0a0a0a] border border-white/10 rounded-2xl flex flex-col justify-between items-start">
                            <div className="space-y-3 w-full">
                              <div className="flex justify-between items-start w-full">
                                <span className={cn("px-2.5 py-1 text-[10px] font-bold font-mono tracking-widest uppercase rounded-md", ev.intent === 'create_api' ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20" : "bg-blue-500/10 text-blue-400 border border-blue-500/20")}>
                                  {ev.intent || 'GENERAL_CONCEPT'}
                                </span>
                                <span className="text-[10px] font-mono text-gray-500">{humanTime}</span>
                              </div>
                              <div className="text-sm">
                                <span className="text-gray-400 text-xs">Result Product Type:</span><br/>
                                <span className="font-bold text-white tracking-wide">{ev.result || 'SaaS Starter'}</span>
                              </div>
                            </div>
                            
                            <button onClick={() => {
                              if (ev.concept) {
                                setInput(ev.concept);
                              }
                              setResult(ev.resultData);
                              setActiveTab('translator');
                            }} className="w-full mt-4 px-4 py-2.5 bg-white/5 hover:bg-emerald-400 text-gray-300 hover:text-black font-bold uppercase tracking-wider text-[11px] rounded-xl transition-all inline-flex justify-center items-center gap-2">
                              <Play size={14} /> Replay Session Analysis
                            </button>
                          </div>
                        );
                      })}
                    </div>
                  ) : (
                    <div className="border border-dashed border-white/10 rounded-2xl p-10 text-center text-gray-600 bg-black/20">
                      <p className="text-xs">No historic translation analysis events in the registry.</p>
                    </div>
                  )}
                </div>
              </motion.div>
            )}

            {/* TAB 6: ONE-CLICK ASSET MARKETPLACE */}
            {activeTab === 'marketplace' && (
              <motion.div key="marketplace" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-8">
                <header className="flex flex-col sm:flex-row justify-between sm:items-end gap-4">
                  <div>
                    <h2 className="text-3xl font-extrabold tracking-tight">Modules & Schema Marketplace</h2>
                    <p className="text-gray-400 text-xs">Deploy robust templates, AI agent models, database maps, and webhook bundles inside the workspace in 1 click.</p>
                  </div>

                  <div className="flex flex-wrap gap-1.5 bg-black p-1 rounded-xl border border-white/10">
                    {['All', 'Modules', 'Templates', 'Agents', 'Schemas', 'Connectors', 'Generated Products'].map(cat => (
                      <button
                        key={cat}
                        onClick={() => setMarketFilter(cat)}
                        className={cn(
                          "px-2.5 py-1 rounded-lg text-[10px] font-mono uppercase tracking-wider transition-all",
                          marketFilter === cat ? "bg-emerald-500 text-black font-extrabold" : "text-gray-400 hover:text-white hover:bg-white/5"
                        )}
                      >
                        {cat}
                      </button>
                    ))}
                  </div>
                </header>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
                  {filteredMarketItems.map(item => {
                    const isInstalled = installedIds.includes(item.id);
                    const isInstalling = installingId === item.id;
                    return (
                      <div key={item.id} className="p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 flex flex-col justify-between space-y-4">
                        <div className="space-y-2">
                          <div className="flex justify-between items-center">
                            <span className="text-[9px] font-mono font-bold text-emerald-400 bg-emerald-950/40 px-2 py-0.5 rounded">
                              {item.category.toUpperCase()}
                            </span>
                            <span className="text-[10px] font-mono text-gray-500">v{item.version}</span>
                          </div>
                          <h4 className="font-bold text-sm text-white">{item.name}</h4>
                          <p className="text-xs text-gray-400 leading-relaxed pt-1">{item.description}</p>
                        </div>

                        <div className="flex items-center justify-between border-t border-white/5 pt-4">
                          <div className="flex items-center gap-1.5 text-[9px] font-mono text-gray-500">
                            <span>Complexity:</span>
                            <span className={cn(
                              item.complexity === 'High' ? "text-pink-400" : item.complexity === 'Medium' ? "text-amber-400" : "text-emerald-400"
                            )}>{item.complexity}</span>
                          </div>

                          <button
                            onClick={() => installMarketplaceItem(item)}
                            disabled={isInstalled || isInstalling}
                            className={cn(
                              "px-3.5 py-1.5 rounded-lg text-xs font-bold font-mono uppercase tracking-wide transition-colors flex items-center gap-2",
                              isInstalled 
                                ? "bg-emerald-950/40 text-emerald-400 border border-emerald-950/60" 
                                : isInstalling
                                  ? "bg-white/10 text-white"
                                  : "bg-white text-black hover:bg-emerald-400"
                            )}
                          >
                            {isInstalling ? (
                              <>
                                <Loader2 className="animate-spin" size={12} /> Binding...
                              </>
                            ) : isInstalled ? (
                              <>
                                <Check size={12} /> Installed
                              </>
                            ) : (
                              'Install Asset'
                            )}
                          </button>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </motion.div>
            )}

            {/* TAB 7: EDIT SETTINGS */}
            {activeTab === 'settings' && (
              <motion.div key="settings" initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="space-y-10">
                <header>
                  <h2 className="text-3xl font-extrabold tracking-tight">System Settings</h2>
                  <p className="text-gray-400 text-xs">Configure local execution targets, select active compiler engines, and toggle user views.</p>
                </header>

                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  {/* Left: General settings */}
                  <div className="p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 space-y-6">
                    <h3 className="text-sm font-bold border-b border-white/5 pb-3">User & API Keys Parameters</h3>
                    
                    <div className="space-y-4">
                      <div className="grid grid-cols-2 gap-4">
                        <div>
                          <label className="text-[10px] font-mono text-gray-500 uppercase block mb-1">Developer User Name</label>
                          <input
                            type="text"
                            value={userSettings.name}
                            onChange={(e) => setUserSettings({...userSettings, name: e.target.value})}
                            className="w-full bg-black border border-white/10 rounded-lg p-2.5 text-xs text-white outline-none focus:border-emerald-500"
                          />
                        </div>
                        <div>
                          <label className="text-[10px] font-mono text-gray-500 uppercase block mb-1">Email Coordinates</label>
                          <input
                            type="email"
                            value={userSettings.email}
                            onChange={(e) => setUserSettings({...userSettings, email: e.target.value})}
                            className="w-full bg-black border border-white/10 rounded-lg p-2.5 text-xs text-white outline-none focus:border-emerald-500"
                          />
                        </div>
                      </div>

                      <div className="space-y-3 pt-2">
                        <label className="text-[10px] font-mono text-gray-500 uppercase block mb-1">Gemini API Key</label>
                        <input
                          type="password"
                          value={userSettings.geminiKey || ''}
                          onChange={(e) => setUserSettings({...userSettings, geminiKey: e.target.value})}
                          placeholder="AI Studio API Key"
                          className="w-full bg-black border border-white/10 rounded-lg p-2.5 text-xs text-white outline-none focus:border-emerald-500"
                        />
                        <label className="text-[10px] font-mono text-gray-500 uppercase block mt-3 mb-1">OpenAI API Key</label>
                        <input
                          type="password"
                          value={userSettings.openaiKey || ''}
                          onChange={(e) => setUserSettings({...userSettings, openaiKey: e.target.value})}
                          placeholder="sk-proj-..."
                          className="w-full bg-black border border-white/10 rounded-lg p-2.5 text-xs text-white outline-none focus:border-emerald-500"
                        />
                        <label className="text-[10px] font-mono text-gray-500 uppercase block mt-3 mb-1">Anthropic (Claude) API Key</label>
                        <input
                          type="password"
                          value={userSettings.anthropicKey || ''}
                          onChange={(e) => setUserSettings({...userSettings, anthropicKey: e.target.value})}
                          placeholder="sk-ant-..."
                          className="w-full bg-black border border-white/10 rounded-lg p-2.5 text-xs text-white outline-none focus:border-emerald-500"
                        />
                      </div>

                      <div className="space-y-3 pt-4 border-t border-white/5 mt-4">
                        <label className="text-[10px] font-mono text-gray-500 uppercase block mb-1">Active AI Model Compiler</label>
                        <select
                          value={userSettings.defaultModel}
                          onChange={(e) => setUserSettings({...userSettings, defaultModel: e.target.value})}
                          className="w-full bg-black border border-white/10 rounded-lg p-2.5 text-xs text-white outline-none focus:border-emerald-500"
                        >
                          <option value="gemini-2.5-pro">gemini-2.5-pro</option>
                          <option value="gpt-4o">gpt-4o</option>
                          <option value="claude-sonnet-4-6">claude-sonnet-4-6</option>
                        </select>

                        <button 
                          onClick={async () => {
                            try {
                              const res = await fetch("/api/settings/keys", {
                                method: 'POST',
                                headers: { 'Content-Type': 'application/json' },
                                body: JSON.stringify({
                                  geminiKey: userSettings.geminiKey,
                                  openaiKey: userSettings.openaiKey,
                                  anthropicKey: userSettings.anthropicKey,
                                  defaultModel: userSettings.defaultModel
                                })
                              });
                              if (!res.ok) {
                                const errData = await res.json();
                                setErrorStr(errData.error || "Failed to update keys.");
                              } else {
                                alert("Keys saved successfully.");
                              }
                            } catch (e) {
                              setErrorStr("Network error when saving keys.");
                            }
                          }}
                          className="w-full py-2 bg-white text-black text-xs font-bold font-mono tracking-wide rounded-lg hover:bg-emerald-400 transition-colors mt-2"
                        >
                          Save Settings
                        </button>
                        <div className="bg-orange-500/10 text-orange-400 p-2 text-[10px] font-mono rounded mt-2 text-center border border-orange-500/20">
                          ⚠️ Keys are stored in .env.local on your server. Never commit this file.
                        </div>
                      </div>

                      <div className="space-y-3 pt-4 border-t border-white/5 mt-4">
                        <label className="flex items-center gap-3 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={userSettings.autoSave}
                            onChange={(e) => setUserSettings({...userSettings, autoSave: e.target.checked})}
                            className="rounded border-white/10 bg-black text-emerald-500"
                          />
                          <span className="text-xs text-gray-300">Auto-Save Generated Snapshots</span>
                        </label>

                        <label className="flex items-center gap-3 cursor-pointer">
                          <input
                            type="checkbox"
                            checked={userSettings.nonCoderMode}
                            onChange={(e) => setUserSettings({...userSettings, nonCoderMode: e.target.checked})}
                            className="rounded border-white/10 bg-black text-emerald-500"
                          />
                          <span className="text-xs text-gray-300">Include Non-Coder explanation matrix blocks</span>
                        </label>
                      </div>
                    </div>
                  </div>

                  {/* Right: Theme settings selection */}
                  <div className="p-6 rounded-3xl bg-[#0a0a0a] border border-white/10 space-y-6">
                    <h3 className="text-sm font-bold border-b border-white/5 pb-3">Theme Accent Profile</h3>
                    <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                      {themes.map(t => (
                        <button
                          key={t.id}
                          onClick={() => setCurrentThemeId(t.id)}
                          className={cn(
                            "p-4 rounded-2xl border text-left bg-black/40 transition-all duration-300 flex justify-between items-center",
                            currentThemeId === t.id ? "border-emerald-500 shadow-[0_0_10px_rgba(16,185,129,0.1)]" : "border-white/5 hover:border-white/20"
                          )}
                        >
                          <div className="space-y-1">
                            <span className="text-xs font-bold pt-1">{t.name}</span>
                            <div className="flex gap-1.5 pt-1">
                              <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: t.colors.primary }} />
                              <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: t.colors.accent }} />
                            </div>
                          </div>
                          {currentThemeId === t.id && <Check size={16} className="text-emerald-400" />}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

          </AnimatePresence>
        </div>
      </main>
    </div>
  );
}

function NavItem({ active, onClick, icon: Icon, label }: { active: boolean; onClick: () => void; icon: any; label: string }) {
  return (
    <button
      onClick={onClick}
      className={cn(
        "w-full flex items-center gap-3 px-4 py-3 rounded-xl text-xs font-bold transition-all uppercase tracking-wider",
        active 
          ? "bg-emerald-500/10 text-emerald-400 border border-emerald-500/20" 
          : "text-gray-500 hover:text-white hover:bg-white/5"
      )}
    >
      <Icon size={18} className="flex-shrink-0" />
      <span className="hidden lg:block truncate">{label}</span>
    </button>
  );
}
