from __future__ import annotations

import os
import sqlite3
from pathlib import Path
from typing import Iterator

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

            CREATE INDEX IF NOT EXISTS idx_projects_updated
                ON projects(updated_at DESC);
            CREATE INDEX IF NOT EXISTS idx_batches_created
                ON batches(created_at DESC);
            """
        )


def row_to_dict(row: sqlite3.Row | None) -> dict | None:
    return dict(row) if row is not None else None
