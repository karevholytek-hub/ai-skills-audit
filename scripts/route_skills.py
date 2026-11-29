#!/usr/bin/env python3
"""Conservative keyword suggestions, not automatic skill execution."""
import argparse
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "docs" / "skill-registry.json"
EXTERNAL = {
    "flow-pixar-prompt-kb": ("google flow", "мультишот", "omni", "pixar", "генерация видео"),
    "animation-video-architecture": ("цифровой двойник", "html ячейка", "анимация ячейки"),
    "freelance-profile": ("фриланс", "fl.ru", "freelance.ru", "kwork", "profi.ru", "профи.ру", "анкета фриланс"),
    "portfolio": ("сайт портфолио", "github pages портфолио"),
}


def norm(txt):
    txt = txt.casefold().replace("ё", "е")
    # Treat a hyphen or dash between words like a space, including HTML-ячейка.
    txt = re.sub(r"(?<=\w)[\-‐‑‒–—−](?=\w)", " ", txt)
    return re.sub(r"\s+", " ", txt).strip()


def matches(trigger, query):
    t = norm(trigger)
    # Preserve intentional Russian stems in the registry, but avoid matching
    # short uppercase abbreviations inside unrelated words (EXE, CRM, КП).
    if trigger.isupper() and len(t) <= 4 and t.isalnum():
        return re.search(r"(?<!\w)" + re.escape(t) + r"(?!\w)", query) is not None
    return t in query


def select(text, limit=3, registry=None):
    data = registry or json.loads(REGISTRY.read_text(encoding="utf-8"))
    query = norm(text)
    ranked = []
    for entry in data["skills"]:
        if entry["status"] != "active":
            continue
        hits = [t for t in entry["triggers"] if matches(t, query)]
        if not hits:
            continue
        # Longer matched phrases are more specific; no semantic confidence claim.
        score = sum(max(1, len(norm(t)) - 2) for t in hits)
        ranked.append((score, entry["id"], hits))
    ranked.sort(key=lambda x: (-x[0], x[1]))
    chosen = ranked[:limit]
    ids = {s["id"]: s for s in data["skills"]}
    expanded, visiting = [], set()

    def add(key):
        if key in expanded or key in visiting or key not in ids:
            return
        visiting.add(key)
        for dep in ids[key]["requires"]:
            add(dep)
        visiting.remove(key)
        expanded.append(key)

    for _, name, _ in chosen:
        add(name)
    externals = [k for k, phrases in EXTERNAL.items() if any(matches(s, query) for s in phrases)]
    return {
        "selected": [{"id": name, "matched_triggers": hits, "score": score} for score, name, hits in chosen],
        "load_in_order": expanded,
        "external_repositories": externals,
        "review_required": True,
        "note": "Лексическая подсказка, не подтверждение пригодности. Перед применением прочитать полный SKILL.md и проверить доступность инструментов."
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("query", help="текст задачи")
    p.add_argument("--limit", type=int, default=3)
    args = p.parse_args()
    if args.limit < 1 or args.limit > 10:
        p.error("--limit должен быть от 1 до 10")
    print(json.dumps(select(args.query, args.limit), ensure_ascii=False, indent=2))
