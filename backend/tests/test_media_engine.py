import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from backend.media_engine import HEIGHT, WIDTH, create_scene_image


class MediaEngineTests(unittest.TestCase):
    def test_rook_expression_changes_with_story_beat(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            surprised = root / "surprised.png"
            happy = root / "happy.png"
            create_scene_image("ROOK", {"beat": "HOOK", "visual": "A reveal.", "narration": "What happened?"}, 0, surprised)
            create_scene_image("ROOK", {"beat": "PAYOFF", "visual": "A reveal.", "narration": "What happened?"}, 0, happy)
            with Image.open(surprised) as first, Image.open(happy) as second:
                self.assertIsNotNone(ImageChops.difference(first, second).getbbox())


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
