import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from route_skills import select


class SecurityRoutingTests(unittest.TestCase):
    def test_audit_routes_to_project_security(self):
        for query in ("аудит безопасности проекта", "vulnerability scanner", "безопасность MCP", "prompt injection"):
            with self.subTest(query=query):
                order = select(query)["load_in_order"]
                self.assertIn("project-security-audit", order)
                self.assertLess(order.index("external-skill-threat-review"), order.index("project-security-audit"))

    def test_release_requires_security_review(self):
        reg = json.loads((ROOT / "docs" / "skill-registry.json").read_text(encoding="utf-8"))
        release = next(s for s in reg["skills"] if s["id"] == "software-release-acceptance")
        self.assertIn("project-security-audit", release["requires"])
        self.assertIn("project-security-audit", select("Windows приложение", registry=reg)["load_in_order"])

    def test_narrow_skill_review_does_not_expand_to_full_audit(self):
        self.assertNotIn("project-security-audit", select("проверить скилл")["load_in_order"])

    def test_unrelated_request_does_not_trigger_security(self):
        self.assertNotIn("project-security-audit", select("КП в PPTX")["load_in_order"])


if __name__ == "__main__":
    unittest.main()
