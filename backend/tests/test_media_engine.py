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

    def test_character_idle_motion_changes_character_position(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "frame_a.png"
            second = root / "frame_b.png"
            scene = {"beat": "HOOK", "visual": "A reveal.", "narration": "What happened?"}
            create_scene_image("ROOK", scene, 0, first, motion_frame=0)
            create_scene_image("ROOK", scene, 0, second, motion_frame=2)
            with Image.open(first) as a, Image.open(second) as b:
                self.assertIsNotNone(ImageChops.difference(a, b).getbbox())

    def test_thumbnail_is_1280_by_720_jpeg(self):
        from backend.media_engine import create_thumbnail
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "thumbnail.jpg"
            create_thumbnail("The Secret Door", {"hook": "Nobody saw this coming", "thumbnail_pose": "surprised"}, output)
            self.assertTrue(output.is_file())
            with Image.open(output) as rendered:
                self.assertEqual(rendered.size, (1280, 720))
                self.assertEqual(rendered.format, "JPEG")


if __name__ == "__main__":
    unittest.main()
