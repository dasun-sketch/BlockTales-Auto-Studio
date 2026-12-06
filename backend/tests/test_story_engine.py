import unittest

from backend.story_engine import build_story, validate_story
from backend.ai_provider import _has_rook_first_person


class StoryEngineTests(unittest.TestCase):
    def test_fiction_story_has_five_beats_and_rook_first_person(self):
        story = build_story("Hidden Door", "a hidden door appears under the school", "fiction")
        self.assertEqual(len(story["scenes"]), 5)
        self.assertTrue(story["hook"])
        self.assertEqual(story["story_type"], "fiction")
        self.assertEqual(story["narrator"], "ROOK")
        self.assertEqual(story["point_of_view"], "first_person")
        for scene in story["scenes"]:
            self.assertRegex(scene["narration"].lower(), r"\b(i|my|me)\b")

    def test_real_life_draft_has_verification_warning_and_honest_narrator(self):
        story = build_story("A true event", "a rescue during a storm", "real_life")
        self.assertIn("verify", story["disclaimer"].lower())
        self.assertIn("I came across", story["scenes"][1]["narration"])
        self.assertIn("not a claimed real-world witness", story["disclaimer"])

    def test_online_story_requires_first_person_in_every_scene(self):
        self.assertTrue(_has_rook_first_person([
            {"narration": "I found the clue."}, {"narration": "Then I ran."},
            {"narration": "I was scared."}, {"narration": "My plan worked."},
            {"narration": "I escaped."},
        ]))
        self.assertFalse(_has_rook_first_person([
            {"narration": "I found the clue."}, {"narration": "He ran."},
            {"narration": "I was scared."}, {"narration": "My plan worked."},
            {"narration": "I escaped."},
        ]))

    def test_story_validation(self):
        story = build_story("Test", "a mystery")
        self.assertIsInstance(validate_story(story), list)
        self.assertEqual(validate_story(story), [])


if __name__ == "__main__":
    unittest.main()
