"""Unit tests for gate semantics, not proof of image quality or a real image service."""
import importlib.util
import sys
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "marketplace-cover-qa" / "run_batch.py"
spec = importlib.util.spec_from_file_location("marketplace_cover_runner", SCRIPT)
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
spec.loader.exec_module(mod)

class MarketplaceQA(unittest.TestCase):
    def test_unverified_score_never_accepted(self):
        self.assertFalse(mod.independent_pass({
            "score": 100, "hard_gates_passed": True, "failures": []
        }))

    def test_must_observe_the_real_image(self):
        qa = {key: True for key in mod.GATES}
        qa.update({
            "failures": [], "manual_review_required": False,
            "visual_evidence": [
                "Product is actually visible and dominates the scene",
                "Legibility checked on a 320 px miniature image",
                "Shadows and geometry checked against source object",
            ]
        })
        self.assertTrue(mod.independent_pass(qa))
        qa["visual_observed"] = False
        self.assertFalse(mod.independent_pass(qa))
        qa["visual_observed"] = True
        qa["manual_review_required"] = True
        self.assertFalse(mod.independent_pass(qa))

    def test_visual_evidence_required(self):
        qa = {key: True for key in mod.GATES}
        qa.update({"failures": [], "manual_review_required": False, "visual_evidence": ["PASS"]})
        self.assertFalse(mod.independent_pass(qa))

if __name__ == "__main__":
    unittest.main()
