import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

import backend.database as database
import backend.main as main


class FootageLibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.footage_dir = self.root / "assets" / "footage"
        self.footage_dir.mkdir(parents=True)
        self.file_path = self.footage_dir / "test_clip.mp4"
        self.file_path.write_bytes(b"x" * 2048)
        self.patches = [
            patch.object(database, "DATA_DIR", self.root / "data"),
            patch.object(database, "DB_PATH", self.root / "data" / "test.db"),
            patch.object(main, "FOOTAGE_DIR", self.footage_dir),
        ]
        for item in self.patches:
            item.start()
        database.init_db()
        with database.get_connection() as db:
            self.asset_id = db.execute(
                """INSERT INTO footage_assets(file_name,file_path,rights_status)
                   VALUES(?,?,?)""",
                ("test_clip.mp4", str(self.file_path), "owned"),
            ).lastrowid

    def tearDown(self):
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def test_list_hides_local_path_and_returns_preview_url(self):
        result = main.list_footage_assets()
        self.assertEqual(result["count"], 1)
        asset = result["assets"][0]
        self.assertNotIn("file_path", asset)
        self.assertEqual(asset["download_url"], f"/api/footage/{self.asset_id}/file")
        self.assertEqual(asset["rights_status"], "owned")

    def test_assigned_asset_cannot_be_deleted(self):
        with database.get_connection() as db:
            project_id = db.execute("INSERT INTO projects(title) VALUES(?)", ("Test project",)).lastrowid
            db.execute(
                "INSERT INTO project_scripts(project_id,scenes_json) VALUES(?,?)",
                (project_id, json.dumps([{"footage_asset_id": self.asset_id}])),
            )
        with self.assertRaises(HTTPException) as raised:
            main.delete_footage_asset(self.asset_id)
        self.assertEqual(raised.exception.status_code, 409)
        self.assertTrue(self.file_path.exists())

    def test_unassigned_asset_can_be_deleted(self):
        result = main.delete_footage_asset(self.asset_id)
        self.assertIsNone(result)
        self.assertFalse(self.file_path.exists())


if __name__ == "__main__":
    unittest.main()
