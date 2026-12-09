import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from backend.cinematic_renderer import HEIGHT, WIDTH, render_keyframe


class CinematicRendererTests(unittest.TestCase):
    def test_scene_renderer_outputs_vertical_rgb_frame(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "frame.png"
            render_keyframe(
                "The Hidden Door",
                {
                    "beat": "HOOK",
                    "location": "Blocktown Secondary School classroom",
                    "action": "ROOK and MILO discover a hidden envelope.",
                    "narration": "I knew something was wrong.",
                    "characters": ["BT-001", "BT-002"],
                    "cast": [
                        {"id": "BT-001", "name": "ROOK"},
                        {"id": "BT-002", "name": "MILO"},
                    ],
                },
                0, 0, 8, output,
            )
            self.assertTrue(output.is_file())
            with Image.open(output) as frame:
                self.assertEqual(frame.size, (WIDTH, HEIGHT))
                self.assertEqual(frame.mode, "RGB")

    def test_keyframes_change_with_animation_phase(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scene = {
                "location": "school corridor",
                "action": "ROOK runs down the corridor.",
                "narration": "I ran as fast as I could.",
                "characters": ["BT-001"],
                "cast": [{"id": "BT-001", "name": "ROOK"}],
            }
            first, last = root / "first.png", root / "last.png"
            render_keyframe("Run", scene, 0, 0, 8, first)
            render_keyframe("Run", scene, 0, 4, 8, last)
            with Image.open(first) as a, Image.open(last) as b:
                self.assertIsNotNone(ImageChops.difference(a, b).getbbox())

    def test_worlds_have_distinct_backgrounds(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            school, forest = root / "school.png", root / "forest.png"
            base = {"action": "ROOK looks around.", "narration": "Where am I?", "characters": ["BT-001"]}
            render_keyframe("School", {**base, "location": "school classroom"}, 0, 0, 8, school)
            render_keyframe("Forest", {**base, "location": "forest path"}, 0, 0, 8, forest)
            with Image.open(school) as a, Image.open(forest) as b:
                self.assertIsNotNone(ImageChops.difference(a, b).getbbox())


if __name__ == "__main__":
    unittest.main()
