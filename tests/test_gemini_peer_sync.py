import importlib.util
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "gemini_peer_sync.py"
SPEC = importlib.util.spec_from_file_location("gemini_peer_sync", SCRIPT)
sync = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sync)


class GeminiPeerSyncTests(unittest.TestCase):
    def test_safe_source_scope(self):
        self.assertTrue(sync.allowed_main("skills/welding-knowledge-base/SKILL.md"))
        self.assertTrue(sync.allowed_main("knowledge/welding/README.md"))
        self.assertFalse(sync.allowed_main("projects/customer-123/contract.md"))
        self.assertFalse(sync.allowed_main("docs/audits/private.md"))
        self.assertFalse(sync.allowed_main("../private.md"))
        self.assertFalse(sync.allowed_main("assets/photo.jpg"))

    def test_secret_filter(self):
        self.assertTrue(sync.sensitive("key = ghp_" + "A" * 25))
        self.assertTrue(sync.sensitive("contact: worker@example.com"))
        self.assertFalse(sync.sensitive("ISO 9606-1, 10 mm, welding scope candidate"))

    def test_peers_unread_only(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / "exchange/grok"
            folder.mkdir(parents=True)
            note = folder / "2026-11-19-export.md"
            note.write_text("ID: G-01\nВывод: необходимость проверки шва", encoding="utf-8")
            now = datetime(2026, 11, 19, tzinfo=ZoneInfo("Europe/Moscow"))
            content, fingerprints = sync.read_peers(root, {}, now)
            self.assertIn("G-01", content)
            self.assertIn("grok/2026-11-19-export.md", fingerprints)
            content, fingerprints = sync.read_peers(root, fingerprints, now)
            self.assertEqual(content, "")
            self.assertEqual(fingerprints, {})

    def test_validation_of_generated_note(self):
        self.assertEqual(sync.safe_body({"body": "ID: G-02 | candidate"}, 10), "ID: G-02 | candidate")
        with self.assertRaises(ValueError):
            sync.safe_body({"body": "---\nsecret\n---"}, 10)
        with self.assertRaises(ValueError):
            sync.safe_body({"body": "password=hidden"}, 10)

    def test_no_optional_repositories(self):
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(sync.recent_topic_repos(Path(temp)), ("", []))


if __name__ == "__main__":
    unittest.main()
