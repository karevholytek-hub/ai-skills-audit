import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_spec_gate import validate


def fixture():
    return {"spec_version": "s1", "artifact_version": "a1", "blockers": [],
            "requirements": [{"id": "R1", "required": True, "basis": "confirmed",
                              "statement": "Preserve ID", "source": "fixture",
                              "criterion": "ID unchanged",
                              "evidence": {"status": "PASS", "reference": "test:1",
                                           "spec_version": "s1", "artifact_version": "a1"}}]}


class SpecGateTests(unittest.TestCase):
    def test_pass(self):
        for stage in ("spec", "release"):
            self.assertEqual(validate(fixture(), stage), [])

    def test_before_execution(self):
        data = fixture()
        del data["requirements"][0]["evidence"]
        self.assertFalse(validate(data, "spec"))
        self.assertTrue(validate(data, "release"))

    def test_bad_evidence(self):
        for key, value in (("status", "UNKNOWN"), ("artifact_version", "a0"),
                           ("spec_version", "s0"), ("reference", "")):
            data = fixture()
            data["requirements"][0]["evidence"][key] = value
            self.assertTrue(validate(data, "release"), key)

    def test_blocker(self):
        data = fixture()
        data["blockers"] = ["missing permission"]
        self.assertTrue(validate(data, "spec"))

    def test_duplicate(self):
        data = fixture()
        data["requirements"].append(copy.deepcopy(data["requirements"][0]))
        self.assertTrue(validate(data, "spec"))

    def test_missing_inputs(self):
        for key in ("source", "criterion", "statement", "basis", "required"):
            data = fixture()
            del data["requirements"][0][key]
            self.assertTrue(validate(data, "spec"), key)

    def test_no_mandatory(self):
        data = fixture()
        data["requirements"][0]["required"] = False
        self.assertTrue(validate(data, "spec"))

    def test_unknown_basis(self):
        data = fixture()
        data["requirements"][0]["basis"] = "assumption"
        self.assertTrue(validate(data, "spec"))

    def test_bad_document(self):
        for data in (None, [], {}, {"requirements": [None]}):
            self.assertTrue(validate(data, "spec"))
