from __future__ import annotations

import os
import sqlite3
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.getenv("BLOCKTALES_DATA_DIR", ROOT_DIR / "data"))
DB_PATH = DATA_DIR / "blocktales.db"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    with get_connection() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                concept TEXT NOT NULL DEFAULT '',
                story_type TEXT NOT NULL DEFAULT 'fiction',
                status TEXT NOT NULL DEFAULT 'idea',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS batches (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                target_count INTEGER NOT NULL DEFAULT 10,
                status TEXT NOT NULL DEFAULT 'draft',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS batch_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_id INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
                project_id INTEGER REFERENCES projects(id) ON DELETE SET NULL,
                position INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'queued',
                UNIQUE(batch_id, position)
            );
            CREATE TABLE IF NOT EXISTS project_scripts (
                project_id INTEGER PRIMARY KEY REFERENCES projects(id) ON DELETE CASCADE,
                logline TEXT NOT NULL DEFAULT '',
                hook TEXT NOT NULL DEFAULT '',
                narration TEXT NOT NULL DEFAULT '',
                disclaimer TEXT NOT NULL DEFAULT '',
                scenes_json TEXT NOT NULL DEFAULT '[]',
                voice_id TEXT NOT NULL DEFAULT '',
                voice_rate INTEGER NOT NULL DEFAULT 172,
                voice_volume REAL NOT NULL DEFAULT 0.95,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS exports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                size_bytes INTEGER NOT NULL DEFAULT 0,
                width INTEGER NOT NULL,
                height INTEGER NOT NULL,
                fps INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS footage_assets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                source_url TEXT NOT NULL DEFAULT '',
                creator TEXT NOT NULL DEFAULT '',
                rights_status TEXT NOT NULL DEFAULT 'review',
                license_name TEXT NOT NULL DEFAULT '',
                license_url TEXT NOT NULL DEFAULT '',
                attribution TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_footage_created ON footage_assets(created_at DESC);
            CREATE TABLE IF NOT EXISTS published_videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                export_id INTEGER NOT NULL REFERENCES exports(id) ON DELETE CASCADE,
                video_id TEXT NOT NULL,
                video_url TEXT NOT NULL,
                privacy_status TEXT NOT NULL,
                scheduled INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_projects_updated ON projects(updated_at DESC);
            CREATE INDEX IF NOT EXISTS idx_batches_created ON batches(created_at DESC);
            CREATE INDEX IF NOT EXISTS idx_exports_project ON exports(project_id, created_at DESC);
            CREATE TABLE IF NOT EXISTS render_jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                batch_id INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
                project_id INTEGER NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
                status TEXT NOT NULL DEFAULT 'queued',
                progress INTEGER NOT NULL DEFAULT 0,
                attempts INTEGER NOT NULL DEFAULT 0,
                error TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );
            CREATE INDEX IF NOT EXISTS idx_render_jobs_status ON render_jobs(status, created_at);
            CREATE INDEX IF NOT EXISTS idx_render_jobs_batch ON render_jobs(batch_id, status);
            """
        )
        # Lightweight additive migration for databases created by earlier studio versions.
        columns = {row["name"] for row in db.execute("PRAGMA table_info(project_scripts)")}
        migrations = {
            "voice_id": "TEXT NOT NULL DEFAULT ''",
            "voice_rate": "INTEGER NOT NULL DEFAULT 172",
            "voice_volume": "REAL NOT NULL DEFAULT 0.95",
        }
        for name, declaration in migrations.items():
            if name not in columns:
                db.execute(f"ALTER TABLE project_scripts ADD COLUMN {name} {declaration}")


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row is not None else None
