import os
import unittest
from unittest.mock import patch

from backend.ai_provider import generate_with_openrouter, is_configured


class AIProviderTests(unittest.TestCase):
    def test_local_fallback_when_key_is_missing(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(is_configured())
            self.assertIsNone(generate_with_openrouter("Test", "A mystery", "fiction"))

    def test_provider_configuration_detected(self):
        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "test-key"}):
            self.assertTrue(is_configured())


if __name__ == "__main__":
    unittest.main()
