import { useEffect, useMemo, useState } from "react";
import {
  Activity, Archive, ArrowUpRight, BookOpen, Boxes, Check, ChevronDown,
  Clapperboard, Clock3, Film, FolderKanban, Gauge, HelpCircle, Layers3,
  Menu, Mic2, Plus, RefreshCw, Settings2, ShieldCheck, Sparkles, Upload,
  Video, WandSparkles, X
} from "lucide-react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const nav = [
  { label: "Overview", icon: Gauge },
  { label: "Story Studio", icon: BookOpen, soon: true },
  { label: "Character Studio", icon: Boxes, soon: true },
  { label: "Scene Studio", icon: Layers3, soon: true },
  { label: "Voice Studio", icon: Mic2, soon: true },
  { label: "Video Studio", icon: Clapperboard, soon: true },
  { label: "Batch Manager", icon: FolderKanban },
  { label: "Publishing", icon: Upload, soon: true },
];

function App() {
  const [section, setSection] = useState("Overview");
  const [overview, setOverview] = useState(null);
  const [projects, setProjects] = useState([]);
  const [batches, setBatches] = useState([]);
  const [health, setHealth] = useState("checking");
  const [modal, setModal] = useState("");
  const [title, setTitle] = useState("");
  const [concept, setConcept] = useState("");
  const [storyType, setStoryType] = useState("fiction");
  const [batchName, setBatchName] = useState("New production batch");
  const [notice, setNotice] = useState("");
  const [loading, setLoading] = useState(true);

  async function request(path, options = {}) {
    const response = await fetch(API + path, {
      headers: { "Content-Type": "application/json", ...(options.headers || {}) },
      ...options
    });
    if (!response.ok) {
      const body = await response.json().catch(() => ({}));
      throw new Error(body.detail || `Request failed (${response.status})`);
    }
    if (response.status === 204) return null;
    return response.json();
  }

  async function refresh() {
    try {
      const [o, p, b, h] = await Promise.all([
        request("/api/overview"), request("/api/projects"),
        request("/api/batches"), request("/api/health")
      ]);
      setOverview(o); setProjects(p); setBatches(b); setHealth(h.status);
    } catch (error) {
      setHealth("offline");
      setNotice(error.message + " — start the backend to connect the studio.");
    } finally { setLoading(false); }
  }

  useEffect(() => { refresh(); }, []);

  async function createProject(event) {
    event.preventDefault();
    try {
      await request("/api/projects", {
        method: "POST",
        body: JSON.stringify({ title, concept, story_type: storyType })
      });
      setTitle(""); setConcept(""); setModal("");
      setNotice("Project created.");
      refresh();
    } catch (error) { setNotice(error.message); }
  }

  async function createBatch(event) {
    event.preventDefault();
    try {
      await request("/api/batches", {
        method: "POST",
        body: JSON.stringify({ name: batchName, target_count: 10 })
      });
      setModal(""); setNotice("Batch created."); refresh();
    } catch (error) { setNotice(error.message); }
  }

  async function deleteProject(id) {
    if (!window.confirm("Delete this project? This cannot be undone.")) return;
    try { await request(`/api/projects/${id}`, { method: "DELETE" }); refresh(); }
    catch (error) { setNotice(error.message); }
  }

  const activeSection = nav.find(item => item.label === section);
  const pageSubtitle = useMemo(() => ({
    "Overview": "Your production desk, from first idea to final upload.",
    "Batch Manager": "Organise upcoming Shorts into manageable production runs."
  }[section] || "This workspace is planned for a later production phase."), [section]);

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <div className="brand-mark">B<span>.</span></div>
          <div><div className="brand-name">BLOCKTALES</div><div className="brand-sub">AUTO STUDIO</div></div>
        </div>
        <div className="workspace-label">WORKSPACE</div>
        <nav className="nav-list">
          {nav.map(({ label, icon: Icon, soon }) => (
            <button key={label} className={`nav-item ${section === label ? "selected" : ""}`}
              onClick={() => setSection(label)}>
              <Icon size={17} strokeWidth={1.8} />
              <span>{label}</span>
              {soon && <span className="nav-soon">SOON</span>}
            </button>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <button className="nav-item" onClick={() => setSection("Settings")}><Settings2 size={17}/>Settings</button>
          <div className="profile-card">
            <div className="profile-avatar">BT</div>
            <div className="profile-copy"><strong>BlockTales</strong><span>Creator workspace</span></div>
            <ChevronDown size={15} />
          </div>
          <div className="version">LOCAL BUILD · v0.1.0</div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="breadcrumb">BlockTales <span>/</span> {section}</div>
          <div className="top-actions">
            <div className={`connection ${health === "ok" ? "online" : "offline"}`}>
              <span className="connection-dot" />{health === "ok" ? "Local engine connected" : health === "checking" ? "Connecting…" : "Engine offline"}
            </div>
            <button className="icon-button" aria-label="Refresh" onClick={refresh}><RefreshCw size={16}/></button>
          </div>
        </header>

        <div className="page-content">
          <div className="page-heading">
            <div><div className="eyebrow">CREATOR WORKSPACE <span>·</span> PHASE 1</div>
              <h1>{section}</h1><p>{pageSubtitle}</p></div>
            <div className="heading-actions">
              {section === "Batch Manager" ?
                <button className="primary-button" onClick={() => setModal("batch")}><Plus size={16}/> New batch</button> :
                <button className="primary-button" onClick={() => setModal("project")}><Plus size={16}/> New project</button>}
            </div>
          </div>

          {notice && <div className="notice"><span>{notice}</span><button onClick={() => setNotice("")}><X size={14}/></button></div>}

          {section === "Overview" ? (
            <>
              <section className="welcome-panel">
                <div className="welcome-copy"><div className="welcome-kicker"><Sparkles size={14}/> YOUR NEXT STORY STARTS HERE</div>
                  <h2>Make something<br/><em>worth watching.</em></h2>
                  <p>Build your stories, shape your scenes, and bring every block to life — one Short at a time.</p>
                  <button className="light-button" onClick={() => setModal("project")}>Create a story <ArrowUpRight size={16}/></button>
                </div>
                <div className="welcome-art" aria-label="Abstract BlockTales brand artwork">
                  <div className="art-grid"></div><div className="art-block block-one"></div>
                  <div className="art-block block-two"></div><div className="art-block block-three"></div>
                  <div className="art-caption">EVERY BLOCK<br/>HAS A STORY<span>■</span></div>
                </div>
                <div className="welcome-index">01 <span>/</span> 08</div>
              </section>

              <div className="section-row"><div><h3>Studio overview</h3><p>A quick look at your production workspace.</p></div><span className="live-label"><i/> LIVE DATA</span></div>
              <div className="stats-grid">
                <Stat icon={BookOpen} label="STORY PROJECTS" value={overview?.project_count ?? "—"} note="Ideas in your library"/>
                <Stat icon={FolderKanban} label="PRODUCTION BATCHES" value={overview?.batch_count ?? "—"} note="Planned production runs"/>
                <Stat icon={Activity} label="ACTIVE BATCHES" value={overview?.active_batches ?? "—"} note="Currently processing"/>
                <Stat icon={Video} label="EXPORTED VIDEOS" value="0" note="Export engine coming later"/>
              </div>

              <div className="content-grid">
                <section className="panel project-panel">
                  <div className="panel-heading"><div><h3>Recent projects</h3><p>Your latest story ideas.</p></div>
                    <button className="text-button" onClick={() => setSection("Story Studio")}>View all <ArrowUpRight size={14}/></button></div>
                  {projects.length ? <div className="project-list">{projects.slice(0,5).map(project =>
                    <div className="project-row" key={project.id}><div className="project-icon"><BookOpen size={17}/></div>
                      <div className="project-info"><strong>{project.title}</strong><span>{project.story_type === "real_life" ? "Real-life story" : "Fictional story"} · {project.status}</span></div>
                      <button className="delete-button" onClick={() => deleteProject(project.id)} aria-label="Delete project"><X size={15}/></button>
                    </div>)}</div> :
                    <div className="empty-state"><div className="empty-icon"><BookOpen size={21}/></div><strong>No stories yet</strong><span>Your next idea belongs here.</span><button onClick={() => setModal("project")}>Create your first project <ArrowUpRight size={14}/></button></div>}
                </section>

                <section className="panel pipeline-panel">
                  <div className="panel-heading"><div><h3>Production pipeline</h3><p>The path from idea to upload.</p></div><span className="phase-tag">ROADMAP</span></div>
                  <div className="pipeline">
                    {[
                      ["01","Story development","Scripts & story structure",true],
                      ["02","Character & scenes","ROOK and 2.5D staging",false],
                      ["03","Voice & video","Narration, captions & edit",false],
                      ["04","Review & publish","Your approval before upload",false]
                    ].map(([n,name,desc,done]) => <div className="pipeline-step" key={n}>
                      <div className={`step-number ${done ? "done" : ""}`}>{done ? <Check size={14}/> : n}</div>
                      <div><strong>{name}</strong><span>{desc}</span></div><span className="step-state">{done ? "READY" : "PLANNED"}</span>
                    </div>)}
                  </div>
                </section>
              </div>
            </>
          ) : section === "Batch Manager" ? (
            <section className="panel table-panel"><div className="panel-heading"><div><h3>Production batches</h3><p>Each batch is prepared for up to 10 Shorts.</p></div></div>
              {batches.length ? <div className="batch-list">{batches.map(batch => <div className="batch-row" key={batch.id}>
                <div className="batch-symbol"><Layers3 size={18}/></div><div className="batch-copy"><strong>{batch.name}</strong><span>{batch.item_count || 0} linked projects · target {batch.target_count}</span></div><span className="status-pill">{batch.status}</span></div>)}</div> :
                <div className="empty-state"><div className="empty-icon"><FolderKanban size={21}/></div><strong>No batches created</strong><span>Group your upcoming stories into a production run.</span><button onClick={() => setModal("batch")}>Create a batch <ArrowUpRight size={14}/></button></div>}
            </section>
          ) : section === "Settings" ? (
            <section className="panel settings-panel"><div className="panel-heading"><div><h3>Studio configuration</h3><p>Current project defaults.</p></div><span className="phase-tag">READ ONLY · PHASE 1</span></div>
              <Setting label="Channel" value="BlockTales"/><Setting label="Tagline" value="Every Block Has a Story."/><Setting label="Visual production" value="2.5D"/><Setting label="Story AI" value="Hybrid (online + local fallback)"/><Setting label="Publishing" value="Manual approval required"/><Setting label="Batch target" value="10 videos"/><Setting label="Export target" value="720 × 1280 · 30 FPS"/><Setting label="Mascot" value="ROOK · BT-001 (assets not installed)"/>
            </section>
          ) : (
            <section className="coming-panel"><div className="coming-icon">{activeSection ? <activeSection.icon size={26}/> : <WandSparkles size={26}/>}</div>
              <div className="eyebrow">PLANNED FOR A LATER PHASE</div><h2>{section} is on the roadmap.</h2>
              <p>This section will become functional as its production engine is implemented. Phase 1 focuses on the dashboard, project library, batches and local foundation.</p>
              <div className="coming-note"><ShieldCheck size={16}/> Your existing projects and settings are stored locally in SQLite.</div>
            </section>
          )}

          <footer className="footer"><span>BLOCKTALES AUTO STUDIO <b>·</b> EVERY BLOCK HAS A STORY.</span><span>BUILT FOR THE NEXT STORY.</span></footer>
        </div>
      </main>

      {modal && <div className="modal-backdrop" onMouseDown={e => e.target === e.currentTarget && setModal("")}>
        <form className="modal" onSubmit={modal === "project" ? createProject : createBatch}>
          <div className="modal-top"><div><div className="eyebrow">NEW {modal === "project" ? "STORY PROJECT" : "PRODUCTION RUN"}</div><h2>{modal === "project" ? "Start with an idea." : "Create a batch."}</h2></div><button type="button" className="icon-button" onClick={() => setModal("")}><X size={17}/></button></div>
          {modal === "project" ? <>
            <label>Project title<input autoFocus required maxLength="120" value={title} onChange={e => setTitle(e.target.value)} placeholder="Give your story a name"/></label>
            <label>Story type<select value={storyType} onChange={e => setStoryType(e.target.value)}><option value="fiction">Original fictional story</option><option value="real_life">Real-life story</option></select></label>
            <label>Concept<textarea value={concept} onChange={e => setConcept(e.target.value)} rows="4" placeholder="What's the story about? A rough idea is enough."/></label>
          </> : <><label>Batch name<input autoFocus required value={batchName} onChange={e => setBatchName(e.target.value)} maxLength="120"/></label><div className="batch-hint"><Layers3 size={17}/> Target size: <strong>10 Shorts</strong><span>Sequential processing will be used in a later phase.</span></div></>}
          <div className="modal-actions"><button type="button" className="secondary-button" onClick={() => setModal("")}>Cancel</button><button className="primary-button" type="submit"><Plus size={15}/> Create {modal === "project" ? "project" : "batch"}</button></div>
        </form>
      </div>}
      {loading && <div className="loading-line"/>}
    </div>
  );
}

function Stat({ icon: Icon, label, value, note }) {
  return <div className="stat-card"><div className="stat-top"><span>{label}</span><Icon size={17}/></div><div className="stat-value">{value}</div><div className="stat-note">{note}</div></div>;
}
function Setting({ label, value }) {
  return <div className="setting-row"><span>{label}</span><strong>{value}</strong></div>;
}

export default App;
