from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.database import get_connection, init_db, row_to_dict


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="BlockTales Auto Studio API",
    version="0.1.0",
    description="Local-first production workspace API.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)


class ProjectCreate(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    concept: str = Field(default="", max_length=2000)
    story_type: Literal["fiction", "real_life"] = "fiction"


class BatchCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    target_count: int = Field(default=10, ge=1, le=50)


@app.get("/")
def root():
    return {"name": "BlockTales Auto Studio API", "version": "0.1.0", "status": "online"}


@app.get("/api/health")
def health():
    with get_connection() as db:
        db.execute("SELECT 1")
    return {"status": "ok", "database": "connected", "mode": "local"}


@app.get("/api/overview")
def overview():
    with get_connection() as db:
        projects = db.execute("SELECT COUNT(*) AS n FROM projects").fetchone()["n"]
        batches = db.execute("SELECT COUNT(*) AS n FROM batches").fetchone()["n"]
        active = db.execute(
            "SELECT COUNT(*) AS n FROM batches WHERE status = 'running'"
        ).fetchone()["n"]
        recent = db.execute(
            "SELECT id, title, story_type, status, updated_at FROM projects "
            "ORDER BY updated_at DESC LIMIT 5"
        ).fetchall()
    return {
        "project_count": projects,
        "batch_count": batches,
        "active_batches": active,
        "recent_projects": [dict(row) for row in recent],
    }


@app.get("/api/projects")
def list_projects():
    with get_connection() as db:
        rows = db.execute(
            "SELECT * FROM projects ORDER BY updated_at DESC, id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/projects", status_code=201)
def create_project(payload: ProjectCreate):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=422, detail="Project title cannot be blank.")
    with get_connection() as db:
        cursor = db.execute(
            "INSERT INTO projects (title, concept, story_type) VALUES (?, ?, ?)",
            (title, payload.concept.strip(), payload.story_type),
        )
        row = db.execute(
            "SELECT * FROM projects WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return row_to_dict(row)


@app.patch("/api/projects/{project_id}")
def update_project(project_id: int, status: Literal["idea", "script", "approved", "archived"]):
    with get_connection() as db:
        cursor = db.execute(
            "UPDATE projects SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (status, project_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Project not found.")
        row = db.execute("SELECT * FROM projects WHERE id = ?", (project_id,)).fetchone()
    return row_to_dict(row)


@app.delete("/api/projects/{project_id}", status_code=204)
def delete_project(project_id: int):
    with get_connection() as db:
        cursor = db.execute("DELETE FROM projects WHERE id = ?", (project_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Project not found.")


@app.get("/api/batches")
def list_batches():
    with get_connection() as db:
        rows = db.execute(
            "SELECT b.*, COUNT(i.id) AS item_count FROM batches b "
            "LEFT JOIN batch_items i ON i.batch_id = b.id "
            "GROUP BY b.id ORDER BY b.created_at DESC, b.id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


@app.post("/api/batches", status_code=201)
def create_batch(payload: BatchCreate):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="Batch name cannot be blank.")
    with get_connection() as db:
        cursor = db.execute(
            "INSERT INTO batches (name, target_count) VALUES (?, ?)",
            (name, payload.target_count),
        )
        row = db.execute(
            "SELECT * FROM batches WHERE id = ?", (cursor.lastrowid,)
        ).fetchone()
    return row_to_dict(row)


@app.get("/api/settings")
def get_settings():
    return {
        "channel_name": "BlockTales",
        "tagline": "Every Block Has a Story.",
        "visual_style": "2.5D",
        "story_ai": "hybrid",
        "publishing": "approval_required",
        "batch_size": 10,
        "export_width": 720,
        "export_height": 1280,
        "export_fps": 30,
        "processing": "sequential",
        "mascot": {"name": "ROOK", "character_id": "BT-001", "assets_installed": False},
    }
