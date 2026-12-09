import unittest
from backend.roblox_media import _caption_chunks, _stamp


class RobloxMediaTests(unittest.TestCase):
    def test_caption_chunks_are_readable_and_preserve_words(self):
        source = "I found the envelope beneath a pile of worksheets after school."
        chunks = _caption_chunks(source, max_chars=24)
        self.assertGreater(len(chunks), 1)
        self.assertEqual(" ".join(chunks), source)
        self.assertTrue(all(len(chunk) <= 24 or len(chunk.split()) == 1 for chunk in chunks))

    def test_srt_timestamp_format(self):
        self.assertEqual(_stamp(0), "00:00:00,000")
        self.assertEqual(_stamp(61.234), "00:01:01,234")
        self.assertEqual(_stamp(3661.999), "01:01:02,000")


if __name__ == "__main__":
    unittest.main()
