import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import backend.database as database
from backend.database import get_connection, init_db


class RenderQueueSchemaTests(unittest.TestCase):
    def test_existing_script_table_gets_voice_settings_migration(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            db_path = root / "legacy.db"
            with sqlite3.connect(db_path) as legacy:
                legacy.execute(
                    """CREATE TABLE project_scripts (
                        project_id INTEGER PRIMARY KEY,
                        logline TEXT NOT NULL DEFAULT '',
                        hook TEXT NOT NULL DEFAULT '',
                        narration TEXT NOT NULL DEFAULT '',
                        disclaimer TEXT NOT NULL DEFAULT '',
                        scenes_json TEXT NOT NULL DEFAULT '[]',
                        updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                    )"""
                )
            with patch.object(database, "DATA_DIR", root), patch.object(database, "DB_PATH", db_path):
                init_db()
                db = get_connection()
                try:
                    columns = {row["name"] for row in db.execute("PRAGMA table_info(project_scripts)")}
                    self.assertTrue({"voice_id", "voice_rate", "voice_volume"} <= columns)
                finally:
                    db.close()

    def test_persistent_render_jobs_table_is_created(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(database, "DATA_DIR", Path(directory)), patch.object(
                database, "DB_PATH", Path(directory) / "test.db"
            ):
                init_db()
                db = get_connection()
                try:
                    columns = {row["name"] for row in db.execute("PRAGMA table_info(render_jobs)")}
                    self.assertTrue({"id", "batch_id", "project_id", "status", "attempts", "error"} <= columns)
                    script_columns = {row["name"] for row in db.execute("PRAGMA table_info(project_scripts)")}
                    self.assertTrue({"voice_id", "voice_rate", "voice_volume"} <= script_columns)
                finally:
                    db.close()


if __name__ == "__main__":
    unittest.main()
