import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi import HTTPException

import backend.database as database
import backend.main as main


class ProjectLifecycleTests(unittest.TestCase):
    def _database(self, root):
        database.init_db()
        return database.get_connection()

    def test_project_with_active_render_job_cannot_be_deleted(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(database, "DATA_DIR", root / "data"), patch.object(
                database, "DB_PATH", root / "data" / "blocktales.db"
            ), patch.object(main, "ROOT_DIR", root), patch.object(
                main, "EXPORT_DIR", root / "exports"
            ):
                db = self._database(root)
                try:
                    project_id = db.execute(
                        "INSERT INTO projects(title) VALUES('Protected project')"
                    ).lastrowid
                    batch_id = db.execute(
                        "INSERT INTO batches(name) VALUES('Queue')"
                    ).lastrowid
                    db.execute(
                        "INSERT INTO render_jobs(batch_id,project_id,status) VALUES(?,?,'queued')",
                        (batch_id, project_id),
                    )
                    db.commit()
                finally:
                    db.close()

                with self.assertRaises(HTTPException) as caught:
                    main.delete_project(project_id)
                self.assertEqual(caught.exception.status_code, 409)

                db = database.get_connection()
                try:
                    self.assertIsNotNone(db.execute(
                        "SELECT id FROM projects WHERE id=?", (project_id,)
                    ).fetchone())
                finally:
                    db.close()

    def test_project_cannot_be_approved_without_a_valid_script(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with patch.object(database, "DATA_DIR", root / "data"), patch.object(
                database, "DB_PATH", root / "data" / "blocktales.db"
            ):
                database.init_db()
                db = database.get_connection()
                try:
                    project_id = db.execute(
                        "INSERT INTO projects(title) VALUES('Unscripted project')"
                    ).lastrowid
                    db.commit()
                finally:
                    db.close()
                with self.assertRaises(HTTPException) as caught:
                    main.update_project(project_id, "approved")
                self.assertEqual(caught.exception.status_code, 409)


    def test_project_delete_removes_export_file(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            export_dir = root / "exports"
            export_dir.mkdir()
            video = export_dir / "test.mp4"
            video.write_bytes(b"test video")
            with patch.object(database, "DATA_DIR", root / "data"), patch.object(
                database, "DB_PATH", root / "data" / "blocktales.db"
            ), patch.object(main, "ROOT_DIR", root), patch.object(
                main, "EXPORT_DIR", export_dir
            ):
                db = self._database(root)
                try:
                    project_id = db.execute(
                        "INSERT INTO projects(title) VALUES('Disposable project')"
                    ).lastrowid
                    db.execute(
                        "INSERT INTO exports(project_id,file_name,file_path,size_bytes,width,height,fps) VALUES(?,?,?,?,?,?,?)",
                        (project_id, video.name, str(video), video.stat().st_size, 720, 1280, 30),
                    )
                    db.commit()
                finally:
                    db.close()

                main.delete_project(project_id)
                self.assertFalse(video.exists())
                db = database.get_connection()
                try:
                    self.assertIsNone(db.execute(
                        "SELECT id FROM projects WHERE id=?", (project_id,)
                    ).fetchone())
                finally:
                    db.close()


if __name__ == "__main__":
    unittest.main()
