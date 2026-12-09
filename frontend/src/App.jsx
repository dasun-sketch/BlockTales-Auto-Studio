import { useCallback, useEffect, useState } from "react";
import {
  Activity, ArrowUpRight, BookOpen, Boxes, Check, ChevronDown, Clapperboard,
  Download, FileVideo, FolderKanban, Gauge, Layers3, Mic2, Plus, RefreshCw, Film,
  Settings2, ShieldCheck, Sparkles, Upload, Video, WandSparkles, X, Save,
  Play, AlertTriangle, Clock3
} from "lucide-react";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const nav = [
  { label: "Overview", icon: Gauge },
  { label: "Story Studio", icon: BookOpen },
  { label: "Character Studio", icon: Boxes },
  { label: "Scene Studio", icon: Layers3 },
  { label: "Footage Library", icon: Film },
  { label: "Voice Studio", icon: Mic2 },
  { label: "Video Studio", icon: Clapperboard },
  { label: "Batch Manager", icon: FolderKanban },
  { label: "Publishing", icon: Upload },
];

async function api(path, options = {}) {
  const response = await fetch(API + path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = body.detail;
    throw new Error(typeof detail === "string" ? detail : detail?.message || JSON.stringify(detail) || `Request failed (${response.status})`);
  }
  if (response.status === 204) return null;
  return response.json();
}

export default function App() {
  const [section, setSection] = useState("Overview");
  const [overview, setOverview] = useState(null);
  const [projects, setProjects] = useState([]);
  const [batches, setBatches] = useState([]);
  const [queue, setQueue] = useState({jobs:[],counts:{},worker:"unknown"});
  const [exportsList, setExportsList] = useState([]);
  const [capabilities, setCapabilities] = useState(null);
  const [health, setHealth] = useState("checking");
  const [selectedId, setSelectedId] = useState("");
  const [script, setScript] = useState(null);
  const [notice, setNotice] = useState("");
  const [busy, setBusy] = useState("");
  const [modal, setModal] = useState("");
  const [title, setTitle] = useState("");
  const [concept, setConcept] = useState("");
  const [storyType, setStoryType] = useState("fiction");
  const [batchName, setBatchName] = useState("Shorts batch");
  const [batchTarget, setBatchTarget] = useState(10);

  const selectedProject = projects.find(p => String(p.id) === String(selectedId));

  const refresh = useCallback(async () => {
    try {
      const [o,p,b,e,h,c,q] = await Promise.all([
        api("/api/overview"), api("/api/projects"), api("/api/batches"),
        api("/api/exports"), api("/api/health"), api("/api/capabilities"), api("/api/queue")
      ]);
      setOverview(o); setProjects(p); setBatches(b); setExportsList(e); setQueue(q);
      setHealth(h.status); setCapabilities(c);
      setSelectedId(current => current || (p[0] ? String(p[0].id) : ""));
    } catch (error) {
      setHealth("offline"); setNotice(error.message + " — start the backend to connect the studio.");
    }
  }, []);

  useEffect(() => { refresh(); }, [refresh]);

  useEffect(() => {
    if (section !== "Batch Manager") return;
    const timer = window.setInterval(() => refresh(), 2500);
    return () => window.clearInterval(timer);
  }, [section, refresh]);

  useEffect(() => {
    let cancelled = false;
    async function loadScript() {
      if (!selectedId) { setScript(null); return; }
      setScript(null);
      try {
        const value = await api(`/api/projects/${selectedId}/script`);
        if (!cancelled) setScript(value);
      } catch {
        if (!cancelled) setScript(null);
      }
    }
    loadScript();
    return () => { cancelled = true; };
  }, [selectedId]);

  async function createProject(event) {
    event.preventDefault();
    setBusy("create");
    try {
      const project = await api("/api/projects", { method:"POST", body:JSON.stringify({title,concept,story_type:storyType}) });
      await refresh(); setSelectedId(String(project.id)); setTitle(""); setConcept(""); setModal("");
      setSection("Story Studio"); setNotice("Project created. Generate its first story draft when you're ready.");
    } catch (e) { setNotice(e.message); }
    finally { setBusy(""); }
  }

  async function createBatch(event) {
    event.preventDefault(); setBusy("batch");
    try {
      await api("/api/batches", { method:"POST", body:JSON.stringify({name:batchName,target_count:Number(batchTarget)}) });
      await refresh(); setModal(""); setNotice("Production batch created.");
    } catch (e) { setNotice(e.message); }
    finally { setBusy(""); }
  }

  async function generateScript() {
    if (!selectedId) return setNotice("Create or select a project first.");
    setBusy("generate");
    try {
      const value = await api(`/api/projects/${selectedId}/generate`, {method:"POST"});
      setScript(value); await refresh(); setNotice(`Draft generated with ${value.generation_mode==="openrouter"?"OpenRouter AI":"the offline story engine"}. Review and edit it before production.`);
    } catch (e) { setNotice(e.message); }
    finally { setBusy(""); }
  }

  async function saveScript() {
    if (!selectedId || !script) return false;
    setBusy("save");
    try {
      const payload = {logline:script.logline || "",hook:script.hook || "",narration:script.narration || "",
        disclaimer:script.disclaimer || "",scenes:script.scenes || []};
      const saved = await api(`/api/projects/${selectedId}/script`, {method:"PUT",body:JSON.stringify(payload)});
      setScript(saved); await refresh(); setNotice("Script and scene plan saved locally.");
      return true;
    } catch (e) { setNotice(e.message); return false; }
    finally { setBusy(""); }
  }

  async function runAction(kind, options = {}) {
    if (!selectedId) return setNotice("Create or select a project first.");
    setBusy(kind);
    try {
      if (kind === "voice") {
        const result = await api(`/api/projects/${selectedId}/voice`, {method:"POST",body:JSON.stringify(options)});
        setNotice(`Narration generated: ${result.file_name} · ${result.voice}`); return result;
      } else if (kind === "render") {
        if (script && !(await saveScript())) return null;
        const result = await api(`/api/projects/${selectedId}/render`, {method:"POST"});
        setNotice(`Video exported: ${result.file_name} (${Math.round(result.size_bytes/1024)} KB)`);
        await refresh(); setSection("Video Studio");
      }
    } catch (e) { setNotice(e.message); return null; }
    finally { setBusy(""); }
  }

  async function approveProject(id) {
    if(!script)return setNotice("Generate a script before approving this project.");
    setBusy("approve");
    try {
      const saved=await api(`/api/projects/${id}/script`,{method:"PUT",body:JSON.stringify({logline:script.logline||"",hook:script.hook||"",narration:script.narration||"",disclaimer:script.disclaimer||"",scenes:script.scenes||[]})});
      setScript(saved);
      await api(`/api/projects/${id}?status=approved`, {method:"PATCH"});
      await refresh(); setNotice("Script saved and approved for production. This does not approve publishing.");
    }
    catch(e){setNotice(e.message);}
    finally{setBusy("");}
  }

  async function assignProject(batchId, projectId) {
    try { await api(`/api/batches/${batchId}/projects/${projectId}`, {method:"POST"}); await refresh(); setNotice("Project added to the batch."); }
    catch(e){setNotice(e.message);}
  }

  async function runBatch(batchId) {
    if(!window.confirm("Add all approved, valid projects in this batch to the persistent render queue? Rendering runs one video at a time and can continue while this window stays open.")) return;
    setBusy("batch-run");
    try {
      const result=await api(`/api/batches/${batchId}/enqueue`,{method:"POST"});
      await refresh();
      setNotice(`Queued ${result.queued} video(s). ${result.skipped.length} project(s) were skipped.`);
    } catch(e){setNotice(e.message);}
    finally{setBusy("");}
  }

  async function controlBatch(batchId, action) {
    try {
      const result=await api(`/api/batches/${batchId}/${action}`,{method:"POST"});
      await refresh(); setNotice(action==="pause"?"Batch paused after the current render.":"Batch resumed.");
    } catch(e){setNotice(e.message);}
  }

  async function retryJob(jobId) {
    try { await api(`/api/queue/jobs/${jobId}/retry`,{method:"POST"}); await refresh(); setNotice("Render job returned to the queue."); }
    catch(e){setNotice(e.message);}
  }

  async function deleteProject(id) {
    if (!window.confirm("Delete this project and its saved scripts/exports?")) return;
    try { await api(`/api/projects/${id}`,{method:"DELETE"}); if(String(id)===selectedId){setSelectedId("");setScript(null);} await refresh(); }
    catch(e){setNotice(e.message);}
  }

  function updateScene(index, key, value) {
    setScript(current => ({...current,scenes:current.scenes.map((scene,i)=>i===index?{...scene,[key]:value}:scene)}));
  }

  const heading = {
    "Overview":"Your production desk, from first idea to final upload.",
    "Story Studio":"Create, shape and approve the stories behind your Shorts.",
    "Character Studio":"Manage recurring characters and visual identity.",
    "Scene Studio":"Shape the visual beats that carry each story.",
    "Voice Studio":"Generate narration with your laptop's built-in speech engine.",
    "Video Studio":"Render, review and collect your vertical video exports.",
    "Batch Manager":"Organise projects into sequential production runs.",
    "Publishing":"Review exports and prepare your approved upload workflow.",
    "Settings":"Studio configuration and local engine status."
  }[section];

  return <div className="app-shell">
    <aside className="sidebar">
      <div className="brand"><div className="brand-mark">B<span>.</span></div><div><div className="brand-name">BLOCKTALES</div><div className="brand-sub">AUTO STUDIO</div></div></div>
      <div className="workspace-label">WORKSPACE</div>
      <nav className="nav-list">{nav.map(({label,icon:Icon})=><button key={label} className={`nav-item ${section===label?"selected":""}`} onClick={()=>setSection(label)}><Icon size={17}/><span>{label}</span></button>)}</nav>
      <div className="sidebar-bottom"><button className={`nav-item ${section==="Settings"?"selected":""}`} onClick={()=>setSection("Settings")}><Settings2 size={17}/><span>Settings</span></button>
        <div className="profile-card"><div className="profile-avatar">BT</div><div className="profile-copy"><strong>BlockTales</strong><span>Creator workspace</span></div><ChevronDown size={15}/></div>
        <div className="version">LOCAL BUILD · v0.8.0</div>
      </div>
    </aside>

    <main className="main-area">
      <header className="topbar"><div className="breadcrumb">BlockTales <span>/</span> {section}</div>
        <div className="top-actions"><div className={`connection ${health==="ok"?"online":"offline"}`}><span className="connection-dot"/>{health==="ok"?"Local engine connected":health==="checking"?"Connecting…":"Engine offline"}</div><button className="icon-button" onClick={refresh} aria-label="Refresh"><RefreshCw size={16}/></button></div>
      </header>

      <div className="page-content">
        <div className="page-heading"><div><div className="eyebrow">CREATOR WORKSPACE <span>·</span> LOCAL PRODUCTION</div><h1>{section}</h1><p>{heading}</p></div>
          <div className="heading-actions">{section==="Batch Manager"?<button className="primary-button" onClick={()=>setModal("batch")}><Plus size={16}/> New batch</button>:<button className="primary-button" onClick={()=>setModal("project")}><Plus size={16}/> New project</button>}</div>
        </div>
        {notice&&<div className="notice"><span>{notice}</span><button onClick={()=>setNotice("")}><X size={14}/></button></div>}

        {section==="Overview"&&<Overview overview={overview} projects={projects} exportsList={exportsList} onCreate={()=>setModal("project")} onOpen={id=>{setSelectedId(String(id));setSection("Story Studio");}}/>}
        {section==="Story Studio"&&<StoryStudio projects={projects} selectedId={selectedId} setSelectedId={setSelectedId} selectedProject={selectedProject} script={script} setScript={setScript} onGenerate={generateScript} onSave={saveScript} onDelete={deleteProject} onApprove={()=>approveProject(selectedId)} busy={busy}/>}
        {section==="Character Studio"&&<CharacterStudio onNotice={setNotice}/>}
        {section==="Scene Studio"&&<SceneStudio projects={projects} selectedId={selectedId} setSelectedId={setSelectedId} script={script} updateScene={updateScene} onSave={saveScript} busy={busy}/>}
        {section==="Footage Library"&&<FootageLibrary onNotice={setNotice}/> }
        {section==="Voice Studio"&&<VoiceStudio projects={projects} selectedId={selectedId} setSelectedId={setSelectedId} script={script} setScript={setScript} onVoice={settings=>runAction("voice",settings)} busy={busy}/>}
        {section==="Video Studio"&&<VideoStudio projects={projects} selectedId={selectedId} setSelectedId={setSelectedId} exportsList={exportsList} onRender={()=>runAction("render")} busy={busy} capabilities={capabilities}/>}
        {section==="Batch Manager"&&<BatchManager batches={batches} projects={projects} queue={queue} onCreate={()=>setModal("batch")} onAssign={assignProject} onRun={runBatch} onPause={id=>controlBatch(id,"pause")} onResume={id=>controlBatch(id,"resume")} onRetry={retryJob} busy={busy}/>}
        {section==="Publishing"&&<Publishing exportsList={exportsList}/>}
        {section==="Settings"&&<Settings capabilities={capabilities}/>}
        <footer className="footer"><span>BLOCKTALES AUTO STUDIO <b>·</b> EVERY BLOCK HAS A STORY.</span><span>LOCAL-FIRST · APPROVAL REQUIRED</span></footer>
      </div>
    </main>

    {modal&&<div className="modal-backdrop" onMouseDown={e=>e.target===e.currentTarget&&setModal("")}><form className="modal" onSubmit={modal==="project"?createProject:createBatch}>
      <div className="modal-top"><div><div className="eyebrow">NEW {modal==="project"?"STORY PROJECT":"PRODUCTION BATCH"}</div><h2>{modal==="project"?"Start with an idea.":"Create a batch."}</h2></div><button type="button" className="icon-button" onClick={()=>setModal("")}><X size={17}/></button></div>
      {modal==="project"?<><label>Project title<input autoFocus required maxLength="120" value={title} onChange={e=>setTitle(e.target.value)} placeholder="Give your story a name"/></label><label>Story type<select value={storyType} onChange={e=>setStoryType(e.target.value)}><option value="fiction">Original fictional story</option><option value="real_life">Real-life story draft</option></select></label><label>Story concept<textarea rows="4" value={concept} onChange={e=>setConcept(e.target.value)} placeholder="Describe the idea in a sentence or two."/></label></>:<><label>Batch name<input autoFocus required value={batchName} onChange={e=>setBatchName(e.target.value)}/></label><label>Target videos<select value={batchTarget} onChange={e=>setBatchTarget(e.target.value)}>{[5,10,15,20,30,50].map(n=><option key={n} value={n}>{n} videos</option>)}</select></label></>}
      <div className="modal-actions"><button type="button" className="secondary-button" onClick={()=>setModal("")}>Cancel</button><button className="primary-button" type="submit" disabled={!!busy}><Plus size={15}/> Create</button></div>
    </form></div>}
  </div>;
}

function Panel({title,subtitle,children,action}){return <section className="panel"><div className="panel-heading"><div><h3>{title}</h3>{subtitle&&<p>{subtitle}</p>}</div>{action}</div>{children}</section>}
function Empty({title,desc,action}){return <div className="empty-state"><div className="empty-icon"><BookOpen size={21}/></div><strong>{title}</strong><span>{desc}</span>{action}</div>}
function Stat({icon:Icon,label,value,note}){return <div className="stat-card"><div className="stat-top"><span>{label}</span><Icon size={17}/></div><div className="stat-value">{value??"—"}</div><div className="stat-note">{note}</div></div>}
function Overview({overview,projects,exportsList,onCreate,onOpen}){return <>
  <section className="welcome-panel"><div className="welcome-copy"><div className="welcome-kicker"><Sparkles size={14}/> YOUR NEXT STORY STARTS HERE</div><h2>Make something<br/><em>worth watching.</em></h2><p>Build your stories, shape your scenes, and bring every block to life — one Short at a time.</p><button className="light-button" onClick={onCreate}>Create a story <ArrowUpRight size={16}/></button></div><div className="welcome-art"><div className="art-grid"/><div className="art-block block-one"/><div className="art-block block-two"/><div className="art-block block-three"/><div className="art-caption">EVERY BLOCK<br/>HAS A STORY<span>■</span></div></div><div className="welcome-index">01 <span>/</span> 09</div></section>
  <div className="section-row"><div><h3>Studio overview</h3><p>A live view of your local production workspace.</p></div><span className="live-label"><i/> LIVE DATA</span></div>
  <div className="stats-grid"><Stat icon={BookOpen} label="STORY PROJECTS" value={overview?.project_count} note="Ideas in your library"/><Stat icon={FolderKanban} label="PRODUCTION BATCHES" value={overview?.batch_count} note="Planned production runs"/><Stat icon={Video} label="VIDEO EXPORTS" value={overview?.export_count} note="Rendered MP4 files"/><Stat icon={Activity} label="ACTIVE BATCHES" value={overview?.active_batches} note="Currently processing"/></div>
  <div className="content-grid"><Panel title="Recent projects" subtitle="Open a project to continue production.">{projects.length?<div className="project-list">{projects.slice(0,6).map(p=><button className="project-row clickable" key={p.id} onClick={()=>onOpen(p.id)}><div className="project-icon"><BookOpen size={17}/></div><div className="project-info"><strong>{p.title}</strong><span>{p.story_type==="real_life"?"Real-life draft":"Fiction"} · {p.status}</span></div><ArrowUpRight size={15}/></button>)}</div>:<Empty title="No stories yet" desc="Create your first project to begin."/>}</Panel>
  <Panel title="Production checklist" subtitle="The local MVP production path."><div className="pipeline">{[["01","Create a story","Generate and edit a premise-aware seven-beat story",true],["02","Plan scenes","Edit narration, action and camera direction",true],["03","Generate narration","Preview the selected Windows SAPI voice",true],["04","Assign gameplay footage","Import original or rights-cleared clips",true],["05","Render your Short","720 × 1280 MP4 using FFmpeg",true],["06","Review and publish","Review the export; approve upload separately",false]].map(([n,t,d,ready])=><div className="pipeline-step" key={n}><div className={`step-number ${ready?"done":""}`}>{ready?<Check size={14}/>:n}</div><div><strong>{t}</strong><span>{d}</span></div><span className="step-state">{ready?"AVAILABLE":"MANUAL"}</span></div>)}</div></Panel></div>
  {exportsList.length>0&&<div className="small-note"><FileVideo size={15}/> {exportsList.length} rendered video(s) are ready in Video Studio.</div>}
</>}
function ProjectPicker({projects,selectedId,setSelectedId}){return <label className="picker-label">CURRENT PROJECT<select value={selectedId} onChange={e=>setSelectedId(e.target.value)}><option value="">Select a project</option>{projects.map(p=><option key={p.id} value={p.id}>{p.title}</option>)}</select></label>}
function StoryStudio({projects,selectedId,setSelectedId,selectedProject,script,setScript,onGenerate,onSave,onDelete,onApprove,busy}){return <div className="studio-columns"><div className="studio-main"><Panel title="Story workspace" subtitle="ROOK tells every story in first person — the narration is written as if he is speaking directly to the viewer."><ProjectPicker projects={projects} selectedId={selectedId} setSelectedId={setSelectedId}/>{selectedProject&&<div className="selected-project"><div><strong>{selectedProject.title}</strong><span>{selectedProject.story_type==="real_life"?"Real-life story — verify all claims":"Original fiction"}</span></div><button className="delete-button" onClick={()=>onDelete(selectedProject.id)} title="Delete project"><X size={15}/></button></div>}
  {!selectedProject?<Empty title="Choose a project" desc="Create a project using the New project button above."/>:<><div className="action-strip"><button className="primary-button" onClick={onGenerate} disabled={!!busy}><WandSparkles size={15}/>{busy==="generate"?"Generating…":"Generate story draft"}</button><button className="secondary-button" onClick={onSave} disabled={!script||!!busy}><Save size={15}/> Save edits</button><button className="secondary-button" onClick={onApprove} disabled={!script||!!busy}><Check size={15}/> Approve script</button></div>
  {script?<><label className="field-label">LOGLINE<input value={script.logline||""} onChange={e=>setScript({...script,logline:e.target.value})}/></label><label className="field-label">OPENING HOOK<textarea rows="2" value={script.hook||""} onChange={e=>setScript({...script,hook:e.target.value})}/></label><div className="pov-banner"><strong>ROOK POV · FIRST PERSON</strong><span>Use “I”, “me” and “my”. ROOK is telling the story himself — not an outside narrator describing him.</span></div><label className="field-label">FULL NARRATION · ROOK'S VOICE<textarea rows="12" value={script.narration||""} onChange={e=>setScript({...script,narration:e.target.value})}/></label>{(script.cast||script.scenes?.[0]?.cast)?.length>0&&<section className="story-cast"><h3>CHARACTER BIBLE</h3><div className="story-cast-grid">{(script.cast||script.scenes[0].cast).map(ch=><article key={ch.id}><strong>{ch.name}</strong><small>{ch.id} · {ch.role}</small><p>{ch.personality}</p><small>LOOK · {ch.visual_identity}</small><small>VOICE · {ch.voice_direction}</small></article>)}</div></section>}<section className="storyboard"><h3>SCENE-BY-SCENE STORYBOARD</h3>{(script.scenes||[]).map((scene,i)=><article key={scene.position||i} className="storyboard-scene"><header><b>{String(i+1).padStart(2,"0")} · {scene.beat}</b><span>{scene.duration||0}s</span></header><p><strong>LOCATION</strong> {scene.location||"Not specified"}</p><p><strong>ACTION</strong> {scene.action||scene.visual||"Not specified"}</p><p><strong>CAMERA</strong> {scene.camera||"Not specified"}</p>{scene.dialogue?.length>0&&<div className="scene-dialogue"><strong>DIALOGUE DIRECTION</strong>{scene.dialogue.map((line,j)=><p key={j}><b>{line.speaker}</b> ({line.emotion}): “{line.line}”</p>)}</div>}{scene.sfx?.length>0&&<small>SOUND · {scene.sfx.join(" · ")}</small>}</article>)}</section><div className="disclaimer"><AlertTriangle size={15}/>{script.disclaimer||"Review this draft before production."}</div><div className="script-footer"><span>{(script.narration||"").trim().split(/\s+/).filter(Boolean).length} words · {script.scenes?.length||0} scenes</span><span>Autosave is not enabled — use Save edits.</span></div></>:<Empty title="No script generated" desc="Generate a local draft, then edit it before creating scenes and narration."/>}</>}</Panel></div>
  <aside className="studio-side"><Panel title="Project library" subtitle={`${projects.length} saved project(s)`}>{projects.length?<div className="library-list">{projects.map(p=><button key={p.id} className={`library-item ${String(p.id)===String(selectedId)?"active":""}`} onClick={()=>setSelectedId(String(p.id))}><BookOpen size={15}/><span>{p.title}</span><small>{p.status}</small></button>)}</div>:<p className="muted">Your projects will appear here.</p>}</Panel><Panel title="Story structure" subtitle="A short, clear narrative arc."><div className="beat-list">{["Hook","Setup","Problem","Escalation","Twist","Climax","Payoff"].map((b,i)=><div key={b}><b>0{i+1}</b><span>{b}</span></div>)}</div></Panel></aside></div>}
function CharacterStudio({onNotice}){
  const [assets,setAssets]=useState([]);
  const [slot,setSlot]=useState("front");
  const [file,setFile]=useState(null);
  const [sheet,setSheet]=useState(null);
  const [uploading,setUploading]=useState(false);
  const [sheetProgress,setSheetProgress]=useState("");
  const loadAssets=useCallback(async()=>{
    try{const response=await api("/api/characters/rook/assets");setAssets(response.assets||[]);}catch(e){onNotice(e.message);}
  },[onNotice]);
  useEffect(()=>{loadAssets();},[loadAssets]);
  async function removeAsset(name){
    const assetSlot=name.split(".")[0];
    if(!window.confirm("Remove the "+assetSlot.toUpperCase()+" character asset?"))return;
    try{
      const response=await fetch(API+"/api/characters/rook/assets/"+assetSlot,{method:"DELETE"});
      const result=await response.json();
      if(!response.ok)throw new Error(result.detail||"Asset removal failed.");
      await loadAssets();onNotice("Removed ROOK "+assetSlot+" asset.");
    }catch(e){onNotice(e.message);}
  }
  async function uploadOne(assetSlot,blob){
    const form=new FormData();form.append("slot",assetSlot);form.append("file",blob,"rook-"+assetSlot+".png");
    const response=await fetch(API+"/api/characters/rook/assets",{method:"POST",body:form});
    const result=await response.json();
    if(!response.ok)throw new Error(result.detail||("Upload failed for "+assetSlot+"."));
    return result;
  }
  async function upload(event){
    event.preventDefault();
    if(!file)return onNotice("Choose an image first.");
    setUploading(true);
    try{const result=await uploadOne(slot,file);setFile(null);event.target.reset();await loadAssets();onNotice("ROOK asset uploaded: "+result.name);}
    catch(e){onNotice(e.message);}finally{setUploading(false);}
  }
  function cropCharacter(source,box){
    return new Promise((resolve,reject)=>{
      const image=new Image();
      image.onload=()=>{
        const sx=Math.round(box[0]*image.naturalWidth),sy=Math.round(box[1]*image.naturalHeight);
        const sw=Math.round(box[2]*image.naturalWidth),sh=Math.round(box[3]*image.naturalHeight);
        const canvas=document.createElement("canvas");canvas.width=sw;canvas.height=sh;
        const context=canvas.getContext("2d",{willReadFrequently:true});
        context.drawImage(image,sx,sy,sw,sh,0,0,sw,sh);
        const pixels=context.getImageData(0,0,sw,sh),data=pixels.data;
        const visited=new Uint8Array(sw*sh),stack=[];
        const isBackdrop=(i)=>{const r=data[i*4],g=data[i*4+1],b=data[i*4+2];return b>r*1.12&&b>g*0.88&&r>42&&b>85;};
        const add=(x,y)=>{const p=y*sw+x;if(!visited[p]&&isBackdrop(p)){visited[p]=1;stack.push(p);}};
        for(let x=0;x<sw;x++){add(x,0);add(x,sh-1);}
        for(let y=0;y<sh;y++){add(0,y);add(sw-1,y);}
        while(stack.length){
          const p=stack.pop(),x=p%sw,y=(p/sw)|0;
          data[p*4+3]=0;
          if(x>0)add(x-1,y);if(x<sw-1)add(x+1,y);if(y>0)add(x,y-1);if(y<sh-1)add(x,y+1);
        }
        context.putImageData(pixels,0,0);
        canvas.toBlob(blob=>blob?resolve(blob):reject(new Error("Could not prepare a character crop.")),"image/png");
      };
      image.onerror=()=>reject(new Error("The reference sheet could not be read."));
      image.src=source;
    });
  }
  async function importSheet(){
    if(!sheet)return onNotice("Choose the ROOK reference sheet first.");
    setUploading(true);setSheetProgress("Preparing character views…");
    try{
      const source=URL.createObjectURL(sheet);
      const crops=[
        ["front",[0.225,0.008,0.18,0.385]],
        ["side",[0.405,0.008,0.135,0.385]],
        ["back",[0.535,0.008,0.17,0.385]],
        ["idle",[0.075,0.455,0.17,0.255]],
        ["walk",[0.505,0.455,0.145,0.255]]
      ];
      for(let i=0;i<crops.length;i++){
        setSheetProgress("Importing "+crops[i][0].toUpperCase()+" view ("+(i+1)+"/"+crops.length+")…");
        const blob=await cropCharacter(source,crops[i][1]);
        await uploadOne(crops[i][0],blob);
      }
      URL.revokeObjectURL(source);setSheet(null);await loadAssets();
      onNotice("ROOK reference sheet imported. Front, side, back, idle and action crops are now in the local asset library.");
    }catch(e){onNotice(e.message);}
    finally{setUploading(false);setSheetProgress("");}
  }
  return <div className="studio-columns">
    <div className="studio-main"><Panel title="ROOK · BT-001" subtitle="Import the approved reference sheet or replace individual character views.">
      <div className="rook-reference-preview"><div className="rook-reference-art"><div className="rook-drawing"><div className="rook-hair"/><div className="rook-head"><i/><i/></div><div className="rook-body"><b/></div><div className="rook-legs"/></div></div><div><div className="eyebrow">CHARACTER ASSET STATUS</div><h2>{assets.length?"ROOK reference assets installed.":"Waiting for the approved ROOK artwork."}</h2><p className="muted">Imported views are saved locally and reused by the video and thumbnail renderers. This prepares clean pose images; it does not create a skeletal rig.</p></div></div>
      <div className="sheet-import"><div className="eyebrow">ONE-STEP REFERENCE SHEET IMPORT</div><label className="sheet-file">REFERENCE SHEET<input type="file" accept="image/png,image/jpeg,image/webp" onChange={e=>setSheet(e.target.files?.[0]||null)}/></label><button className="primary-button" type="button" onClick={importSheet} disabled={uploading||!sheet}><Upload size={15}/>{uploading?(sheetProgress||"Importing…"):"Import ROOK reference sheet"}</button><p className="muted small">Automatically extracts front, side, back, idle and action views from the BlockTales reference-sheet layout. Purple background pixels connected to the crop edges are made transparent.</p></div>
      <form className="asset-upload" onSubmit={upload}><div className="eyebrow">INDIVIDUAL ASSET REPLACEMENT</div><label>ASSET SLOT<select value={slot} onChange={e=>setSlot(e.target.value)}>{["front","side","back","idle","happy","angry","surprised","walk"].map(x=><option key={x} value={x}>{x.toUpperCase()}</option>)}</select></label><label>IMAGE FILE<input type="file" accept="image/png,image/jpeg,image/webp" onChange={e=>setFile(e.target.files?.[0]||null)}/></label><button className="secondary-button" type="submit" disabled={uploading||!file}><Plus size={15}/>{uploading?"Uploading…":"Upload selected asset"}</button><p className="muted small">PNG, JPEG or WebP · maximum 8 MB per image. Individual expressions can be added here.</p></form>
    </Panel></div>
    <aside className="studio-side"><Panel title="Asset library" subtitle={assets.length+" uploaded image(s)"}>{assets.length?<div className="asset-grid">{assets.map(asset=><div className="asset-item" key={asset.name}><img src={API+asset.url+"?v="+asset.updated_at} alt={asset.name}/><strong>{asset.name}</strong><span>{Math.max(1,Math.round(asset.size_bytes/1024))} KB</span><button type="button" className="asset-remove" onClick={()=>removeAsset(asset.name)}>Remove</button></div>)}</div>:<p className="muted">No character images yet. Import the reference sheet to install the main views in one step.</p>}</Panel><Panel title="Permanent identity rules" subtitle="Keep these consistent across every appearance."><ul className="identity-list"><li>White / silver messy spiky hair</li><li>Black hoodie with small white star emblem</li><li>Charcoal pants and white sneakers</li><li>Light neutral skin and expressive dark eyes</li><li>Consistent face and body proportions</li></ul></Panel><Panel title="Renderer behaviour" subtitle="How these assets are used"><p className="muted small">Scene renders prefer the matching expression, then the idle image, then the front reference. Thumbnails prefer the selected expression and fall back to the front view.</p></Panel></aside>
  </div>;
}
function SceneStudio({projects,selectedId,setSelectedId,script,updateScene,onSave,busy}){
  const [footage,setFootage]=useState([]);
  const [footageError,setFootageError]=useState("");
  useEffect(()=>{api("/api/footage").then(result=>setFootage(result.assets||[])).catch(error=>setFootageError(error.message));},[]);
  const usable=footage.filter(asset=>["owned","permission","licensed"].includes(asset.rights_status));
  return <Panel title="Scene planner" subtitle="Edit the visual direction and assign rights-cleared gameplay footage to individual scenes."><ProjectPicker projects={projects} selectedId={selectedId} setSelectedId={setSelectedId}/>{!script?<Empty title="No scene plan available" desc="Choose a project and generate its story in Story Studio first."/>:<><div className="scene-grid">{script.scenes?.map((scene,i)=><div className="scene-card" key={i}><div className="scene-card-top"><span>SCENE {String(i+1).padStart(2,"0")}</span><b>{scene.beat}</b><span>{scene.duration||5}s</span></div><label className="field-label">NARRATION<textarea rows="3" value={scene.narration||""} onChange={e=>updateScene(i,"narration",e.target.value)}/></label><label className="field-label">VISUAL DIRECTION<textarea rows="3" value={scene.visual||""} onChange={e=>updateScene(i,"visual",e.target.value)}/></label><label className="field-label">GAMEPLAY CLIP<select value={scene.footage_asset_id||""} onChange={e=>updateScene(i,"footage_asset_id",e.target.value?Number(e.target.value):null)}><option value="">Use procedural scene artwork</option>{usable.map(asset=><option key={asset.id} value={asset.id}>{asset.file_name} · {asset.rights_status}</option>)}</select></label></div>)}</div>{footageError&&<p className="muted small">Footage library unavailable: {footageError}</p>}<p className="muted small">Assigned clips are cropped to vertical 9:16 and looped or trimmed to the scene's narration duration. Clips marked Needs review cannot be assigned.</p><button className="primary-button" onClick={onSave} disabled={!!busy}><Save size={15}/> Save scene plan</button></>}</Panel>;
}
function FootageLibrary({onNotice}){
  const [assets,setAssets]=useState([]);
  const [file,setFile]=useState(null);
  const [sourceUrl,setSourceUrl]=useState("");
  const [creator,setCreator]=useState("");
  const [rightsStatus,setRightsStatus]=useState("owned");
  const [licenseName,setLicenseName]=useState("");
  const [licenseUrl,setLicenseUrl]=useState("");
  const [attribution,setAttribution]=useState("");
  const [busy,setBusy]=useState(false);
  const [error,setError]=useState("");
  const [loading,setLoading]=useState(true);
  const load=useCallback(async()=>{try{const result=await api("/api/footage");setAssets(result.assets||[]);setError("");}catch(e){setError(e.message);}finally{setLoading(false);}},[]);
  useEffect(()=>{load();},[load]);
  async function upload(event){
    event.preventDefault();
    if(!file)return setError("Choose a video file first.");
    if(rightsStatus==="licensed"&&(!licenseName.trim()||!licenseUrl.trim()))return setError("Enter the license name and license URL.");
    if(rightsStatus==="permission"&&(!creator.trim()&&!sourceUrl.trim()))return setError("Enter the creator name or source URL.");
    const form=new FormData();
    form.append("file",file);form.append("source_url",sourceUrl);form.append("creator",creator);
    form.append("rights_status",rightsStatus);form.append("license_name",licenseName);
    form.append("license_url",licenseUrl);form.append("attribution",attribution);
    setBusy(true);setError("");
    try{
      const response=await fetch(API+"/api/footage",{method:"POST",body:form});
      const result=await response.json().catch(()=>({}));
      if(!response.ok)throw new Error(result.detail||"Footage upload failed.");
      setFile(null);event.target.reset();setSourceUrl("");setCreator("");setLicenseName("");setLicenseUrl("");setAttribution("");
      await load();onNotice("Footage imported. Assign it to scenes in Scene Studio.");
    }catch(e){setError(e.message);}finally{setBusy(false);}
  }
  async function remove(id){
    if(!window.confirm("Delete this footage file from the local library?"))return;
    try{await api("/api/footage/"+id,{method:"DELETE"});await load();onNotice("Footage asset deleted.");}
    catch(e){setError(e.message);}
  }
  return <div className="content-grid">
    <Panel title="Import gameplay footage" subtitle="Upload original Roblox captures or footage with documented permission or a suitable license. MP4, MOV, WebM and MKV are supported; maximum 250 MB per file.">
      <form onSubmit={upload}>
        <label className="field-label">VIDEO FILE<input type="file" accept="video/mp4,video/quicktime,video/webm,video/x-matroska,.mp4,.mov,.webm,.mkv" onChange={e=>setFile(e.target.files?.[0]||null)} required/></label>
        <label className="field-label">RIGHTS STATUS<select value={rightsStatus} onChange={e=>setRightsStatus(e.target.value)}><option value="owned">I recorded / own this footage</option><option value="permission">I have creator permission</option><option value="licensed">Licensed for my intended use</option><option value="review">Needs review — do not use in renders</option></select></label>
        <label className="field-label">CREATOR / PROVIDER<input value={creator} onChange={e=>setCreator(e.target.value)} placeholder="Your name or the footage creator"/></label>
        <label className="field-label">SOURCE URL<input type="url" value={sourceUrl} onChange={e=>setSourceUrl(e.target.value)} placeholder="Where this footage came from (optional for owned footage)"/></label>
        {rightsStatus==="licensed"&&<><label className="field-label">LICENSE NAME<input value={licenseName} onChange={e=>setLicenseName(e.target.value)} placeholder="License or provider plan"/></label><label className="field-label">LICENSE URL<input type="url" value={licenseUrl} onChange={e=>setLicenseUrl(e.target.value)} placeholder="Link to the applicable license"/></label></>}
        <label className="field-label">REQUIRED ATTRIBUTION<input value={attribution} onChange={e=>setAttribution(e.target.value)} placeholder="Exact credit text, if required"/></label>
        <button className="primary-button" type="submit" disabled={busy||!file}><Upload size={15}/>{busy?"Importing footage…":"Import to footage library"}</button>
      </form>
      {error&&<p className="muted small">{error}</p>}
      <p className="muted small">Reference YouTube links are for analysis only. Do not download or reuse other creators' videos without permission.</p>
    </Panel>
    <Panel title="Local footage library" subtitle={loading?"Loading assets…":assets.length+" stored clip(s)"}>
      {assets.length?<div className="export-list">{assets.map(asset=><div className="export-row" key={asset.id}><div className="project-icon"><Film size={17}/></div><div className="project-info"><strong>{asset.file_name}</strong><span>{asset.rights_status} · {(asset.size_bytes/1024/1024).toFixed(1)} MB · {asset.creator||"Creator not specified"}</span>{asset.license_name&&<small>{asset.license_name} · {asset.license_url}</small>}{asset.attribution&&<small>Credit: {asset.attribution}</small>}<video controls preload="metadata" style={{display:"block",width:"min(100%,220px)",marginTop:10,borderRadius:8}} src={API+asset.download_url}/></div><button className="secondary-button" type="button" onClick={()=>remove(asset.id)}>Delete</button></div>)}</div>:<Empty title="No footage imported" desc="Record Roblox gameplay or add clips you have permission to use."/>}
    </Panel>
  </div>;
}
function VoiceStudio({projects,selectedId,setSelectedId,script,setScript,onVoice,busy}){
  const [audioFile,setAudioFile]=useState("");
  const [voiceOptions,setVoiceOptions]=useState({voices:[],default_voice_id:""});
  const [voiceId,setVoiceId]=useState("");
  const [rate,setRate]=useState(172);
  const [volume,setVolume]=useState(0.95);
  const [loadingVoices,setLoadingVoices]=useState(true);
  const [voiceError,setVoiceError]=useState("");
  useEffect(()=>{
    let active=true;
    api("/api/voice/voices").then(result=>{
      if(!active)return;
      setVoiceOptions(result);
      setVoiceId(current=>current||result.default_voice_id||"");
    }).catch(error=>{if(active)setVoiceError(error.message);}).finally(()=>{if(active)setLoadingVoices(false);});
    return()=>{active=false;};
  },[]);
  useEffect(()=>{
    setAudioFile("");
    setVoiceId(script?.voice_id||voiceOptions.default_voice_id||"");
    setRate(script?.voice_rate??172);
    setVolume(script?.voice_volume??0.95);
  },[selectedId,script?.voice_id,script?.voice_rate,script?.voice_volume,voiceOptions.default_voice_id]);
  async function generate(){
    const result=await onVoice({voice_id:voiceId,rate:Number(rate),volume:Number(volume)});
    if(result?.file_name){
      setAudioFile(result.file_name);
      setScript(current=>current?({...current,voice_id:voiceId,voice_rate:Number(rate),voice_volume:Number(volume)}):current);
    }
  }
  const selectedVoice=voiceOptions.voices.find(voice=>voice.id===voiceId);
  return <div className="content-grid">
    <Panel title="Narration studio" subtitle="Choose a Windows speech voice and tune its delivery. Settings are saved with this project and used for final video renders.">
      <ProjectPicker projects={projects} selectedId={selectedId} setSelectedId={setSelectedId}/>
      <div className="voice-card"><div className="voice-icon"><Mic2 size={23}/></div><div><strong>{selectedVoice?.name||"Windows SAPI · System default"}</strong><span>{selectedVoice?(`${selectedVoice.gender} voice · Windows installed voice`):"The default Windows voice will be used if no specific voice is selected."}</span></div></div>
      <label className="field-label">NARRATOR VOICE<select value={voiceId} onChange={e=>setVoiceId(e.target.value)} disabled={!selectedId||loadingVoices}><option value="">Windows default voice</option>{voiceOptions.voices.map(voice=><option key={voice.id} value={voice.id}>{voice.name}{voice.gender&&voice.gender!=="unknown"?` · ${voice.gender}`:""}</option>)}</select></label>
      <div className="voice-tuning">
        <label className="field-label">SPEAKING RATE <strong>{rate} words/minute (approx.)</strong><input type="range" min="120" max="220" step="2" value={rate} onChange={e=>setRate(Number(e.target.value))} disabled={!selectedId}/></label>
        <label className="field-label">VOICE VOLUME <strong>{Math.round(volume*100)}%</strong><input type="range" min="0" max="1" step="0.05" value={volume} onChange={e=>setVolume(Number(e.target.value))} disabled={!selectedId}/></label>
      </div>
      <div className="voice-preview">{script?.narration||"Generate a story draft to preview its narration text here."}</div>
      <button className="primary-button" onClick={generate} disabled={!script?.narration||!!busy||loadingVoices}><Mic2 size={15}/>{busy==="voice"?"Generating voice…":"Generate narration WAV"}</button>
      <p className="muted small">Generating this preview saves the selected narrator, rate and volume to the project. Final MP4 renders reuse those settings.</p>
      {audioFile&&<div className="audio-ready"><Check size={15}/><span>{audioFile}</span><a href={API+`/api/audio/${audioFile}`} download>Download WAV <Download size={13}/></a></div>}
      {audioFile&&<audio className="voice-audio-player" controls preload="metadata" src={API+`/api/audio/${audioFile}`}/>}
      {voiceError&&<p className="muted small">Voice detection failed: {voiceError}</p>}
      {!loadingVoices&&!voiceOptions.voices.length&&!voiceError&&<p className="muted small">No Windows SAPI voices were returned. Check Windows Settings → Time & language → Speech.</p>}
    </Panel>
    <Panel title="Before recording" subtitle="Quick narration checklist."><div className="pipeline">{["Proofread names and pronunciation","Keep sentences short and conversational","Listen to the generated WAV before rendering","For real events, verify facts before recording"].map((x,i)=><div className="pipeline-step" key={x}><div className="step-number">{i+1}</div><div><strong>{x}</strong></div></div>)}</div></Panel>
  </div>;
}
function VideoStudio({projects,selectedId,setSelectedId,exportsList,onRender,busy,capabilities}){
  const [previewId,setPreviewId]=useState("");
  const [thumbnail,setThumbnail]=useState(null);
  const [thumbnailBusy,setThumbnailBusy]=useState(false);
  const [thumbnailError,setThumbnailError]=useState("");
  async function makeThumbnail(){
    if(!selectedId)return;
    setThumbnailBusy(true);setThumbnailError("");
    try{const result=await api(`/api/projects/${selectedId}/thumbnail`,{method:"POST"});setThumbnail(result);}
    catch(error){setThumbnailError(error.message);}
    finally{setThumbnailBusy(false);}
  }
  useEffect(()=>{
    if(!previewId&&exportsList[0])setPreviewId(String(exportsList[0].id));
    else if(previewId&&!exportsList.some(item=>String(item.id)===previewId))setPreviewId(exportsList[0]?String(exportsList[0].id):"");
  },[exportsList,previewId]);
  const preview=exportsList.find(item=>String(item.id)===previewId);
  return <>
    <Panel title="Video production" subtitle="Render a vertical MP4 from the selected project's saved script and scene plan.">
      <ProjectPicker projects={projects} selectedId={selectedId} setSelectedId={setSelectedId}/>
      <div className="render-specs"><div><span>FRAME</span><b>720 × 1280</b></div><div><span>FRAME RATE</span><b>30 FPS</b></div><div><span>VIDEO</span><b>H.264</b></div><div><span>AUDIO</span><b>AAC</b></div></div>
      <div className="render-warning"><AlertTriangle size={16}/><span>Current output uses procedural block-world scenes, camera movement and optional uploaded ROOK pose overlays. It is not a fully rigged 3D character animation or captured Roblox gameplay.</span></div>
      <button className="primary-button" onClick={onRender} disabled={!selectedId||!!busy||!capabilities?.ffmpeg}><Clapperboard size={15}/>{busy==="render"?"Rendering…":"Render selected project"}</button>
      <div className="thumbnail-tools"><button className="secondary-button" onClick={makeThumbnail} disabled={!selectedId||thumbnailBusy}><WandSparkles size={14}/>{thumbnailBusy?"Creating thumbnail…":"Create YouTube thumbnail"}</button>{thumbnailError&&<p className="muted small">{thumbnailError}</p>}{thumbnail&&<div className="thumbnail-preview"><img src={API+thumbnail.download_url} alt="Generated BlockTales YouTube thumbnail"/><a className="download-link" href={API+thumbnail.download_url} download={thumbnail.file_name}><Download size={14}/> Download 1280 × 720 thumbnail</a></div>}</div>
      {!capabilities?.ffmpeg&&<p className="muted small">FFmpeg is not currently detected. Install it and add ffmpeg.exe to PATH.</p>}
    </Panel>
    <Panel title="Export review" subtitle="Preview your finished Short in the studio before downloading or publishing.">
      {preview?<div className="export-review">
        <div className="export-player-wrap"><video className="export-player" key={preview.id} src={API+preview.download_url} controls preload="metadata"/></div>
        <div className="export-review-info"><div><strong>{preview.project_title}</strong><span>{preview.file_name}</span><small>{preview.width} × {preview.height} · {preview.fps} FPS · {Math.max(1,(preview.size_bytes/1024/1024).toFixed(2))} MB</small></div><a className="primary-button" href={API+preview.download_url} download><Download size={15}/> Download MP4</a></div>
      </div>:<Empty title="No exports yet" desc="Your completed renders will appear here for review."/>}
    </Panel>
    <Panel title="Export library" subtitle="Select a previous render to review it again.">
      {exportsList.length?<div className="export-list">{exportsList.map(item=><button type="button" className={`export-row export-select ${String(item.id)===previewId?"active":""}`} key={item.id} onClick={()=>setPreviewId(String(item.id))}><div className="project-icon"><FileVideo size={18}/></div><div className="project-info"><strong>{item.project_title} · {item.file_name}</strong><span>{item.width}×{item.height} · {item.fps} FPS · {Math.max(1,(item.size_bytes/1024/1024).toFixed(2))} MB</span></div><span className="download-link"><Play size={14}/> Preview</span></button>)}</div>:<Empty title="No exports yet" desc="Rendered videos will appear here."/>}
    </Panel>
  </>;
}
function BatchManager({batches,projects,queue,onCreate,onAssign,onRun,onPause,onResume,onRetry,busy}){
  const [chosen,setChosen]=useState({});
  const counts=queue?.counts||{};
  const jobs=queue?.jobs||[];
  return <div className="batch-workspace">
    <Panel title="Production batches" subtitle="Build a persistent queue of approved stories. The worker renders one video at a time." action={<button className="primary-button" onClick={onCreate}><Plus size={15}/> New batch</button>}>
      {batches.length?<div className="batch-list">{batches.map(b=><div className="batch-manage-row" key={b.id}>
        <div className="batch-row"><div className="batch-symbol"><Layers3 size={18}/></div><div className="batch-copy"><strong>{b.name}</strong><span>{b.item_count} assigned · target {b.target_count}</span></div><span className="status-pill">{b.status}</span></div>
        <div className="batch-controls"><select value={chosen[b.id]||""} onChange={e=>setChosen({...chosen,[b.id]:e.target.value})}><option value="">Choose a project to add</option>{projects.map(p=><option key={p.id} value={p.id}>{p.title} · {p.status}</option>)}</select><button className="secondary-button" disabled={!chosen[b.id]||!!busy} onClick={()=>onAssign(b.id,chosen[b.id])}>Add project</button><button className="primary-button" disabled={!!busy||!b.item_count||["running","queued","paused"].includes(b.status)} onClick={()=>onRun(b.id)}><Play size={14}/>{busy==="batch-run"?"Queueing…":"Queue approved videos"}</button>{b.status==="paused"?<button className="secondary-button" onClick={()=>onResume(b.id)}>Resume</button>:<button className="secondary-button" disabled={b.status!=="running"&&b.status!=="queued"} onClick={()=>onPause(b.id)}>Pause</button>}</div>
        <p className="muted small">Only approved projects with valid saved scripts are queued. Publishing remains a separate, manually approved step.</p>
      </div>)}</div>:<Empty title="No batches created" desc="Create your first production batch."/>}
      <div className="small-note"><FolderKanban size={15}/>{projects.length} projects available · Worker: {queue?.worker||"checking"} · {counts.queued||0} waiting · {counts.running||0} rendering</div>
    </Panel>
    <Panel title="Render queue" subtitle="Persistent jobs survive a normal studio restart. Failed jobs can be retried.">
      {jobs.length?<div className="queue-list">{jobs.map(job=><div className="queue-row" key={job.id}>
        <div className={`queue-state ${job.status}`}>{job.status==="running"?<Activity size={15}/>:job.status==="completed"?<Check size={15}/>:job.status==="failed"?<AlertTriangle size={15}/>:<Clock3 size={15}/>}</div>
        <div className="queue-copy"><strong>{job.project_title}</strong><span>{job.batch_name} · Job #{job.id} · attempt {job.attempts}</span>{(job.status==="running"||job.status==="queued")&&<div className="queue-progress"><i style={{width:`${job.progress||0}%`}}/></div>}{job.status==="running"&&<small>{job.progress||0}% complete</small>}{job.error&&<small>{job.error}</small>}</div>
        <span className={`queue-status ${job.status}`}>{job.status}</span>
        {job.status==="failed"&&<button className="secondary-button" onClick={()=>onRetry(job.id)}>Retry</button>}
      </div>)}</div>:<Empty title="The queue is clear" desc="Queue an approved batch to start background rendering."/>}
    </Panel>
  </div>;
}
function Publishing({exportsList}){
  const [status,setStatus]=useState({client_configured:false,connected:false});
  const [published,setPublished]=useState([]);
  const [file,setFile]=useState(null);
  const [exportId,setExportId]=useState("");
  const [title,setTitle]=useState("");
  const [description,setDescription]=useState("");
  const [tags,setTags]=useState("Roblox, Roblox stories, BlockTales, Shorts");
  const [privacy,setPrivacy]=useState("private");
  const [madeForKids,setMadeForKids]=useState("");
  const [publishAt,setPublishAt]=useState("");
  const [approved,setApproved]=useState(false);
  const [confirmation,setConfirmation]=useState("");
  const [busy,setBusy]=useState("");
  const [message,setMessage]=useState("");
  const selectedExport=exportsList.find(x=>String(x.id)===String(exportId));
  useEffect(()=>{
    Promise.all([api("/api/youtube/status"),api("/api/youtube/published")])
      .then(([s,p])=>{setStatus(s);setPublished(p);})
      .catch(e=>setMessage(e.message));
  },[]);
  useEffect(()=>{
    if(!exportId&&exportsList[0]){setExportId(String(exportsList[0].id));setTitle(exportsList[0].project_title);}
  },[exportsList,exportId]);
  async function generateMetadata(){
    if(!selectedExport)return setMessage("Choose a rendered video first.");
    setBusy("metadata");setMessage("");
    try{const draft=await api("/api/metadata/exports/"+exportId);setTitle(draft.title);setDescription(draft.description);setTags(draft.tags.join(", "));setMessage("Metadata draft created. Review every field before publishing.");}
    catch(e){setMessage(e.message);}finally{setBusy("");}
  }
  async function uploadCredentials(event){
    event.preventDefault();if(!file)return setMessage("Choose the Google Desktop OAuth client JSON file.");
    const form=new FormData();form.append("file",file);setBusy("credentials");
    try{const response=await fetch(API+"/api/youtube/credentials",{method:"POST",body:form});const data=await response.json();if(!response.ok)throw new Error(data.detail||"Credential upload failed.");setStatus(data);setMessage("Google OAuth client saved locally.");}
    catch(e){setMessage(e.message);}finally{setBusy("");}
  }
  async function connect(){
    setBusy("connect");setMessage("Waiting for Google authorization. Complete the sign-in window that opens.");
    try{const result=await api("/api/youtube/connect",{method:"POST"});setStatus(s=>({...s,...result}));setMessage("YouTube channel connected.");}
    catch(e){setMessage(e.message);}finally{setBusy("");}
  }
  async function publish(event){
    event.preventDefault();
    if(!selectedExport)return setMessage("Choose a rendered video first.");
    if(madeForKids==="")return setMessage("Choose whether this video is made for kids before uploading.");
    if(!approved||confirmation.trim()!=="PUBLISH")return setMessage("Tick approval and type PUBLISH to confirm.");
    setBusy("upload");
    try{
      const payload={export_id:Number(exportId),title,description,tags:tags.split(",").map(x=>x.trim()).filter(Boolean),
        privacy_status:privacy,made_for_kids:madeForKids==="yes",publish_at:publishAt?new Date(publishAt).toISOString():null,approved,confirmation};
      const result=await api("/api/youtube/upload",{method:"POST",body:JSON.stringify(payload)});
      setMessage("Uploaded successfully: "+result.url);
      setApproved(false);setConfirmation("");setMadeForKids("");
      setPublished(await api("/api/youtube/published"));
    }catch(e){setMessage(e.message);}finally{setBusy("");}
  }
  return <div className="publish-layout">
    <Panel title="Connect your YouTube channel" subtitle="One-time Google OAuth setup. Credentials and tokens stay on this computer.">
      <div className="oauth-steps"><div className="oauth-step"><b>01</b><div><strong>Create a Desktop OAuth client</strong><span>Enable YouTube Data API v3, then create OAuth credentials of type Desktop app.</span><a href="https://console.cloud.google.com/apis/credentials" target="_blank" rel="noreferrer">Open Google Cloud Credentials <ArrowUpRight size={13}/></a></div></div>
      <div className="oauth-step"><b>02</b><div><strong>Upload the client JSON</strong><span>Choose the downloaded client_secret JSON. It is saved locally and ignored by Git.</span><form className="credential-form" onSubmit={uploadCredentials}><input type="file" accept="application/json,.json" onChange={e=>setFile(e.target.files?.[0]||null)}/><button className="secondary-button" disabled={!file||!!busy}> {busy==="credentials"?"Saving…":"Save OAuth file"}</button></form></div></div>
      <div className="oauth-step"><b>03</b><div><strong>Authorize your channel</strong><span>Google sign-in opens in your browser. Review the requested upload permission.</span><button className="primary-button" onClick={connect} disabled={!status.client_configured||!!busy}>{busy==="connect"?"Waiting for Google…":"Connect YouTube"}</button></div></div></div>
      <div className="connection-summary"><span className={status.client_configured?"ready-dot":"pending-dot"}/>{status.client_configured?"OAuth client configured":"OAuth client missing"}<span className={status.connected?"ready-dot":"pending-dot"}/>{status.connected?"YouTube connected":"Not connected"}</div>
      {status.connection_error&&<div className="notice publish-notice">YouTube token needs attention: {status.connection_error}</div>}
      {message&&<div className="notice publish-notice">{message}</div>}
    </Panel>
    <Panel title="Upload an approved Short" subtitle="This action uploads the selected MP4 to your connected channel.">
      {!status.connected?<div className="muted">Connect YouTube above before uploading. No video is uploaded automatically.</div>:!exportsList.length?<div className="muted">Render a video in Video Studio first.</div>:<form className="publish-form" onSubmit={publish}>
        <label>VIDEO EXPORT<select value={exportId} onChange={e=>{setExportId(e.target.value);const item=exportsList.find(x=>String(x.id)===e.target.value);if(item)setTitle(item.project_title);}}>{exportsList.map(x=><option key={x.id} value={x.id}>{x.project_title} · {x.file_name}</option>)}</select></label>
        <button type="button" className="secondary-button metadata-button" onClick={generateMetadata} disabled={!selectedExport||!!busy}><WandSparkles size={14}/>{busy==="metadata"?"Preparing metadata…":"Generate metadata from story"}</button>
        <label>YOUTUBE TITLE<input required maxLength="100" value={title} onChange={e=>setTitle(e.target.value)}/></label>
        <label>DESCRIPTION<textarea rows="4" maxLength="5000" value={description} onChange={e=>setDescription(e.target.value)} placeholder="Write the video description…"/></label>
        <label>TAGS <span className="muted small">(comma-separated)</span><input value={tags} onChange={e=>setTags(e.target.value)}/></label>
        <label>YOUTUBE AUDIENCE<select required value={madeForKids} onChange={e=>setMadeForKids(e.target.value)}><option value="">Choose audience setting</option><option value="no">No, this video is not made for kids</option><option value="yes">Yes, this video is made for kids</option></select></label>
        <div className="publish-fields"><label>VISIBILITY<select value={privacy} onChange={e=>setPrivacy(e.target.value)}><option value="private">Private</option><option value="unlisted">Unlisted</option><option value="public">Public</option></select></label><label>SCHEDULE (OPTIONAL)<input type="datetime-local" value={publishAt} onChange={e=>setPublishAt(e.target.value)} disabled={privacy!=="private"}/></label></div>
        <div className="approval-box"><label className="approval-check"><input type="checkbox" checked={approved} onChange={e=>setApproved(e.target.checked)}/> I have reviewed this exact video and approve uploading it to my channel.</label><label>TYPE PUBLISH TO CONFIRM<input value={confirmation} onChange={e=>setConfirmation(e.target.value)} placeholder="PUBLISH"/></label><button className="primary-button" type="submit" disabled={!!busy||!approved||confirmation.trim()!=="PUBLISH"||madeForKids===""}><Upload size={15}/>{busy==="upload"?"Uploading to YouTube…":"Upload approved video"}</button></div>
      </form>}
    </Panel>
    <Panel title="Upload history" subtitle="Videos uploaded by BlockTales Studio.">{published.length?<div className="export-list">{published.map(item=><div className="export-row" key={item.id}><div className="project-icon"><Upload size={17}/></div><div className="project-info"><strong>{item.file_name}</strong><span>{item.privacy_status} · {item.created_at}</span></div><a className="download-link" href={item.video_url} target="_blank" rel="noreferrer">Open video <ArrowUpRight size={14}/></a></div>)}</div>:<p className="muted">No uploads recorded yet.</p>}</Panel>
  </div>;
}
function Settings({capabilities}){const rows=[["Channel","BlockTales"],["Tagline","Every Block Has a Story."],["Visual style","Procedural 2.5D scenes + imported gameplay clips"],["Story engine",capabilities?.openrouter_configured?"OpenRouter online + local fallback":"Local templates (add an OpenRouter key for online AI)"],["Voice engine","Selectable Windows SAPI voice · rate and volume controls"],["Publishing","Manual approval required"],["Export","720 × 1280 · 30 FPS · H.264"],["Mascot","ROOK · BT-001 — procedural scene + uploaded pose overlays"],["Render queue","Persistent SQLite queue · sequential · pause / resume / retry"]];return <div className="settings-workspace"><div className="content-grid"><Panel title="Studio defaults" subtitle="Current project configuration.">{rows.map(([k,v])=><div className="setting-row" key={k}><span>{k}</span><strong>{v}</strong></div>)}</Panel><Panel title="Engine diagnostics" subtitle="Detected local capabilities.">{Object.entries(capabilities||{}).map(([k,v])=><div className="setting-row" key={k}><span>{k.replaceAll("_"," ")}</span><strong>{String(v)}</strong></div>)}</Panel></div><Panel title="Project backup" subtitle="Download your project library, exports and character assets in one portable archive."><div className="backup-row"><div><strong>Local backup archive</strong><p className="muted small">Includes the SQLite database, exported videos, narration audio and ROOK assets. OAuth tokens, client secrets and API keys are deliberately excluded.</p></div><a className="primary-button backup-button" href={API+"/api/backup"} download><Download size={15}/> Download full backup</a></div></Panel></div>}

