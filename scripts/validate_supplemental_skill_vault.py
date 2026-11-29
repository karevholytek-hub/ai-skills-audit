#!/usr/bin/env python3
"""Offline check of quarantined skill source snapshots; never execute their instructions."""
from __future__ import annotations
import hashlib
import json
from collections import Counter
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "knowledge" / "skill-vault"
MANIFEST = BASE / "manifest.json"
ACTIVE = ROOT / "docs" / "skill-registry.json"
LEGACY = ROOT / "knowledge" / "external-skills" / "vault-manifest.json"
errors = []


def assert_(condition: bool, label: str):
    if not condition:
        errors.append(label)


def safe_path(value: str) -> bool:
    path = Path(value)
    return bool(value) and not path.is_absolute() and ".." not in path.parts and "\\" not in value


def blob_sha(payload: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(payload)).encode() + b"\0" + payload).hexdigest()


def audit():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    active = json.loads(ACTIVE.read_text(encoding="utf-8"))
    old = json.loads(LEGACY.read_text(encoding="utf-8"))
    old_full = [r for r in old["records"] if r.get("archive_blob_sha") and r.get("local_path")]
    old_source_keys = {(r["source"].casefold(), r["path"]) for r in old_full}
    old_blob_shas = {r["archive_blob_sha"] for r in old_full}
    entries = data.get("skills", [])
    assert_(data.get("status") == "ARCHIVED_NOT_ACTIVATED", "manifest status must be quarantined")
    assert_(data.get("license_archive_complete") is True, "license copies incomplete")
    assert_(len(entries) == data.get("count"), "manifest item count mismatch")
    assert_(len(old_full) == data.get("legacy_archive_full_text_count"), "legacy count changed unexpectedly")
    assert_(len(entries) + len(old_full) == data.get("combined_unique_full_text_count"), "combined unique count mismatch")
    assert_(data.get("unique_capabilities") == len(entries), "capability count mismatch")
    assert_(len(entries) >= 109, "too few supplementary skill copies")
    assert_(data.get("active_skill_registry_unchanged") is True, "active registry must stay unchanged")
    assert_(len(active.get("skills", [])) >= 40, "active registry unexpectedly sparse")
    active_paths = {s["path"] for s in active["skills"]}
    active_ids = {s["id"] for s in active["skills"]}
    assert_(len(active_ids) == len(active["skills"]), "duplicate ID within active registry")
    keys, capabilities, source_paths = set(), set(), set()
    licenses = set()
    styles = Counter()
    for item in entries:
        key, cap = item["key"], item["canonical_capability"]
        path = item["snapshot_path"]
        lic = item["archived_license_path"]
        assert_(re.fullmatch(r"[a-z0-9]+(?:[-][a-z0-9]+)*--[a-z0-9]+(?:[-][a-z0-9]+)*--[a-z0-9]+(?:[-][a-z0-9]+)*", key) is not None, f"invalid key {key}")
        assert_(key not in keys, f"duplicate snapshot key {key}")
        assert_(cap not in capabilities, f"duplicate semantic capability {cap}")
        assert_(item["source_repo"] + ":" + item["source_path"] not in source_paths, f"duplicate source {key}")
        keys.add(key)
        capabilities.add(cap)
        source_paths.add(item["source_repo"] + ":" + item["source_path"])
        assert_((item["source_repo"].casefold(), item["source_path"]) not in old_source_keys, f"source duplicated in legacy archive: {key}")
        assert_(item["source_blob_sha"] not in old_blob_shas, f"blob duplicated in legacy archive: {key}")
        assert_(path == f"knowledge/skill-vault/snapshots/{key}/SOURCE_SKILL.md", f"wrong snapshot path {key}")
        assert_(safe_path(path) and safe_path(lic), f"unsafe path {key}")
        assert_(path not in active_paths and key not in active_ids, f"archive active in router {key}")
        assert_(item["state"] == "QUARANTINED_NOT_ACTIVE", f"active/unknown snapshot state {key}")
        assert_(item["completeness"] == "SOURCE_SKILL_TEXT_ONLY", f"snapshot falsely marked complete {key}")
        assert_(item["tool_installation"] == "NOT_INSTALLED", f"tool installation misrepresented {key}")
        assert_(item["activation"] == "MANUAL_REVIEW_REQUIRED", f"no manual gate {key}")
        assert_(bool(re.fullmatch(r"[0-9a-f]{40}", item["source_blob_sha"])), f"source sha missing {key}")
        assert_(bool(re.fullmatch(r"[0-9a-f]{40}", item["license_blob_sha"])), f"license sha missing {key}")
        content_path = ROOT / path
        lic_path = ROOT / lic
        assert_(content_path.is_file(), f"source snapshot missing {key}")
        assert_(lic_path.is_file(), f"source license missing {key}")
        if content_path.is_file():
            payload = content_path.read_bytes()
            assert_(blob_sha(payload) == item["source_blob_sha"], f"source copied bytes differ {key}")
            assert_(payload.lstrip(b"\xef\xbb\xbf").startswith(b"---"), f"missing skill frontmatter {key}")
        if lic_path.is_file():
            notice = lic_path.read_bytes()
            assert_(blob_sha(notice) == item["license_blob_sha"], f"license copied bytes differ {key}")
            ntext = notice.decode("utf-8", "replace").lower()
            if item["license"] == "MIT":
                assert_("permission is hereby granted" in ntext, f"not an MIT-style license {key}")
            elif item["license"] == "Apache-2.0":
                assert_("apache license" in ntext and "version 2.0" in ntext, f"not Apache-2.0 {key}")
            else:
                assert_(False, f"unreviewed license marker {key}")
        licenses.add(lic)
        if item.get("exclusive_group"):
            styles[item["exclusive_group"]] += 1
    assert_(len(licenses) >= 5, "too few distinct original license notices")
    for exc in data.get("omissions", []):
        invalid = BASE / "snapshots" / exc["key"] / "SOURCE_SKILL.md"
        assert_(not invalid.exists(), f"excluded skill still copied: {exc['key']}")
    return len(entries), len(licenses), dict(styles)


if __name__ == "__main__":
    try:
        copies, licenses, groups = audit()
    except (OSError, ValueError, TypeError, KeyError) as exc:
        errors.append(f"unhandled validator error: {exc}")
        copies = licenses = 0
        groups = {}
    for issue in errors:
        print("FAIL:", issue)
    print(f"Skill vault: {copies} unique text snapshots, {licenses} original license files, exclusive groups: {groups}, errors: {len(errors)}")
    sys.exit(1 if errors else 0)
