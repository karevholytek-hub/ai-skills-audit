import copy
import hashlib
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from skill_runtime import make_plan, audit


class RuntimeTests(unittest.TestCase):
    def plan(self, **kw):
        return make_plan("реалистичное фото товара", explicit=["realism"], **kw)

    def test_dependencies_and_release(self):
        p = self.plan(op="create")
        ids = [s["id"] for s in p["skills"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertLess(ids.index("photorealism-qa"), ids.index("realism"))
        self.assertIn("release-evidence-gate", ids)
        self.assertEqual(p["status"], "CAPABILITY_UNKNOWN")

    def test_lexical_realism(self):
        p = make_plan("фотореализм людей")
        self.assertIn("realism", [s["id"] for s in p["skills"]])

    def test_fallback(self):
        p = self.plan(op="create", inventory={
            "native-image": {"status":"unavailable","evidence":"host test"},
            "comfyui": {"status":"available","evidence":"host test"},
            "native-vision": {"status":"available","evidence":"host test"}})
        self.assertEqual(p["status"], "PLAN_REVIEW_REQUIRED")
        self.assertEqual(next(c for c in p["capabilities"] if c["capability"] == "image_generate")["selected"], "comfyui")

    def test_no_fake_availability(self):
        with self.assertRaises(ValueError):
            self.plan(inventory={"comfyui":{"status":"available"}})

    def test_invalid_id(self):
        with self.assertRaises(ValueError):
            make_plan("test", explicit=["../outside"])

    def test_dependency_cannot_be_omitted(self):
        with self.assertRaises(ValueError):
            self.plan(omit=["photorealism-qa"])

    def test_budget_no_truncation(self):
        p = self.plan(max_bytes=10, include_text=True)
        self.assertEqual(p["status"], "BUDGET_BLOCKED")
        self.assertTrue(all("text" not in s for s in p["skills"]))

    def test_full_text_digest(self):
        p = self.plan(include_text=True)
        self.assertTrue(all(hashlib.sha256(s["text"].encode()).hexdigest()==s["sha256"] for s in p["skills"]))

    def test_empty_match(self):
        self.assertEqual(make_plan("zzzxqqvv")["status"], "NO_MATCH")

    def test_captured_task_not_in_plan(self):
        self.assertNotIn("private-unique-task", str(make_plan("private-unique-task", explicit=["realism"])))

    def test_audit_missing(self):
        p = self.plan(op="create")
        self.assertEqual(audit(p, {"plan_sha256":p["plan_sha256"]})["status"], "REVIEW_REQUIRED")

    def test_audit_complete_not_pass(self):
        p = self.plan(op="create", inventory={
            "native-image": {"status":"available","evidence":"fixture"},
            "native-vision": {"status":"available","evidence":"fixture"}})
        artifact = "a"*64
        l = {"plan_sha256":p["plan_sha256"],"artifact_sha256":artifact,
             "skills":[{"id":s["id"],"sha256":s["sha256"],"applied":True} for s in p["skills"]],
             "tools":[{"id":"native-image","used":True,"evidence":"fixture"},{"id":"native-vision","used":True,"evidence":"fixture"}],
             "checks":[{"id":k,"status":"PASS","artifact_sha256":artifact,"evidence":"fixture"}
                       for k in ("photorealism-qa","visual-acceptance-gate","release-evidence-gate")]}
        self.assertEqual(audit(p,l)["status"], "ATTESTATIONS_COMPLETE")
        l["checks"][0]["artifact_sha256"] = "b"*64
        self.assertEqual(audit(p,l)["status"], "REVIEW_REQUIRED")
        l["checks"][0]["artifact_sha256"] = artifact
        l["checks"][0]["status"] = "UNKNOWN"
        self.assertEqual(audit(p,l)["status"], "REVIEW_REQUIRED")

    def test_modified_plan(self):
        p = self.plan()
        p["status"] = "FAKE"
        with self.assertRaises(ValueError):
            audit(p, {"plan_sha256":p["plan_sha256"]})

    def test_workflow_profiles(self):
        cases = [
            ("сделай расчет и КП для клиента", (), ("cn", "kp-pptx-build", "office-render-qa"), ("spreadsheet_edit", "pptx_edit", "office_render")),
            ("сделай HTML-ячейку с двумя кантователями", (), ("html-robocell-first-pass", "html3d-concept-qa", "visual-acceptance-gate"), ("browser_test",)),
            ("сделай карточку товара", ("product-card-infographic", "realism"), ("photorealism-qa", "visual-acceptance-gate"), ("image_generate", "image_inspect")),
            ("создай VCMX", ("kuka-sim-native-cell",), ("kuka-sim-native-cell",), ("kuka_sim_validate",)),
        ]
        for query, explicit, expected_skills, expected_caps in cases:
            with self.subTest(query=query):
                p = make_plan(query, op="create", explicit=explicit)
                ids = {x["id"] for x in p["skills"]}
                self.assertTrue(set(expected_skills).issubset(ids), ids)
                self.assertIn("release-evidence-gate", ids)
                caps = {c["capability"] for c in p["capabilities"] if c["critical"]}
                self.assertTrue(set(expected_caps).issubset(caps), caps)
                self.assertEqual(p["status"], "CAPABILITY_UNKNOWN")

    def test_crm_draft_vs_action(self):
        draft = make_plan("комментарий CRM", op="create", explicit=["bitrix-crm-comments"])
        self.assertFalse(next(c for c in draft["capabilities"] if c["capability"] == "crm_access")["critical"])
        act = make_plan("найди сделку в Битрикс", op="review", explicit=["bitrix-crm-comments"],
                        require_capabilities=["crm_access"])
        self.assertEqual(act["status"], "CAPABILITY_UNKNOWN")
        self.assertTrue(next(c for c in act["capabilities"] if c["capability"] == "crm_access")["critical"])

    def test_local_inference_required(self):
        p = make_plan("тестирование локальной модели", op="review", explicit=["local-model-evaluation"],
                      require_capabilities=["local_inference"])
        self.assertEqual(p["status"], "CAPABILITY_UNKNOWN")
        self.assertTrue(next(c for c in p["capabilities"] if c["capability"] == "local_inference")["critical"])
        with self.assertRaises(ValueError):
            make_plan("test", require_capabilities=["fake-capability"])

    def test_html_gate_cannot_be_omitted(self):
        with self.assertRaises(ValueError):
            make_plan("HTML-ячейка", op="create", explicit=["html-robocell-first-pass"], omit=["html3d-concept-qa"])

    def test_unavailable_tool_not_equal_unknown(self):
        p = self.plan(op="create", inventory={
            "native-image": {"status":"unavailable","evidence":"fixture"},
            "comfyui": {"status":"unavailable","evidence":"fixture"}})
        cap = next(c for c in p["capabilities"] if c["capability"] == "image_generate")
        self.assertEqual(cap["status"], "UNAVAILABLE")
        self.assertEqual(p["status"], "CAPABILITY_UNKNOWN")

    def test_unverified_plan_not_complete_even_with_claimed_ledger(self):
        p = self.plan(op="create")
        artifact = "a"*64
        l = {"plan_sha256":p["plan_sha256"],"artifact_sha256":artifact,
             "skills":[{"id":s["id"],"sha256":s["sha256"],"applied":True} for s in p["skills"]],
             "tools":[{"id":"native-image","used":True,"evidence":"fixture"},{"id":"native-vision","used":True,"evidence":"fixture"}],
             "checks":[{"id":k,"status":"PASS","artifact_sha256":artifact,"evidence":"fixture"}
                       for k in ("photorealism-qa","visual-acceptance-gate","release-evidence-gate")]}
        self.assertEqual(audit(p,l)["status"], "REVIEW_REQUIRED")


if __name__ == "__main__":
    unittest.main()
