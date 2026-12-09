from __future__ import annotations

import json
import io
import os
import re
import sqlite3
import shutil
import tempfile
import zipfile
from datetime import datetime
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from backend.database import ROOT_DIR, DB_PATH, get_connection, init_db, row_to_dict
from backend.ai_provider import generate_with_openrouter, is_configured as openrouter_configured
from backend.media_engine import EXPORT_DIR, find_ffmpeg, render_short, synthesize_voice, list_voice_options, create_thumbnail
from backend.story_engine import build_story, validate_story
from backend.youtube_service import credentials_status, connect_youtube, save_client_secret, upload_video as youtube_upload
from backend.roblox_media import finalize_roblox_capture
from backend.scene_director import compile_scene_director
from backend.queue_worker import (
    enqueue_batch_jobs, pause_batch_jobs, resume_batch_jobs, retry_render_job,
    queue_snapshot, start_worker, stop_worker,
)

load_dotenv(ROOT_DIR / ".env")


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    start_worker()
    try:
        yield
    finally:
        stop_worker()


app = FastAPI(title="BlockTales Auto Studio API", version="0.7.0",
              description="Local-first Roblox Shorts production workspace.", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    concept: str = Field(default="", max_length=2000)
    story_type: Literal["fiction", "real_life"] = "fiction"


class BatchCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    target_count: int = Field(default=10, ge=1, le=50)


class ScriptUpdate(BaseModel):
    logline: str = Field(default="", max_length=2000)
    hook: str = Field(default="", max_length=2000)
    narration: str = Field(default="", max_length=12000)
    disclaimer: str = Field(default="", max_length=2000)
    scenes: list[dict] = Field(default_factory=list, max_length=20)


class VoiceRequest(BaseModel):
    voice_id: str = Field(default="", max_length=500)
    rate: int = Field(default=172, ge=120, le=220)
    volume: float = Field(default=0.95, ge=0.0, le=1.0)


class YouTubeUploadRequest(BaseModel):
    export_id: int = Field(gt=0)
    title: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=5000)
    tags: list[str] = Field(default_factory=list, max_length=30)
    privacy_status: Literal["private", "unlisted", "public"] = "private"
    made_for_kids: bool
    publish_at: datetime | None = None
    approved: bool = False
    confirmation: str = ""


def _project_or_404(db, project_id: int):
    row = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Project not found.")
    return dict(row)


def _get_script(db, project_id: int):
    row = db.execute("SELECT * FROM project_scripts WHERE project_id = ?", (project_id,)).fetchone()
    if row is None:
        return None
    item = dict(row)
    item["scenes"] = json.loads(item.pop("scenes_json"))
    return item


@app.get("/")
def root():
    return {"name": "BlockTales Auto Studio API", "version": "0.7.0", "status": "online"}


@app.get("/api/health")
def health():
    with get_connection() as db:
        db.execute("SELECT 1")
    return {"status": "ok", "database": "connected", "mode": "local",
            "ffmpeg": bool(find_ffmpeg()), "exports_directory": str(EXPORT_DIR)}


@app.get("/api/overview")
def overview():
    with get_connection() as db:
        projects = db.execute("SELECT COUNT(*) n FROM projects").fetchone()["n"]
        batches = db.execute("SELECT COUNT(*) n FROM batches").fetchone()["n"]
        exports = db.execute("SELECT COUNT(*) n FROM exports").fetchone()["n"]
        active = db.execute("SELECT COUNT(*) n FROM batches WHERE status='running'").fetchone()["n"]
        recent = db.execute("SELECT id,title,story_type,status,updated_at FROM projects ORDER BY updated_at DESC LIMIT 5").fetchall()
    return {"project_count": projects, "batch_count": batches, "active_batches": active,
            "export_count": exports, "recent_projects": [dict(row) for row in recent]}


@app.get("/api/projects")
def list_projects():
    with get_connection() as db:
        rows = db.execute(
            "SELECT p.*, (SELECT COUNT(*) FROM exports e WHERE e.project_id=p.id) export_count "
            "FROM projects p ORDER BY updated_at DESC, id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/projects", status_code=201)
def create_project(payload: ProjectCreate):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Project title cannot be blank.")
    with get_connection() as db:
        cursor = db.execute("INSERT INTO projects(title,concept,story_type) VALUES(?,?,?)",
                            (title, payload.concept.strip(), payload.story_type))
        row = db.execute("SELECT * FROM projects WHERE id=?", (cursor.lastrowid,)).fetchone()
    return row_to_dict(row)


@app.patch("/api/projects/{project_id}")
def update_project(project_id: int, status: Literal["idea", "script", "approved", "archived"]):
    with get_connection() as db:
        _project_or_404(db, project_id)
        if status == "approved":
            script = _get_script(db, project_id)
            if script is None:
                raise HTTPException(status_code=409, detail="Generate and save a script before approving this project.")
            issues = validate_story(script)
            if issues:
                raise HTTPException(status_code=409, detail={"message": "The script is not ready for approval.", "issues": issues})
        db.execute("UPDATE projects SET status=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
                   (status, project_id))
        return _project_or_404(db, project_id)


@app.delete("/api/projects/{project_id}", status_code=204)
def delete_project(project_id: int):
    with get_connection() as db:
        db.execute("BEGIN IMMEDIATE")
        project = db.execute("SELECT id FROM projects WHERE id=?", (project_id,)).fetchone()
        if project is None:
            raise HTTPException(status_code=404, detail="Project not found.")
        active = db.execute(
            "SELECT COUNT(*) n FROM render_jobs WHERE project_id=? AND status IN ('queued','running')",
            (project_id,),
        ).fetchone()["n"]
        if active:
            raise HTTPException(status_code=409, detail="This project has queued or running render jobs. Pause or finish them before deleting it.")
        export_paths = [row["file_path"] for row in db.execute(
            "SELECT file_path FROM exports WHERE project_id=?", (project_id,)
        ).fetchall()]
        db.execute("DELETE FROM batch_items WHERE project_id=?", (project_id,))
        db.execute("DELETE FROM projects WHERE id=?", (project_id,))
    for raw_path in export_paths:
        try:
            path = Path(raw_path).resolve()
            if path.is_relative_to(EXPORT_DIR.resolve()) and path.is_file():
                path.unlink()
        except OSError:
            pass
    audio_dir = ROOT_DIR / "exports" / "audio"
    for audio_path in audio_dir.glob(f"blocktales_{project_id}*.wav"):
        audio_path.unlink(missing_ok=True)
    shutil.rmtree(ROOT_DIR / "data" / "render_work" / f"project_{project_id}", ignore_errors=True)


@app.post("/api/projects/{project_id}/generate")
def generate_script(project_id: int):
    with get_connection() as db:
        project = _project_or_404(db, project_id)
        online_script = generate_with_openrouter(project["title"], project["concept"], project["story_type"])
        script = online_script or build_story(project["title"], project["concept"], project["story_type"])
        script["generation_mode"] = "openrouter" if online_script else "local_template"
        db.execute(
            """INSERT INTO project_scripts(project_id,logline,hook,narration,disclaimer,scenes_json)
               VALUES(?,?,?,?,?,?) ON CONFLICT(project_id) DO UPDATE SET
               logline=excluded.logline,hook=excluded.hook,narration=excluded.narration,
               disclaimer=excluded.disclaimer,scenes_json=excluded.scenes_json,
               updated_at=CURRENT_TIMESTAMP""",
            (project_id, script["logline"], script["hook"], script["narration"],
             script["disclaimer"], json.dumps(script["scenes"], ensure_ascii=False)),
        )
        db.execute("UPDATE projects SET status='script',updated_at=CURRENT_TIMESTAMP WHERE id=?", (project_id,))
    return {**script, "project_id": project_id, "validation": validate_story(script)}


@app.get("/api/projects/{project_id}/script")
def get_script(project_id: int):
    with get_connection() as db:
        _project_or_404(db, project_id)
        script = _get_script(db, project_id)
    if script is None:
        raise HTTPException(status_code=404, detail="No script yet. Generate one first.")
    return script


@app.put("/api/projects/{project_id}/script")
def save_script(project_id: int, payload: ScriptUpdate):
    with get_connection() as db:
        _project_or_404(db, project_id)
        db.execute(
            """INSERT INTO project_scripts(project_id,logline,hook,narration,disclaimer,scenes_json)
               VALUES(?,?,?,?,?,?) ON CONFLICT(project_id) DO UPDATE SET
               logline=excluded.logline,hook=excluded.hook,narration=excluded.narration,
               disclaimer=excluded.disclaimer,scenes_json=excluded.scenes_json,
               updated_at=CURRENT_TIMESTAMP""",
            (project_id, payload.logline, payload.hook, payload.narration,
             payload.disclaimer, json.dumps(payload.scenes, ensure_ascii=False)),
        )
        db.execute("UPDATE projects SET status='script',updated_at=CURRENT_TIMESTAMP WHERE id=?", (project_id,))
        return _get_script(db, project_id)


@app.get("/api/voice/voices")
def get_voice_options():
    try:
        return list_voice_options()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.post("/api/projects/{project_id}/voice")
def generate_voice(project_id: int, payload: VoiceRequest = VoiceRequest()):
    with get_connection() as db:
        _project_or_404(db, project_id)
        script = _get_script(db, project_id)
        if not script or not script["narration"].strip():
            raise HTTPException(status_code=400, detail="Create a script with narration first.")
        db.execute(
            "UPDATE project_scripts SET voice_id=?,voice_rate=?,voice_volume=?,updated_at=CURRENT_TIMESTAMP WHERE project_id=?",
            (payload.voice_id, payload.rate, payload.volume, project_id),
        )
    audio_dir = ROOT_DIR / "exports" / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    audio_path = audio_dir / f"blocktales_{project_id}_{stamp}.wav"
    try:
        result = synthesize_voice(script["narration"], audio_path, payload.voice_id, payload.rate, payload.volume)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return {"status": "ready", "file_name": audio_path.name, "voice": result["voice"],
            "rate": payload.rate, "volume": payload.volume}



@app.get("/api/audio/{file_name}")
def download_audio(file_name: str):
    if Path(file_name).name != file_name or not file_name.lower().endswith(".wav"):
        raise HTTPException(status_code=400, detail="Invalid audio filename.")
    path = ROOT_DIR / "exports" / "audio" / file_name
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Audio file not found.")
    return FileResponse(path, media_type="audio/wav", filename=file_name)


@app.post("/api/projects/{project_id}/render")
def render_project(project_id: int):
    with get_connection() as db:
        project = _project_or_404(db, project_id)
        script = _get_script(db, project_id)
    if not script:
        raise HTTPException(status_code=400, detail="Generate and save a script before rendering.")
    issues = validate_story(script)
    if issues:
        raise HTTPException(status_code=400, detail={"message": "Script needs attention.", "issues": issues})
    try:
        result = render_short(
            project_id, project["title"], script["scenes"], script["narration"],
            script.get("voice_id", ""), script.get("voice_rate", 172), script.get("voice_volume", 0.95),
        )
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    with get_connection() as db:
        db.execute(
            "INSERT INTO exports(project_id,file_name,file_path,size_bytes,width,height,fps) VALUES(?,?,?,?,?,?,?)",
            (project_id, result["file_name"], result["video_path"], result["size_bytes"],
             result["width"], result["height"], result["fps"]),
        )
    return {"status": "rendered", **result, "download_url": f"/api/exports/{result['file_name']}"}


def build_youtube_metadata(project: dict, script: dict) -> dict:
    """Build editable, conservative YouTube metadata from saved project content."""
    raw_title = str(project.get("title", "BlockTales story")).strip()
    suggested_title = raw_title[:100].rstrip()
    hook = str(script.get("hook", "")).strip()
    disclaimer = str(script.get("disclaimer", "")).strip()
    story_type = str(project.get("story_type", "fiction"))
    description_parts = [hook or f"A new Roblox-inspired story from {suggested_title}.", "Subscribe for more stories. Every Block Has a Story."]
    if disclaimer:
        description_parts.append(disclaimer)
    if story_type == "real_life":
        description_parts.append("Please verify the original sources and factual details before publication.")
    description_parts.append("#Roblox #RobloxStories #BlockTales #Shorts")
    words = re.findall(r"[A-Za-z0-9]{3,}", f"{raw_title} {hook}")
    stop = {"the", "and", "for", "with", "that", "this", "from", "they", "them", "then", "when", "what", "your", "you", "was", "were", "have", "has", "into", "about"}
    keywords = []
    for word in words:
        item = word.lower()
        if item not in stop and item not in {x.lower() for x in keywords}:
            keywords.append(word)
    tags = ["Roblox", "Roblox stories", "BlockTales", "Roblox Shorts", "gaming shorts"] + keywords[:10]
    return {"title": suggested_title, "description": "\n\n".join(description_parts)[:5000], "tags": tags[:30], "notes": ["Metadata is a draft; review it before upload.", "Hashtags and tags do not guarantee reach."]}


@app.get("/api/exports")
def list_exports():
    with get_connection() as db:
        rows = db.execute(
            "SELECT e.*,p.title project_title FROM exports e JOIN projects p ON p.id=e.project_id "
            "ORDER BY e.created_at DESC"
        ).fetchall()
    return [{**dict(row), "download_url": f"/api/exports/{row['file_name']}"} for row in rows]


@app.post("/api/projects/{project_id}/produce")
def produce_project(project_id: int):
    """Generate a story when needed, then render it with the standalone cinematic engine."""
    with get_connection() as db:
        _project_or_404(db, project_id)
        existing_script = _get_script(db, project_id)
    generated = False
    if existing_script is None:
        generate_script(project_id)
        generated = True
    result = render_project(project_id)
    return {**result, "story_generated": generated, "production_engine": "hybrid_2_5d"}


@app.get("/api/metadata/exports/{export_id}")
def suggest_export_metadata(export_id: int):
    with get_connection() as db:
        row = db.execute("SELECT e.project_id,p.title,p.story_type FROM exports e JOIN projects p ON p.id=e.project_id WHERE e.id=?", (export_id,)).fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="Export not found.")
        script = _get_script(db, row["project_id"])
    if not script:
        raise HTTPException(status_code=400, detail="No saved story script is available for this export.")
    return build_youtube_metadata(dict(row), script)


@app.get("/api/exports/{file_name}")
def download_export(file_name: str):
    # Only allow a plain filename from the exports directory.
    if Path(file_name).name != file_name:
        raise HTTPException(status_code=400, detail="Invalid export filename.")
    path = EXPORT_DIR / file_name
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Export not found.")
    return FileResponse(path, media_type="video/mp4", filename=file_name)


@app.post("/api/projects/{project_id}/thumbnail")
def generate_project_thumbnail(project_id: int):
    with get_connection() as db:
        project = _project_or_404(db, project_id)
        script = _get_script(db, project_id)
    if not script:
        raise HTTPException(status_code=400, detail="Generate and save a story script before creating its thumbnail.")
    scene = (script.get("scenes") or [{}])[0]
    scene = {**scene, "hook": script.get("hook", "")}
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    file_name = f"blocktales_thumbnail_{project_id}_{stamp}.jpg"
    output = EXPORT_DIR / "thumbnails" / file_name
    try:
        create_thumbnail(project["title"], scene, output)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Thumbnail generation failed: {exc}") from exc
    return {"status": "ready", "file_name": file_name, "download_url": f"/api/thumbnails/{file_name}",
            "width": 1280, "height": 720}


@app.get("/api/thumbnails/{file_name}")
def download_thumbnail(file_name: str):
    if Path(file_name).name != file_name or not file_name.lower().endswith(".jpg"):
        raise HTTPException(status_code=400, detail="Invalid thumbnail filename.")
    path = EXPORT_DIR / "thumbnails" / file_name
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Thumbnail not found.")
    return FileResponse(path, media_type="image/jpeg", filename=file_name)


@app.get("/api/batches")
def list_batches():
    with get_connection() as db:
        rows = db.execute(
            "SELECT b.*,COUNT(i.id) item_count FROM batches b LEFT JOIN batch_items i ON i.batch_id=b.id "
            "GROUP BY b.id ORDER BY b.created_at DESC,b.id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/batches", status_code=201)
def create_batch(payload: BatchCreate):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Batch name cannot be blank.")
    with get_connection() as db:
        cursor = db.execute("INSERT INTO batches(name,target_count) VALUES(?,?)", (name, payload.target_count))
        return row_to_dict(db.execute("SELECT * FROM batches WHERE id=?", (cursor.lastrowid,)).fetchone())


@app.post("/api/batches/{batch_id}/projects/{project_id}", status_code=201)
def add_project_to_batch(batch_id: int, project_id: int):
    with get_connection() as db:
        batch = db.execute("SELECT * FROM batches WHERE id=?", (batch_id,)).fetchone()
        if batch is None:
            raise HTTPException(status_code=404, detail="Batch not found.")
        _project_or_404(db, project_id)
        count = db.execute("SELECT COUNT(*) n FROM batch_items WHERE batch_id=?", (batch_id,)).fetchone()["n"]
        if count >= batch["target_count"]:
            raise HTTPException(status_code=409, detail="This batch has reached its target size.")
        try:
            db.execute("INSERT INTO batch_items(batch_id,project_id,position) VALUES(?,?,?)",
                       (batch_id, project_id, count + 1))
        except Exception as exc:
            raise HTTPException(status_code=409, detail="Project is already in this batch.") from exc
    return {"status": "added", "batch_id": batch_id, "project_id": project_id}



CHARACTER_ASSET_DIR = ROOT_DIR / "assets" / "characters" / "rook"
ALLOWED_IMAGE_TYPES = {"image/png": ".png", "image/jpeg": ".jpg", "image/webp": ".webp"}



@app.post("/api/batches/{batch_id}/run")
def run_batch(batch_id: int):
    with get_connection() as db:
        batch = db.execute("SELECT * FROM batches WHERE id=?", (batch_id,)).fetchone()
        if batch is None:
            raise HTTPException(status_code=404, detail="Batch not found.")
        if batch["status"] == "running":
            raise HTTPException(status_code=409, detail="This batch is already running.")
        items = db.execute(
            "SELECT p.* FROM batch_items i JOIN projects p ON p.id=i.project_id "
            "WHERE i.batch_id=? ORDER BY i.position", (batch_id,)
        ).fetchall()
        if not items:
            raise HTTPException(status_code=400, detail="Add projects to this batch first.")
        db.execute("UPDATE batches SET status='running' WHERE id=?", (batch_id,))

    results = []
    for project_row in items:
        project = dict(project_row)
        if project["status"] != "approved":
            results.append({"project_id": project["id"], "title": project["title"],
                            "status": "skipped", "reason": "Script has not been approved."})
            continue
        with get_connection() as db:
            script = _get_script(db, project["id"])
        if not script:
            results.append({"project_id": project["id"], "title": project["title"],
                            "status": "skipped", "reason": "No saved script."})
            continue
        issues = validate_story(script)
        if issues:
            results.append({"project_id": project["id"], "title": project["title"],
                            "status": "skipped", "reason": "; ".join(issues)})
            continue
        try:
            rendered = render_short(project["id"], project["title"], script["scenes"], script["narration"])
            with get_connection() as db:
                db.execute(
                    "INSERT INTO exports(project_id,file_name,file_path,size_bytes,width,height,fps) VALUES(?,?,?,?,?,?,?)",
                    (project["id"], rendered["file_name"], rendered["video_path"], rendered["size_bytes"],
                     rendered["width"], rendered["height"], rendered["fps"]),
                )
            results.append({"project_id": project["id"], "title": project["title"],
                            "status": "rendered", "file_name": rendered["file_name"]})
        except Exception as exc:
            results.append({"project_id": project["id"], "title": project["title"],
                            "status": "failed", "reason": str(exc)[:400]})

    rendered_count = sum(1 for item in results if item["status"] == "rendered")
    skipped_or_failed = len(results) - rendered_count
    final_status = "completed" if rendered_count == len(results) else ("partial" if rendered_count else "failed")
    with get_connection() as db:
        db.execute("UPDATE batches SET status=? WHERE id=?", (final_status, batch_id))
    return {"batch_id": batch_id, "status": final_status, "rendered": rendered_count,
            "not_rendered": skipped_or_failed, "results": results}


@app.get("/api/queue")
def get_render_queue():
    return queue_snapshot()


@app.post("/api/batches/{batch_id}/enqueue")
def enqueue_batch(batch_id: int):
    try:
        return enqueue_batch_jobs(batch_id)
    except ValueError as exc:
        message = str(exc)
        status = 404 if message == "Batch not found." else 409
        raise HTTPException(status_code=status, detail=message) from exc


@app.post("/api/batches/{batch_id}/pause")
def pause_batch(batch_id: int):
    try:
        return pause_batch_jobs(batch_id)
    except ValueError as exc:
        message = str(exc)
        status = 404 if message == "Batch not found." else 409
        raise HTTPException(status_code=status, detail=message) from exc


@app.post("/api/batches/{batch_id}/resume")
def resume_batch(batch_id: int):
    try:
        return resume_batch_jobs(batch_id)
    except ValueError as exc:
        message = str(exc)
        status = 404 if message == "Batch not found." else 409
        raise HTTPException(status_code=status, detail=message) from exc


@app.post("/api/queue/jobs/{job_id}/retry")
def retry_job(job_id: int):
    try:
        return retry_render_job(job_id)
    except ValueError as exc:
        message = str(exc)
        status = 404 if message == "Render job not found." else 409
        raise HTTPException(status_code=status, detail=message) from exc


@app.get("/api/characters/rook/assets")
def list_rook_assets():
    CHARACTER_ASSET_DIR.mkdir(parents=True, exist_ok=True)
    assets = []
    for path in sorted(CHARACTER_ASSET_DIR.iterdir()):
        if path.is_file() and path.suffix.lower() in {".png", ".jpg", ".webp"}:
            stat = path.stat()
            assets.append({"name": path.name, "url": f"/api/characters/rook/assets/{path.name}",
                           "size_bytes": stat.st_size, "updated_at": stat.st_mtime_ns})
    return {"character_id": "BT-001", "assets": assets}


@app.post("/api/characters/rook/assets", status_code=201)
async def upload_rook_asset(slot: str = Form(...), file: UploadFile = File(...)):
    allowed_slots = {"front", "side", "back", "idle", "happy", "angry", "surprised", "walk"}
    if slot not in allowed_slots:
        raise HTTPException(status_code=400, detail="Choose a supported character asset slot.")
    extension = ALLOWED_IMAGE_TYPES.get(file.content_type or "")
    if not extension:
        raise HTTPException(status_code=415, detail="Upload a PNG, JPEG or WebP image.")
    data = await file.read(8 * 1024 * 1024 + 1)
    if len(data) > 8 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Character images must be 8 MB or smaller.")
    try:
        from PIL import Image
        image = Image.open(io.BytesIO(data))
        image.verify()
        image = Image.open(io.BytesIO(data))
        if image.width > 4096 or image.height > 4096:
            raise ValueError("Character images must be no larger than 4096 × 4096 pixels.")
        image.load()
    except Exception as exc:
        message = str(exc) if isinstance(exc, ValueError) else "The uploaded file is not a valid image."
        raise HTTPException(status_code=400, detail=message) from exc
    CHARACTER_ASSET_DIR.mkdir(parents=True, exist_ok=True)
    # A slot has exactly one active file. Prevent stale front.png/front.jpg
    # duplicates from making the renderer silently select an older reference.
    target = CHARACTER_ASSET_DIR / f"{slot}{extension}"
    temporary_target = CHARACTER_ASSET_DIR / f".{slot}{extension}.upload"
    temporary_target.write_bytes(data)
    try:
        temporary_target.replace(target)
        for old_asset in CHARACTER_ASSET_DIR.glob(f"{slot}.*"):
            if old_asset != target and old_asset.is_file() and old_asset.suffix.lower() in {".png", ".jpg", ".webp"}:
                old_asset.unlink()
    finally:
        temporary_target.unlink(missing_ok=True)
    return {"status": "uploaded", "slot": slot, "name": target.name,
            "size_bytes": len(data), "url": f"/api/characters/rook/assets/{target.name}"}


@app.delete("/api/characters/rook/assets/{slot}")
def delete_rook_asset(slot: str):
    allowed_slots = {"front", "side", "back", "idle", "happy", "angry", "surprised", "walk"}
    if slot not in allowed_slots:
        raise HTTPException(status_code=400, detail="Choose a supported character asset slot.")
    removed = 0
    for asset in CHARACTER_ASSET_DIR.glob(f"{slot}.*"):
        if asset.is_file() and asset.suffix.lower() in {".png", ".jpg", ".webp"}:
            asset.unlink()
            removed += 1
    if not removed:
        raise HTTPException(status_code=404, detail="No asset is installed in that slot.")
    return {"status": "deleted", "slot": slot}


@app.get("/api/characters/rook/assets/{file_name}")
def get_rook_asset(file_name: str):
    if Path(file_name).name != file_name or Path(file_name).suffix.lower() not in {".png", ".jpg", ".webp"}:
        raise HTTPException(status_code=400, detail="Invalid character asset name.")
    target = CHARACTER_ASSET_DIR / file_name
    if not target.is_file():
        raise HTTPException(status_code=404, detail="Character asset not found.")
    return FileResponse(target)




@app.get("/api/youtube/status")
def youtube_status():
    return credentials_status()


@app.post("/api/youtube/credentials")
async def upload_youtube_credentials(file: UploadFile = File(...)):
    data = await file.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise HTTPException(status_code=413, detail="OAuth client JSON must be 1 MB or smaller.")
    try:
        save_client_secret(data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return credentials_status()


@app.post("/api/youtube/connect")
def connect_youtube_channel():
    try:
        return connect_youtube()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/api/youtube/published")
def list_published_videos():
    with get_connection() as db:
        rows = db.execute(
            "SELECT v.*,e.file_name FROM published_videos v "
            "JOIN exports e ON e.id=v.export_id ORDER BY v.created_at DESC"
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/youtube/upload")
def publish_approved_video(payload: YouTubeUploadRequest):
    if not payload.approved or payload.confirmation.strip() != "PUBLISH":
        raise HTTPException(status_code=403, detail="Explicit approval is required. Confirm with the word PUBLISH.")
    if payload.publish_at and payload.privacy_status != "private":
        raise HTTPException(status_code=400, detail="Scheduled uploads must remain private until the scheduled time.")
    with get_connection() as db:
        export = db.execute("SELECT * FROM exports WHERE id=?", (payload.export_id,)).fetchone()
        if export is None:
            raise HTTPException(status_code=404, detail="Export not found.")
    video_path = Path(export["file_path"]).resolve()
    if not video_path.is_relative_to(EXPORT_DIR.resolve()):
        raise HTTPException(status_code=400, detail="Export path is outside the studio exports folder.")
    try:
        result = youtube_upload(video_path, payload.title.strip(), payload.description,
                                payload.tags, payload.privacy_status, payload.publish_at,
                                payload.made_for_kids)
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    with get_connection() as db:
        db.execute(
            "INSERT INTO published_videos(export_id,video_id,video_url,privacy_status,scheduled) VALUES(?,?,?,?,?)",
            (payload.export_id, result["video_id"], result["url"], result["privacy_status"],
             1 if result["scheduled"] else 0),
        )
    return {"status": "uploaded", **result}


@app.get("/api/backup")
def download_backup():
    """Create a portable backup without copying OAuth tokens or API keys."""
    temporary = tempfile.NamedTemporaryFile(prefix="blocktales_backup_", suffix=".zip", delete=False)
    archive_path = Path(temporary.name)
    temporary.close()
    snapshot_path = archive_path.with_suffix(".sqlite")
    try:
        source = sqlite3.connect(DB_PATH)
        destination = sqlite3.connect(snapshot_path)
        try:
            source.backup(destination)
        finally:
            destination.close()
            source.close()
        manifest = {
            "application": "BlockTales Auto Studio",
            "database": "blocktales.db",
            "included": ["SQLite project database", "exports/", "assets/"],
            "excluded": ["OAuth tokens", "OAuth client secrets", ".env", "API keys"],
            "note": "Reconnect external services after restoring this backup.",
        }
        with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=1) as archive:
            archive.write(snapshot_path, "data/blocktales.db")
            archive.writestr("BACKUP_MANIFEST.json", json.dumps(manifest, indent=2))
            for folder in (ROOT_DIR / "exports", ROOT_DIR / "assets"):
                if folder.is_dir():
                    for file_path in folder.rglob("*"):
                        if file_path.is_file():
                            archive.write(file_path, file_path.relative_to(ROOT_DIR).as_posix())
        return FileResponse(
            archive_path,
            media_type="application/zip",
            filename=f"blocktales_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip",
            background=BackgroundTask(lambda: archive_path.unlink(missing_ok=True)),
        )
    except Exception:
        archive_path.unlink(missing_ok=True)
        raise
    finally:
        snapshot_path.unlink(missing_ok=True)


@app.get("/api/settings")
def get_settings():
    return {
        "channel_name": "BlockTales", "tagline": "Every Block Has a Story.",
        "visual_style": "hybrid Roblox cinematic 2.5D", "render_engine": "standalone local animated scene renderer", "story_ai": "hybrid", "publishing": "approval_required",
        "batch_size": 10, "export_width": 720, "export_height": 1280, "export_fps": 30,
        "processing": "persistent_sequential_queue",
        "mascot": {"name": "ROOK", "character_id": "BT-001", "assets_installed": any(CHARACTER_ASSET_DIR.glob("front.*")),
                   "renderer_note": "Standalone 2.5D scene renderer with location-specific environments, multi-character block avatars, procedural movement and camera motion; not Roblox gameplay capture."},
        "capabilities": {"local_story_templates": True, "openrouter_configured": openrouter_configured(), "windows_sapi_voice": True,
                         "ffmpeg_render": bool(find_ffmpeg()), "persistent_render_queue": True, "youtube_upload": credentials_status()["connected"]},
    }


@app.get("/api/roblox/manifest/{project_id}")
def roblox_manifest(project_id: int):
    """Return a compact, validated scene manifest for the official Studio plugin."""
    with get_connection() as db:
        project = _project_or_404(db, project_id)
        script = _get_script(db, project_id)
    if not script:
        raise HTTPException(status_code=404, detail="Generate a story script before sending it to Roblox Studio.")
    issues = validate_story(script)
    if issues:
        raise HTTPException(status_code=409, detail={"message": "The saved script is not ready for scene generation.", "issues": issues})
    default_cast = [
        {"id": "BT-001", "name": "ROOK", "hair": "Institutional white", "shirt": "Really black", "accent": "Crimson"},
        {"id": "BT-002", "name": "MILO", "hair": "Brown", "shirt": "Teal", "accent": "White"},
        {"id": "BT-003", "name": "JAYDEN", "hair": "Black", "shirt": "Really red", "accent": "Black"},
        {"id": "BT-004", "name": "MS. REED", "hair": "Dark stone grey", "shirt": "Bright blue", "accent": "Dark stone grey"},
    ]
    scenes_source = script.get("scenes", [])
    cast = next((item.get("cast") for item in scenes_source
                 if isinstance(item.get("cast"), list) and item.get("cast")), default_cast)
    scenes = []
    for index, scene in enumerate(scenes_source, start=1):
        scene_payload = {
            "index": index,
            "beat": str(scene.get("beat", f"Scene {index}"))[:40],
            "location": str(scene.get("location", "Blocktown"))[:100],
            "action": str(scene.get("action", scene.get("visual", "")))[:500],
            "camera": str(scene.get("camera", "medium shot"))[:160],
            "duration": max(3, min(18, int(scene.get("duration", 8) or 8))),
            "characters": [str(value)[:24] for value in scene.get("characters", ["BT-001"])[:5]],
            "narration": str(scene.get("narration", ""))[:1800],
            "dialogue": scene.get("dialogue", [])[:8] if isinstance(scene.get("dialogue", []), list) else [],
            "shots": scene.get("shots", [])[:8] if isinstance(scene.get("shots", []), list) else [],
            "action_events": scene.get("action_events", [])[:24] if isinstance(scene.get("action_events", []), list) else [],
            "sfx": scene.get("sfx", [])[:12] if isinstance(scene.get("sfx", []), list) else [],
        }
        scene_payload["director"] = compile_scene_director(scene_payload, cast)
        scenes.append(scene_payload)
    return {
        "schema_version": 2,
        "project_id": project_id,
        "title": str(project["title"])[:120],
        "narration": str(script.get("narration", ""))[:12000],
        "cast": cast,
        "scenes": scenes,
        "render_profile": {"width": 720, "height": 1280, "fps": 30},
    }



@app.post("/api/projects/{project_id}/roblox-capture")
async def finish_roblox_capture(project_id: int, file: UploadFile = File(...)):
    """Finish a Studio viewport capture with the saved narration and captions."""
    with get_connection() as db:
        project = _project_or_404(db, project_id)
        script = _get_script(db, project_id)
    if not script:
        raise HTTPException(status_code=400, detail="Generate and save a story before importing a Roblox capture.")
    if not file.filename or Path(file.filename).suffix.lower() not in {".mp4", ".mov", ".mkv"}:
        raise HTTPException(status_code=415, detail="Upload a Roblox capture video (MP4, MOV, or MKV).")
    raw_dir = ROOT_DIR / "data" / "roblox_captures"
    raw_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    raw_path = raw_dir / f"capture_{project_id}_{stamp}.mp4"
    total = 0
    try:
        with raw_path.open("wb") as target:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total += len(chunk)
                if total > 400 * 1024 * 1024:
                    raise HTTPException(status_code=413, detail="Capture exceeds the 400 MB upload limit.")
                target.write(chunk)
        with raw_path.open("rb") as source:
            header = source.read(32)
        if b"ftyp" not in header:
            raise HTTPException(status_code=415, detail="The uploaded file is not a valid MP4 container.")
        try:
            result = finalize_roblox_capture(
                project_id, raw_path, script["scenes"], script["narration"],
                script.get("voice_id", ""), script.get("voice_rate", 172),
                script.get("voice_volume", 0.95),
            )
        except Exception as exc:
            raise HTTPException(status_code=503, detail=f"Roblox video finishing failed: {exc}") from exc
        with get_connection() as db:
            db.execute(
                "INSERT INTO exports(project_id,file_name,file_path,size_bytes,width,height,fps) VALUES(?,?,?,?,?,?,?)",
                (project_id, result["file_name"], result["video_path"], result["size_bytes"],
                 result["width"], result["height"], result["fps"]),
            )
        return {"status": "finished", **result, "download_url": f"/api/exports/{result['file_name']}"}
    finally:
        raw_path.unlink(missing_ok=True)
        await file.close()


@app.get("/api/capabilities")
def capabilities():
    return {"story_engine": "OpenRouter + local template fallback" if openrouter_configured() else "local templates (configure OPENROUTER_API_KEY for online AI)", "openrouter_configured": openrouter_configured(), "voice_engine": "Windows SAPI via pyttsx3",
            "ffmpeg": bool(find_ffmpeg()), "youtube_publishing": "connected" if credentials_status()["connected"] else "requires OAuth setup",
            "rook_assets": "optional uploaded ROOK reference overlays" if any(CHARACTER_ASSET_DIR.glob("front.*")) else "built-in procedural Roblox-style avatar", "render_queue": "persistent sequential worker", "network_required_for_core_story": False}
