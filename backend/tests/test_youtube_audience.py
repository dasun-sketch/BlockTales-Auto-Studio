import unittest

from pydantic import ValidationError

from backend.main import YouTubeUploadRequest


class YouTubeAudienceTests(unittest.TestCase):
    def test_upload_requires_explicit_audience_declaration(self):
        with self.assertRaises(ValidationError):
            YouTubeUploadRequest(export_id=1, title="A Short")

    def test_upload_accepts_made_for_kids_declaration(self):
        payload = YouTubeUploadRequest(
            export_id=1,
            title="A Short",
            made_for_kids=True,
            approved=True,
            confirmation="PUBLISH",
        )
        self.assertTrue(payload.made_for_kids)


if __name__ == "__main__":
    unittest.main()
