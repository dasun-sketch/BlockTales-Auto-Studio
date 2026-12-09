import tempfile
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from backend.media_engine import HEIGHT, WIDTH, _caption_chunks, _draw_caption, _split_narration_by_scene, create_scene_image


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

    def test_caption_chunks_split_narration_into_readable_groups(self):
        chunks = _caption_chunks("I opened the door and everyone in the hallway suddenly disappeared")
        self.assertEqual([len(chunk.split()) for chunk in chunks], [6, 5])

    def test_caption_text_is_split_from_final_narration(self):
        scenes = _split_narration_by_scene("one two three four five six seven eight nine", [1, 2])
        self.assertEqual(scenes, ["one two three", "four five six seven eight nine"])

    def test_caption_overlay_adds_visible_text_to_vertical_frame(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "source.png"
            output = root / "captioned.jpg"
            Image.new("RGB", (WIDTH, HEIGHT), (20, 20, 20)).save(source)
            _draw_caption(source, "I opened the door and everything changed", output)
            self.assertTrue(output.is_file())
            with Image.open(source) as original, Image.open(output) as rendered:
                self.assertEqual(rendered.size, (WIDTH, HEIGHT))
                self.assertIsNotNone(ImageChops.difference(original, rendered).getbbox())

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
