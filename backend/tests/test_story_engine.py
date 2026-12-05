import unittest

from backend.story_engine import build_story, validate_story


class StoryEngineTests(unittest.TestCase):
    def test_fiction_story_has_five_beats(self):
        story = build_story("Hidden Door", "a hidden door appears under the school", "fiction")
        self.assertEqual(len(story["scenes"]), 5)
        self.assertTrue(story["hook"])
        self.assertEqual(story["story_type"], "fiction")

    def test_real_life_draft_has_verification_warning(self):
        story = build_story("A true event", "a rescue during a storm", "real_life")
        self.assertIn("verify", story["disclaimer"].lower())

    def test_story_validation(self):
        story = build_story("Test", "a mystery")
        self.assertIsInstance(validate_story(story), list)


if __name__ == "__main__":
    unittest.main()
