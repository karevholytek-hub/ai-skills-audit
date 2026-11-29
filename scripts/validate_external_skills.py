#!/usr/bin/env python3
"""Offline validation for external skill inventory: discovery != approval."""
from __future__ import annotations

import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = ROOT / "knowledge" / "external-skills"
SOURCE_FILES = [
    "core-discovered.json",
    "engineering-web-video-discovered.json",
    "microsoft-discovered.json",
    "creative-business-discovered.json",
]
PRIORITIES = {"P0", "P1", "P2"}
issues: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        issues.append(message)


def load(path: pathlib.Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run() -> tuple[int, int]:
    index = {}
    source_meta = {}
    for filename in SOURCE_FILES:
        data = load(BASE / "sources" / filename)
        check(data.get("status") == "DISCOVERY_ONLY", f"{filename}: must be discovery only")
        check(data.get("schema_version") == "1.0", f"{filename}: unsupported schema")
        for src in data.get("sources", []):
            repo = src.get("repository", "")
            check(bool(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo)), f"bad repository: {repo}")
            check(bool(re.fullmatch(r"[0-9a-f]{40}", src.get("tree_sha", ""))), f"bad tree sha: {repo}")
            check(repo not in source_meta, f"duplicate source: {repo}")
            source_meta[repo] = src
        for item in data.get("items", []):
            repo, path = item.get("source", ""), item.get("path", "")
            check(repo in source_meta, f"unregistered source: {repo}")
            check(path.endswith("/SKILL.md"), f"non-skill path: {repo}/{path}")
            check(not any(p in {"..", "."} for p in path.split("/")), f"unsafe path: {path}")
            check(bool(re.fullmatch(r"[A-Za-z0-9_./-]+", path)), f"bad characters in path: {path}")
            key = (repo, path)
            check(key not in index, f"duplicate source-path: {key}")
            index[key] = item
            branch = source_meta[repo]["branch"]
            expected = f"https://github.com/{repo}/blob/{branch}/{path}"
            check(item.get("url") == expected, f"wrong URL: {key}")
            check(item.get("audit_state") == "discovered", f"unsupported discovered state: {key}")
    shortlist = load(BASE / "priority-shortlist.json")
    records = shortlist.get("items", [])
    check(shortlist.get("count") == len(records), "shortlist count mismatch")
    check(shortlist.get("schema_version") == "1.0", "shortlist schema mismatch")
    ids = set()
    for record in records:
        sid, repo, path = record.get("id"), record.get("source"), record.get("upstream_path")
        check(sid not in ids, f"duplicate ID: {sid}")
        ids.add(sid)
        check((repo, path) in index, f"shortlist does not match verified source tree: {repo}/{path}")
        if (repo, path) in index:
            check(record.get("upstream_url") == index[(repo, path)]["url"], f"URL changed: {sid}")
        check(record.get("source_tree_sha") == source_meta.get(repo, {}).get("tree_sha"), f"tree sha mismatch: {sid}")
        check(record.get("priority") in PRIORITIES, f"bad priority: {sid}")
        check(record.get("selection_status") == "candidate_for_review", f"not a candidate: {sid}")
        check(record.get("runtime_status") == "not_installed", f"unverified runtime status: {sid}")
        check(record.get("risk_review") == "pending", f"risk not independently verified: {sid}")
        check(record.get("license_review") == "pending", f"license not independently verified: {sid}")
    check(len(index) > 1000, "Unexpectedly small source inventory")
    check(len(source_meta) >= 15, "Missing expected source repositories")
    check(len(records) >= 100, "Unexpectedly small shortlist")
    return len(index), len(records)


if __name__ == "__main__":
    try:
        total, selected = run()
    except (OSError, ValueError, TypeError, KeyError) as exc:
        issues.append(f"validation failed: {exc}")
        total = selected = 0
    for issue in issues:
        print("FAIL:", issue)
    print(f"External skill catalog: {total} discovered, {selected} shortlisted, {len(issues)} error(s)")
    sys.exit(bool(issues))
