#!/usr/bin/env python3
"""Offline metadata and repository consistency check. No third-party modules."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "docs" / "skill-registry.json"
PAT = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REQUIRED = {"id", "path", "topic", "triggers", "requires", "status", "origin"}
issues = []


def bad(msg):
    issues.append(msg)


def check():
    data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    ids = {}
    paths = set()
    for i, item in enumerate(data["skills"]):
        missing = REQUIRED - item.keys()
        if missing:
            bad(f"skill[{i}]: missing {sorted(missing)}")
            continue
        name, path = item["id"], item["path"]
        if not PAT.fullmatch(name):
            bad(f"invalid id: {name}")
        if name in ids:
            bad(f"duplicate id: {name}")
        ids[name] = item
        if path in paths:
            bad(f"duplicate path: {path}")
        paths.add(path)
        if not path.startswith(("skills/", ".agents/skills/")) or ".." in pathlib.PurePosixPath(path).parts:
            bad(f"unsafe skill path: {path}")
            continue
        full = ROOT / path
        if not full.is_file():
            bad(f"missing skill file: {path}")
            continue
        content = full.read_text(encoding="utf-8")
        if not content.startswith("---\n") or f"name: {item.get('declared_name', name)}" not in content.split("---", 2)[1]:
            bad(f"missing or mismatched YAML frontmatter: {path}")
        if len(content) < 120:
            bad(f"too short skill: {path}")
        if item["status"] not in {"active", "candidate", "deprecated"}:
            bad(f"unknown status: {name}")
        if not isinstance(item["triggers"], list) or not item["triggers"]:
            bad(f"no triggers: {name}")
        if not isinstance(item["requires"], list):
            bad(f"requires is not list: {name}")
    for name, item in ids.items():
        for req in item.get("requires", []):
            if req not in ids:
                bad(f"unresolved dependency: {name} -> {req}")
            if req == name:
                bad(f"self-dependency: {name}")
    visiting, visited = set(), set()

    def walk(name):
        if name in visiting:
            bad(f"dependency cycle at {name}")
            return
        if name in visited:
            return
        visiting.add(name)
        for dep in ids[name].get("requires", []):
            if dep in ids and dep not in visited:
                walk(dep)
        visiting.remove(name)
        visited.add(name)

    for name in ids:
        walk(name)
    for path in ["docs/START-HERE.md", "docs/knowledge-governance.md", "AGENTS.md"]:
        if not (ROOT / path).is_file():
            bad(f"missing entry document: {path}")
    # Lightweight prevention of accidental tokens in new registry:
    raw = REGISTRY.read_text(encoding="utf-8")
    for pattern in [r"ghp_[A-Za-z0-9]{30,}", r"github_pat_[A-Za-z0-9_]{30,}", r"sk-[A-Za-z0-9]{28,}"]:
        if re.search(pattern, raw):
            bad("possible credential in skill registry")
    return len(ids)

if __name__ == "__main__":
    try:
        count = check()
    except (OSError, ValueError, KeyError, TypeError) as ex:
        bad(f"validator error: {ex}")
        count = 0
    for issue in issues:
        print("FAIL:", issue)
    print(f"Knowledge registry: {count} skills, {len(issues)} error(s)")
    sys.exit(1 if issues else 0)
