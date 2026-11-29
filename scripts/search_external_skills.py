#!/usr/bin/env python3
"""Rank external skill *candidates*; do not install or execute third-party code."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "knowledge" / "external-skills" / "priority-shortlist.json"
ALIASES = {
    "cad": ("cad",), "step": ("cad",), "stp": ("cad",), "компас": ("cad",),
    "чертеж": ("cad",), "модел": ("cad",), "чпу": ("cad",),
    "робот": ("cad",), "сварк": ("cad",),
    "сайт": ("web-ux", "web-creative", "web"), "верст": ("web-ux", "web-creative"),
    "анимац": ("web-creative", "video"), "мобил": ("web-ux", "software"),
    "морск": ("web-creative",), "подвод": ("web-creative",), "вода": ("web-creative",),
    "интерфейс": ("web-ux", "software"), "ux": ("web-ux",),
    "картин": ("visual-docs",), "дизайн": ("visual-docs", "design-index", "web-creative"),
    "плакат": ("visual-docs", "design-index"), "ювелир": ("visual-docs", "cad"),
    "презентац": ("visual-docs",), "pptx": ("visual-docs",),
    "pdf": ("software", "visual-docs"), "windows": ("software",),
    "программ": ("software", "software-qa"), "exe": ("software",),
    "ошибк": ("software-qa", "process-qa"), "провер": ("software-qa", "process-qa"),
    "тест": ("software-qa", "process-qa"),
    "звонок": ("software", "b2b-docs"), "расшифр": ("software", "visual-docs"),
    "продаж": ("b2b-docs",), "поставщик": ("b2b-docs",), "клиент": ("b2b-docs",),
    "crm": ("b2b-docs",), "кп": ("b2b-docs",), "фриланс": ("b2b-docs",),
    "видео": ("video",), "flow": ("video",), "монтаж": ("video",),
    "платеж": ("monetization",), "stripe": ("monetization",),
}
EXACT = {
    "cad-file-interop": ("step", "stp", "компас", "конверт", "формат"),
    "winui-app": ("windows", "exe", "приложен", "программ"),
    "web-design-guidelines": ("сайт", "вёрст", "верст", "адаптив", "юзабилити"),
    "3d-underwater-god-rays": ("подвод", "морск", "луч", "блик", "вода"),
    "3d-ultra-realistic-water": ("вода", "море", "морск", "волна"),
    "optimize-web-animations": ("мобил", "тормоз", "анимац", "fps"),
    "b2b-outreach-suite": ("поставщик", "продаж", "письмо", "клиент", "кп"),
    "skill-scanner": ("скилл", "навык", "безопас", "внешн"),
    "verification-before-completion": ("провер", "тест", "прием", "готов"),
}
WEIGHTS = {"P0": 3, "P1": 2, "P2": 1}


def route(query: str, top: int = 6) -> list[dict]:
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    q = query.casefold()
    tokens = set(re.findall(r"[a-zа-яё0-9-]{2,}", q))
    domains = set()
    for alias, mapped in ALIASES.items():
        if alias in q:
            domains.update(mapped)
    ranked = []
    for item in catalog["items"]:
        name = item["id"].split("__")[-1]
        text = (name + " " + item["upstream_path"] + " " + item["purpose"]).casefold()
        points = 0
        if item["domain"] in domains:
            points += 5
        if any(t in text for t in tokens):
            points += 3 * sum(1 for t in tokens if t in text)
        if any(word in q for word in EXACT.get(name, ())):
            points += 9
        if points <= 0:
            continue
        score = points + WEIGHTS[item["priority"]]
        ranked.append((score, item))
    ranked.sort(key=lambda x: (-x[0], x[1]["source"], x[1]["upstream_path"]))
    return [
        {"score": score, "skill": it["id"], "priority": it["priority"],
         "domain": it["domain"], "url": it["upstream_url"],
         "status": "CANDIDATE_NOT_INSTALLED",
         "next": "Review full source + dependencies + license + security + isolated test"}
        for score, it in ranked[:max(1, min(top, 20))]
    ]


def self_test() -> None:
    examples = [
        ("Конвертация STEP КОМПАС", "cad"),
        ("Морской сайт с подводными бликами", "web-creative"),
        ("Windows EXE программа", "software"),
        ("Продажи B2B и письмо поставщику", "b2b-docs"),
    ]
    for q, expected in examples:
        result = route(q, 12)
        if not any(s["domain"] == expected for s in result):
            raise AssertionError(f"no matching {expected} for: {q}")
        if any(s["status"] != "CANDIDATE_NOT_INSTALLED" for s in result):
            raise AssertionError("unsafe activation state")
    print("External skill router self-test: 4 examples passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", help="description of task")
    parser.add_argument("--top", type=int, default=6)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    elif args.query:
        print(json.dumps(route(args.query, args.top), indent=2, ensure_ascii=False))
    else:
        parser.print_help()
