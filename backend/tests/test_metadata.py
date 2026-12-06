import unittest

from backend.main import build_youtube_metadata


class YouTubeMetadataTests(unittest.TestCase):
    def test_metadata_uses_saved_story_and_keeps_real_life_verification_note(self):
        draft = build_youtube_metadata(
            {"title": "The Hidden Door", "story_type": "real_life"},
            {"hook": "Nobody expected the door to open.", "disclaimer": "Dramatized retelling."},
        )
        self.assertEqual(draft["title"], "The Hidden Door")
        self.assertIn("Nobody expected", draft["description"])
        self.assertIn("verify the original sources", draft["description"])
        self.assertIn("BlockTales", draft["tags"])
        self.assertLessEqual(len(draft["title"]), 100)

    def test_metadata_does_not_claim_reach_guarantees(self):
        draft = build_youtube_metadata({"title": "A Story"}, {"hook": "A strange event."})
        self.assertTrue(any("do not guarantee reach" in note for note in draft["notes"]))


if __name__ == "__main__":
    unittest.main()
