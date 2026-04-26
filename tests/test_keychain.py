from __future__ import annotations

import unittest
from pathlib import Path

from job_ready_ai.core.keychain import Keychain


GROQ_KEY_PATH = Path.cwd() / "api_keys" / "groq" / "api_key.txt"


class KeychainTest(unittest.TestCase):
    def test_discovers_standard_provider_folder(self) -> None:
        original = GROQ_KEY_PATH.read_text(encoding="utf-8") if GROQ_KEY_PATH.exists() else None
        try:
            GROQ_KEY_PATH.write_text("test-provider-key", encoding="utf-8")

            selected = Keychain(Path.cwd() / "api_keys").choose_provider()

            self.assertIsNotNone(selected)
            self.assertEqual(selected.provider, "groq")
            self.assertEqual(selected.value, "test-provider-key")
        finally:
            if original is None and GROQ_KEY_PATH.exists():
                GROQ_KEY_PATH.unlink()
            elif original is not None:
                GROQ_KEY_PATH.write_text(original, encoding="utf-8")


if __name__ == "__main__":
    unittest.main()
