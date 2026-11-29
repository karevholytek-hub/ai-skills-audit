#!/usr/bin/env python3
"""Read-only structural gate. Never authorizes actions or verifies evidence truth."""
import argparse
import json
import sys
from pathlib import Path


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(data, stage):
    errors = []
    if stage not in ("spec", "release") or not isinstance(data, dict):
        return ["invalid stage or document"]
    version = data.get("spec_version")
    if not nonempty(version):
        errors.append("missing spec_version")
    artifact = data.get("artifact_version")
    if stage == "release" and not nonempty(artifact):
        errors.append("missing artifact_version")
    blockers = data.get("blockers")
    if not isinstance(blockers, list) or blockers:
        errors.append("blockers missing or unresolved")
    requirements = data.get("requirements")
    if not isinstance(requirements, list) or not requirements:
        return errors + ["requirements missing"]
    seen = set()
    mandatory = 0
    for row in requirements:
        if not isinstance(row, dict):
            errors.append("invalid requirement")
            continue
        rid = row.get("id")
        if not nonempty(rid) or rid in seen:
            errors.append("missing or duplicate requirement ID")
            continue
        seen.add(rid)
        if type(row.get("required")) is not bool:
            errors.append(f"{rid}: required must be boolean")
            continue
        if not row["required"]:
            continue
        mandatory += 1
        if row.get("basis") != "confirmed":
            errors.append(f"{rid}: mandatory basis not confirmed")
        for field in ("statement", "source", "criterion"):
            if not nonempty(row.get(field)):
                errors.append(f"{rid}: missing {field}")
        if stage == "release":
            ev = row.get("evidence")
            if not isinstance(ev, dict) or not (
                ev.get("status") == "PASS"
                and nonempty(ev.get("reference"))
                and ev.get("spec_version") == version
                and ev.get("artifact_version") == artifact
            ):
                errors.append(f"{rid}: missing, failed or stale evidence")
    if not mandatory:
        errors.append("no mandatory requirements")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--stage", choices=("spec", "release"), required=True)
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8"))
        errors = validate(data, args.stage)
    except (OSError, ValueError, TypeError) as exc:
        errors = [str(exc)]
    print(json.dumps({"status": "FAIL" if errors else "PASS_STRUCTURAL",
                      "errors": errors, "authorizes_actions": False}, ensure_ascii=False))
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main())
