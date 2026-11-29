#!/usr/bin/env python3
"""Offline checks for quarantined upstream SKILL.md mirrors; never run skill code."""
from __future__ import annotations

import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = ROOT / "knowledge/external-skills"
VAULT = BASE / "vault"
MANIFEST = BASE / "vault-manifest.json"
REGISTRY = ROOT / "docs/skill-registry.json"
errors: list[str] = []


def check(ok: bool, message: str):
    if not ok:
        errors.append(message)


def git_blob_sha(data: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(data)).encode() + bytes([0]) + data).hexdigest()


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    records = manifest["records"]
    check(manifest["total"] == len(records), "manifest total mismatch")
    check(manifest["schema_version"] == "2.0", "invalid schema")
    active_paths = {x["path"] for x in registry["skills"]}
    seen_paths, seen_shas = set(), {}
    mirrored = linked = overlaps = 0

    for r in records:
        key, path = r["canonical_key"], r["local_path"]
        check(key not in seen_paths, f"duplicate skill key: {key}")
        seen_paths.add(key)
        check(path.startswith("knowledge/external-skills/vault/"), f"unsafe path: {path}")
        check(not any(seg in ("..", ".") for seg in pathlib.PurePosixPath(path).parts), f"traversal: {path}")
        check(path.endswith("/SKILL.md"), f"invalid mirror path: {path}")
        check(path not in active_paths, f"quarantine skill activated in main registry: {key}")
        check(r["execution"] == "blocked_by_default", f"execution not blocked: {key}")
        if r.get("semantic_overlap_with"):
            overlaps += 1
            check(r.get("canonical_routing") == "alternative_requires_explicit_selection", f"related skill auto route: {key}")
        else:
            check(r.get("canonical_routing") == "candidate_unique_category", f"invalid routing: {key}")
        local = ROOT / path
        if r["state"] == "archived_quarantined":
            mirrored += 1
            check(local.is_file(), f"missing mirrored SKILL: {key}")
            if local.is_file():
                payload = local.read_bytes()
                actual_sha = git_blob_sha(payload)
                check(actual_sha == r.get("archive_blob_sha"), f"incorrect SHA: {key}")
                check(len(payload) == r.get("archive_size_bytes"), f"wrong file size: {key}")
                check(b"SKILL" in payload or b"name:" in payload, f"unexpected SKILL content: {key}")
                if actual_sha in seen_shas:
                    errors.append(f"exact duplicate contents: {key} and {seen_shas[actual_sha]}")
                seen_shas[actual_sha] = key
            check(r.get("license") in {"MIT", "Apache-2.0"}, f"unexpected copied license: {key}")
            source_license = VAULT / r["source"].replace("/", "--").lower() / "LICENSE"
            check(source_license.is_file(), f"missing source license notice: {key}")
        elif r["state"] == "link_only_license_unclear":
            linked += 1
            check(not local.exists(), f"licensed restricted file must not be mirrored: {key}")
            check(r.get("archive_blob_sha") is None, f"link-only has SHA: {key}")
            check(r["source_url"].startswith("https://github.com/"), f"missing upstream link: {key}")
        else:
            errors.append(f"unknown status for {key}: {r['state']}")

    check(mirrored == manifest["mirrored_count"], "mirrored count inconsistent")
    check(linked == manifest["link_only_count"], "link-only count inconsistent")
    check(overlaps == manifest["semantically_related_count"], "semantic overlap count inconsistent")
    check(mirrored + linked == len(records), "records not fully accounted")
    check(mirrored >= 90, "unexpectedly small mirror")
    print(f"Skill vault: {mirrored} mirrored + {linked} linked, {overlaps} related alternatives, {len(errors)} error(s)")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as err:
        errors.append(str(err))
    for error in errors:
        print("FAIL:", error)
    sys.exit(1 if errors else 0)
