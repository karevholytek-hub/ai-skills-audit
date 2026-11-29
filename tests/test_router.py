"""Behavioral smoke tests for the conservative router."""
import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("router", ROOT / "scripts" / "route_skills.py")
router = importlib.util.module_from_spec(spec)
spec.loader.exec_module(router)


class RouterTests(unittest.TestCase):
    def ids(self, q):
        return [x["id"] for x in router.select(q)["selected"]]

    def test_native_kuka_not_html(self):
        self.assertEqual(self.ids("KUKA Sim Pro eCatalog позиционер KUKA")[0], "kuka-sim-native-cell")

    def test_contract(self):
        self.assertEqual(self.ids("Проверь договор и НДС, УПД, график оплаты")[0], "contract-payment-audit")

    def test_cad(self):
        self.assertIn("cad-format-fidelity", self.ids("Нужна конвертация CAD и STEP"))

    def test_design_single_item_not_generic_wow(self):
        result = router.select("Нужен дизайн визитки для портфолио")
        self.assertIn("design-portfolio-selection", [x["id"] for x in result["selected"]])
        self.assertNotIn("wow-art-direction-gate", result["load_in_order"])

    def test_flow_external(self):
        result = router.select("Промпт для Google Flow мультишот")
        self.assertIn("flow-pixar-prompt-kb", result["external_repositories"])

    def test_freelance_external(self):
        self.assertIn("freelance-profile", router.select("Анкета на FL.ru")["external_repositories"])

    def test_research_does_not_invent_skill(self):
        self.assertEqual(router.select("непонятный запрос зоозоозоо")["selected"], [])

    def test_dependencies_exist_and_ordered(self):
        result = router.select("Договор и НДС")
        ids = result["load_in_order"]
        self.assertIn("engineering-calculation-review", ids)
        self.assertLess(ids.index("engineering-calculation-review"), ids.index("contract-payment-audit"))

    def test_real_work_requests(self):
        cases = [
          [
            "сделай расчет и КП для клиента",
            [
              "cn",
              "kp-pptx-build"
            ]
          ],
          [
            "пересчитай стоимость ограждения и логистики",
            [
              "cn"
            ]
          ],
          [
            "сделай еще 15 картинок товара без коллажей",
            [
              "product-card-infographic"
            ]
          ],
          [
            "сделай карточку товара 1 страницу",
            [
              "product-card-infographic"
            ]
          ],
          [
            "сделай HTML-ячейку с двумя кантователями",
            [
              "html-robocell-first-pass",
              "html-robocell-layout"
            ]
          ],
          [
            "рассчитай производительность сварочного комплекса",
            [
              "engineering-calculation-review"
            ]
          ],
          [
            "найди сделку в Битрикс и прикрепи файлы",
            [
              "bitrix-crm-comments"
            ]
          ],
          [
            "переделай EXE просмотрщик STEP",
            [
              "windows-winui-validation"
            ]
          ],
          [
            "сделай расчет в Excel",
            [
              "cn",
              "engineering-calculation-review"
            ]
          ],
          [
            "сделай КП на ручную лазерную сварку",
            [
              "kp-pptx-build"
            ]
          ],
          [
            "сделай дизайн сайта портфолио",
            [
              "responsive-animation-acceptance"
            ]
          ],
          [
            "проверь навыки",
            [
              "external-skill-discovery"
            ]
          ]
        ]
        for query, expected in cases:
            with self.subTest(query=query):
                self.assertTrue(set(expected).issubset(self.ids(query)), self.ids(query))

    def test_local_agent_and_crm(self):
        ids = self.ids("установи локального агента для Битрикс")
        self.assertIn("local-agent-runtime", ids)
        self.assertIn("bitrix-crm-comments", ids)

    def test_unrelated_abbreviations(self):
        self.assertNotIn("software-release-acceptance", self.ids("exercise"))
        self.assertNotIn("bitrix-crm-comments", self.ids("acrmx"))

    def test_hyphen_variants(self):
        for hyphen in ("-", "–", "‑", " "):
            with self.subTest(hyphen=hyphen):
                self.assertIn("html-robocell-first-pass", self.ids("HTML" + hyphen + "ячейка"))


if __name__ == "__main__":
    unittest.main()
