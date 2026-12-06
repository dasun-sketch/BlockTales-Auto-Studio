import tempfile
import unittest
from pathlib import Path

from PIL import Image

from backend.media_engine import HEIGHT, WIDTH, create_scene_image


class MediaEngineTests(unittest.TestCase):
    def test_procedural_scene_card_renders_vertical_frame(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "scene.png"
            create_scene_image(
                "The Hidden Door",
                {"beat": "HOOK", "visual": "A hidden door opens under the town.", "narration": "Nobody expected the door to open."},
                0,
                output,
            )
            self.assertTrue(output.is_file())
            with Image.open(output) as rendered:
                self.assertEqual(rendered.size, (WIDTH, HEIGHT))


if __name__ == "__main__":
    unittest.main()
