import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import backend.database as database
import backend.queue_worker as queue_worker
from backend.story_engine import build_story


class QueueWorkerTests(unittest.TestCase):
    def test_completed_project_is_not_queued_twice(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(database, "DATA_DIR", root), patch.object(
                database, "DB_PATH", root / "test.db"
            ):
                database.init_db()
                db = database.get_connection()
                try:
                    project_id = db.execute(
                        "INSERT INTO projects(title,concept,status) VALUES(?,?,?)",
                        ("The Hidden Key", "ROOK discovers a hidden key", "approved"),
                    ).lastrowid
                    batch_id = db.execute(
                        "INSERT INTO batches(name,target_count) VALUES(?,?)",
                        ("Test batch", 10),
                    ).lastrowid
                    db.execute(
                        "INSERT INTO batch_items(batch_id,project_id,position) VALUES(?,?,1)",
                        (batch_id, project_id),
                    )
                    story = build_story("The Hidden Key", "ROOK discovers a hidden key")
                    db.execute(
                        "INSERT INTO project_scripts(project_id,logline,hook,narration,disclaimer,scenes_json) VALUES(?,?,?,?,?,?)",
                        (project_id, story["logline"], story["hook"], story["narration"],
                         story["disclaimer"], json.dumps(story["scenes"])),
                    )
                    db.execute(
                        "INSERT INTO render_jobs(batch_id,project_id,status) VALUES(?,?,'completed')",
                        (batch_id, project_id),
                    )
                    db.commit()
                finally:
                    db.close()

                result = queue_worker.enqueue_batch_jobs(batch_id)
                self.assertEqual(result["queued"], 0)
                self.assertEqual(len(result["skipped"]), 1)
                self.assertIn("Already rendered", result["skipped"][0]["reason"])

                db = database.get_connection()
                try:
                    count = db.execute(
                        "SELECT COUNT(*) n FROM render_jobs WHERE batch_id=? AND project_id=?",
                        (batch_id, project_id),
                    ).fetchone()["n"]
                    self.assertEqual(count, 1)
                finally:
                    db.close()


if __name__ == "__main__":
    unittest.main()
