#!/usr/bin/env python3
"""Search the dormant skill vault metadata without reading or executing third-party text."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "knowledge" / "skill-vault" / "manifest.json"
ALIASES = {
    "cad": {"cad", "cad-engineering", "3d-vfx"}, "чертеж": {"cad","cad-engineering"},
    "solid": {"cad","cad-engineering"}, "step": {"cad","cad-engineering"},
    "чертёж": {"cad","cad-engineering"}, "компас": {"cad","cad-engineering"},
    "оснастк": {"cad","cad-engineering"}, "робот": {"cad","cad-engineering"},
    "сварк": {"cad","cad-engineering"}, "фрез": {"cad","cad-engineering"},
    "сайт": {"web-motion","visual-documents","design-media"},
    "анимац": {"web-motion","3d-vfx","workflows"},
    "3d": {"3d-vfx","cad","cad-engineering"},
    "море": {"3d-vfx","web-motion"}, "вода": {"3d-vfx"},
    "дизайн": {"visual-documents","design-media","illustration-style","marketing"},
    "иллюстрац": {"illustration-style"}, "логотип": {"design-media","marketing"},
    "бренд": {"marketing","visual-documents"}, "вёрст": {"visual-documents","web-motion"},
    "презентац": {"visual-documents","marketing","business-ops"},
    "pptx": {"visual-documents"}, "docx": {"visual-documents"},
    "xlsx": {"visual-documents","finance"}, "pdf": {"visual-documents","business-ops"},
    "видео": {"design-media","workflows","web-motion"}, "монтаж": {"design-media"},
    "письмо": {"sales-ops","business-ops","marketing"}, "продаж": {"sales-ops","marketing"},
    "клиент": {"sales-ops","business-ops"}, "переговор": {"sales-ops","business-ops"},
    "договор": {"legal"}, "юрист": {"legal"}, "контракт": {"legal"},
    "бюджет": {"finance"}, "финанс": {"finance","markets"},
    "roi": {"finance","markets"}, "инвест": {"finance","markets"},
    "рынок": {"markets","marketing"},
    "производств": {"inspection","cad-engineering","business-ops"},
    "качество": {"inspection","quality-dev","agent-governance"},
    "провер": {"quality-dev","inspection","agent-governance"},
    "тест": {"quality-dev","agent-governance"},
    "безопасн": {"quality-dev","compliance","agent-governance"},
    "облако": {"cloud-integration"}, "azure": {"cloud-integration"},
    "stripe": {"payments"}, "оплата": {"payments","finance"},
    "автоматизац": {"cloud-integration","workflows","agent-governance"},
    "исследован": {"markets","business-ops","agent-governance"},
}
TOPICAL_HINTS = {
    "резьба": {"threads-and-fasteners"}, "радиус": {"geometry-math"},
    "посадк": {"fits-and-clearances"}, "fem": {"fem-workflow"},
    "допуск": {"tolerance-gdt-review","tolerance-check"},
    "свар": {"quality-inspection","cad-engineering"},
    "недвижимост": {"virtual-tour"}, "ray": {"3d-sky-rays"},
    "морск": {"3d-ultra-realistic-water"}, "слайд": {"pptx","campaign-deck-builder"},
    "уязвим": {"gha-security-review","security-review"},
    "лид": {"pipeline-prioritizer"}, "конкурент": {"competitive-battlecard-builder"},
    "маркетплейс": {"attribute-normalize","claim-check","completeness-score"},
    "голос": {"azure-ai-voicelive-py"}, "транскрип": {"azure-ai-transcription-py"},
}


def search(query: str, top: int = 8, include_variants: bool = False) -> list[dict]:
    doc = json.loads(INDEX.read_text(encoding="utf-8"))
    q = query.casefold()
    tokens = set(re.findall(r"[a-zа-яё0-9]+", q))
    domains = set()
    hints = set()
    for word, mapped in ALIASES.items():
        if word in q:
            domains |= mapped
    for word, mapped in TOPICAL_HINTS.items():
        if word in q:
            hints |= mapped
    ranked = []
    for item in doc["skills"]:
        cap = item["canonical_capability"]
        category = item["category"]
        score = (7 if category in domains else 0) + (6 if cap in hints else 0)
        score += 2 * sum(t in cap or t in category for t in tokens)
        if score > 0:
            ranked.append((score, item))
    ranked.sort(key=lambda pair: (-pair[0], pair[1]["canonical_capability"]))
    out, restricted = [], set()
    for score, item in ranked:
        grp = item.get("exclusive_group")
        if grp and grp in restricted and not include_variants:
            continue
        if grp:
            restricted.add(grp)
        out.append({
            "capability": item["canonical_capability"],
            "category": item["category"],
            "match_score": score,
            "snapshot_path": item["snapshot_path"],
            "source_url": item["source_url"],
            "license": item["license"],
            "status": "QUARANTINED_NOT_ACTIVE",
            "warning": "Read-only candidate. Review full dependencies, permissions, license and execution risks before use."
        })
        if len(out) >= min(max(top, 1), 30):
            break
    return out


def tests():
    cases = [
        ("CAD чертёж", "cad"),
        ("море вода и WebGL", "3d-vfx"),
        ("договор и обязательства", "legal"),
        ("бюджет финансы", "finance"),
        ("pipeline продажа", "sales-ops"),
        ("голос транскрипция azure", "cloud-integration"),
    ]
    for query, category in cases:
        results = search(query, top=15)
        assert any(x["category"] == category for x in results), f"{query}: missing {category}"
        assert all(x["status"] == "QUARANTINED_NOT_ACTIVE" for x in results)
    variants = search("иллюстрация дизайн", top=30)
    styles = [x for x in variants if x["category"] == "illustration-style"]
    assert len(styles) <= 1, "mutually exclusive illustration styles were suggested together"
    print("Skill vault search: 7 checks OK (no execution)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="?", help="Описание новой задачи по-русски")
    parser.add_argument("--top", type=int, default=8)
    parser.add_argument("--include-variants", action="store_true")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        tests()
    elif args.query:
        print(json.dumps(search(args.query, args.top, args.include_variants), ensure_ascii=False, indent=2))
    else:
        parser.print_help()
