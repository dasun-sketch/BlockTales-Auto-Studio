import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

import backend.database as database
import backend.main as main


class BackupTests(unittest.TestCase):
    def test_backup_contains_database_exports_and_assets_but_not_secrets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            data_dir = root / "data"
            exports = root / "exports"
            assets = root / "assets" / "characters" / "rook"
            exports.mkdir()
            assets.mkdir(parents=True)
            (exports / "sample.mp4").write_bytes(b"sample export")
            (assets / "front.png").write_bytes(b"sample asset")
            with patch.object(database, "DATA_DIR", data_dir), patch.object(
                database, "DB_PATH", data_dir / "blocktales.db"
            ), patch.object(main, "DB_PATH", data_dir / "blocktales.db"), patch.object(
                main, "ROOT_DIR", root
            ):
                database.init_db()
                response = main.download_backup()
                archive_path = Path(response.path)
                try:
                    with zipfile.ZipFile(archive_path) as archive:
                        names = set(archive.namelist())
                        self.assertIn("data/blocktales.db", names)
                        self.assertIn("exports/sample.mp4", names)
                        self.assertIn("assets/characters/rook/front.png", names)
                        manifest = json.loads(archive.read("BACKUP_MANIFEST.json"))
                        self.assertIn("OAuth tokens", manifest["excluded"])
                        self.assertFalse(any("youtube_token" in name for name in names))
                finally:
                    archive_path.unlink(missing_ok=True)


if __name__ == "__main__":
    unittest.main()
