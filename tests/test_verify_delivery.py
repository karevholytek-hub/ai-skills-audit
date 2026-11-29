"""Regression checks for local artefact verification."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_delivery.py"


class TestVerifyDelivery(unittest.TestCase):
    def run_check(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def test_existing_nonempty_file_passes(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "result.txt"
            file.write_text("checked", encoding="utf8")
            p = self.run_check(file)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("PASS", p.stdout)
            self.assertIn("sha256=", p.stdout)

    def test_missing_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = self.run_check(Path(tmp) / "missing.zip")
            self.assertEqual(p.returncode, 1)
            self.assertIn("FAIL", p.stdout)

    def test_empty_file_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "empty.pdf"
            file.touch()
            p = self.run_check(file)
            self.assertEqual(p.returncode, 1)
            self.assertIn("size 0", p.stdout)

    def test_mixed_batch_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.txt"
            good.write_bytes(b"content")
            bad = Path(tmp) / "bad.txt"
            p = self.run_check(good, bad)
            self.assertEqual(p.returncode, 1)
            self.assertIn("PASS", p.stdout)
            self.assertIn("FAIL", p.stdout)


if __name__ == "__main__":
    unittest.main()
