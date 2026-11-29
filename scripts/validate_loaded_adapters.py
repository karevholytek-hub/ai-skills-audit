#!/usr/bin/env python3
"""Offline acceptance of original local SKILL.md adapters, without executing upstream code."""
from __future__ import annotations
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
AUDIT = ROOT / "knowledge/external-skills/loaded-adapters.json"
REGISTRY = ROOT / "docs/skill-registry.json"
SHORTLIST = ROOT / "knowledge/external-skills/priority-shortlist.json"
REQUIRED_SECTIONS = (
    "## Применимость",
    "## Не применять / ограничения",
    "## Процедура",
    "## Контроль и критерий завершения",
    "## Происхождение",
)
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


def validate():
    audit = json.loads(AUDIT.read_text(encoding="utf-8"))
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    external = json.loads(SHORTLIST.read_text(encoding="utf-8"))
    local_map = {s["id"]: s for s in registry["skills"]}
    external_keys = {(s["source"], s["upstream_path"]) for s in external["items"]}
    records = audit.get("adapters", [])
    check(audit.get("count") == len(records), "count mismatch")
    check(audit.get("schema_version") == "1.0", "schema version mismatch")
    seen = set()
    for rec in records:
        name = rec.get("id", "")
        check(name not in seen, f"duplicate: {name}")
        seen.add(name)
        path = rec.get("local_path", "")
        check(path == f"skills/{name}/SKILL.md", f"wrong path for {name}")
        target = ROOT / path
        check(target.exists() and target.is_file(), f"missing skill file: {path}")
        entry = local_map.get(name, {})
        check(entry.get("path") == path and entry.get("status") == "active", f"registry missing active adapter {name}")
        check((rec.get("upstream_repository"), rec.get("upstream_path")) in external_keys, f"upstream not in reviewed shortlist {name}")
        check(re.fullmatch(r"[0-9a-f]{40}", rec.get("upstream_blob_sha", "")) is not None, f"bad source sha: {name}")
        check(rec.get("status") == "active_guidance_only", f"unsafe activation state: {name}")
        check(rec.get("runtime_verification") == "not_tested", f"missing runtime evidence: {name}")
        check(rec.get("script_executed") is False, f"unexpected upstream execution: {name}")
        check(rec.get("external_tool_installation") is False, f"unexpected install: {name}")
        check(rec.get("license") in ("MIT", "Apache-2.0"), f"license not reviewed: {name}")
        if not target.is_file():
            continue
        body = target.read_text(encoding="utf-8")
        check(body.startswith("---\nname: "+name+"\n"), f"frontmatter inconsistent {name}")
        for section in REQUIRED_SECTIONS:
            check(section in body, f"missing section {name}: {section}")
        src = rec["upstream_url"]
        check(src in body, f"no provenance URL in {name}")
        check("Не устанавливает" in body or "не устанавливает" in body or "не содержит сторонних скриптов" in body or "Не содержит сторонних скриптов" in body, f"missing no-install disclosure: {name}")
        for bad in ("curl | sh", "wget | sh", "rm -rf /", "sudo bash", "ghp_", "github_pat_", "sk-proj-"):
            check(bad not in body, f"potentially dangerous string {name}: {bad}")
    check(len(records) >= 15, "expected at least 15 loaded adapters")
    return len(records)


if __name__ == "__main__":
    try:
        count = validate()
    except (OSError, KeyError, ValueError, TypeError) as exc:
        errors.append(str(exc))
        count = 0
    for err in errors:
        print("FAIL:", err)
    print(f"Loaded local skills: {count}, validation errors: {len(errors)}")
    sys.exit(bool(errors))
