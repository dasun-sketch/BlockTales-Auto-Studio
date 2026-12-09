import unittest

from backend.main import app


class AppImportTests(unittest.TestCase):
    def test_core_production_routes_are_registered(self):
        routes = {route.path for route in app.routes}
        self.assertIn("/api/projects/{project_id}/generate", routes)
        self.assertIn("/api/projects/{project_id}/render", routes)
        self.assertIn("/api/characters/rook/assets", routes)
        self.assertIn("/api/batches/{batch_id}/run", routes)
        self.assertIn("/api/audio/{file_name}", routes)
        self.assertIn("/api/voice/voices", routes)
        self.assertIn("/api/characters/rook/assets/{file_name}", routes)
        self.assertIn("/api/youtube/upload", routes)
        self.assertIn("/api/youtube/connect", routes)
        self.assertIn("/api/youtube/status", routes)
        self.assertIn("/api/queue", routes)
        self.assertIn("/api/batches/{batch_id}/enqueue", routes)
        self.assertIn("/api/batches/{batch_id}/pause", routes)
        self.assertIn("/api/batches/{batch_id}/resume", routes)
        self.assertIn("/api/queue/jobs/{job_id}/retry", routes)
        self.assertIn("/api/backup", routes)
        self.assertIn("/api/characters/rook/assets/{slot}", routes)
        self.assertIn("/api/footage", routes)
        self.assertIn("/api/footage/{asset_id}/file", routes)
        self.assertIn("/api/footage/{asset_id}", routes)


if __name__ == "__main__":
    unittest.main()
