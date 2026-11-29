#!/usr/bin/env python3
"""Portable skill planning and evidence ledger. No tool execution, installs or network."""
import argparse
import hashlib
import json
import pathlib
import re
import shutil
import sys
from route_skills import select

ROOT = pathlib.Path(__file__).resolve().parents[1]
# Capability alternatives are recommendations, not assertions of equivalence.
# Names are stable logical IDs; hosts explicitly attest availability.
CAPS = {
    "image_generate": ("native-image", "comfyui"),
    "image_edit": ("native-image-edit", "comfyui-mask", "gimp"),
    "image_inspect": ("native-vision", "human-review"),
    "pptx_edit": ("native-pptx", "python-pptx", "powerpoint"),
    "office_render": ("native-office-render", "libreoffice", "powerpoint"),
    "spreadsheet_edit": ("native-spreadsheet", "openpyxl", "excel"),
    "cad_geometry": ("freecad", "native-cad", "kuka-sim"),
    "browser_test": ("native-browser", "playwright"),
    "security_review": ("native-code-review", "human-review"),
    "security_scan": ("local-scanners",),
    "crm_access": ("bitrix-connector", "bitrix-local-adapter"),
    "kuka_sim_validate": ("kuka-sim",),
    "local_inference": ("ollama", "llama-cpp", "local-model-adapter"),
}
# Only filesystem discovery of executable locations, never execute arbitrary commands.
EXECUTABLES = {"gimp": ("gimp",), "libreoffice": ("soffice", "libreoffice"),
               "freecad": ("FreeCADCmd", "freecadcmd"), "powerpoint": ("POWERPNT.EXE",),
               "excel": ("EXCEL.EXE",)}
VALID_OPS = ("plan", "create", "edit", "review")
STATUSES = {"available", "unavailable", "unknown"}
ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def load_json(path):
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def read_skill(root, entry):
    rel = pathlib.PurePosixPath(entry["path"])
    if rel.is_absolute() or ".." in rel.parts or not rel.parts or rel.parts[0] not in ("skills", ".agents"):
        raise ValueError("invalid skill path")
    path = (root / rel).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("skill path escapes repository")
    raw = path.read_bytes()
    body = raw.decode("utf-8")
    if not body.startswith("---\n") or len(body.split("---", 2)) < 3:
        raise ValueError("missing frontmatter: " + entry["id"])
    name = entry.get("declared_name", entry["id"])
    if not re.search(r"(?m)^name:\s*" + re.escape(name) + r"\s*$", body.split("---", 2)[1]):
        raise ValueError("frontmatter name mismatch: " + entry["id"])
    return {"id": entry["id"], "path": entry["path"], "sha256": digest(raw),
            "bytes": len(raw), "text": body}


def requirements(ids, op):
    # Conditional capability checks; actual subtask/format must be reviewed by host.
    s = set(ids)
    result = {}
    def add(cap, critical=True):
        result[cap] = result.get(cap, False) or critical
    visual = bool(s & {"realism", "controlled-photography", "photorealism-qa",
                       "product-card-infographic", "marketplace-cover-qa",
                       "character-product-continuity", "layered-infographic-production"})
    if op != "plan":
        if visual:
            add("image_inspect")
            if op == "create":
                add("image_generate")
            elif op == "edit":
                add("image_edit")
        if "kp-pptx-build" in s:
            if op in ("create", "edit"):
                add("pptx_edit")
            add("office_render")
        elif "office-render-qa" in s and op in ("create", "edit", "review"):
            add("office_render")
        if "cn" in s and op in ("create", "edit"):
            add("spreadsheet_edit")
        if s & {"cad-deterministic-validator", "cad-format-fidelity", "kuka-sim-native-cell", "robocell-engineering-core"}:
            # A non-CAD task may only need advisory review: host confirms applicability.
            add("cad_geometry", False)
        if "kuka-sim-native-cell" in s:
            add("kuka_sim_validate")  # Native project acceptance, not generic CAD geometry.
        if s & {"browser-journey-qa", "html3d-concept-qa", "responsive-animation-acceptance"}:
            add("browser_test")
        if "project-security-audit" in s:
            add("security_review")
            add("security_scan", False)
        if "bitrix-crm-comments" in s and op in ("create", "edit"):
            add("crm_access", False)  # drafting a comment does not imply writing it
    return result


def observations(inventory):
    if not isinstance(inventory, dict):
        raise ValueError("inventory must be an object")
    allowed = {x for alternatives in CAPS.values() for x in alternatives}
    unknown = set(inventory) - allowed
    if unknown:
        raise ValueError("unknown tool IDs: " + ", ".join(sorted(unknown)))
    out = {}
    for name in sorted(allowed):
        obj = inventory.get(name)
        if obj is not None:
            if not isinstance(obj, dict) or obj.get("status") not in STATUSES:
                raise ValueError("invalid observation: " + name)
            evidence = obj.get("evidence")
            if obj["status"] != "unknown" and (not isinstance(evidence, str) or not evidence.strip()):
                raise ValueError("observation requires evidence: " + name)
            out[name] = {"status": obj["status"], "source": "host-attested",
                         "evidence": evidence or ""}
        else:
            found = next((shutil.which(exe) for exe in EXECUTABLES.get(name, ())
                          if shutil.which(exe)), None)
            # PATH discovery is not a working tool or permission.
            out[name] = {"status": "unknown", "source": "path-discovered" if found else "unobserved",
                         "evidence": found or ""}
    return out


def make_plan(query, op="plan", explicit=(), omit=(), inventory=None,
              root=ROOT, limit=3, max_bytes=120000, include_text=False,
              require_capabilities=()):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("empty task")
    if op not in VALID_OPS or not 1 <= limit <= 10 or max_bytes < 1:
        raise ValueError("invalid operation or budget")
    if isinstance(require_capabilities, str) or any(c not in CAPS for c in require_capabilities):
        raise ValueError("unknown required capability")
    root = pathlib.Path(root)
    raw = (root / "docs/skill-registry.json").read_bytes()
    reg = json.loads(raw)
    ids = {}
    for e in reg["skills"]:
        key = e["id"]
        if not ID.fullmatch(key) or key in ids:
            raise ValueError("invalid or duplicate ID")
        ids[key] = e
    routed = select(query, limit, registry=reg)
    # An explicit selection replaces lexical guesses. Omit only optional top-level choices.
    picked = list(explicit) if explicit else [x["id"] for x in routed["selected"]]
    if any(x not in ids or ids[x]["status"] != "active" for x in list(picked) + list(omit)):
        raise ValueError("unknown or inactive selected/omitted skill")
    picked = list(dict.fromkeys(x for x in picked if x not in omit))
    if len(picked) > 10:
        raise ValueError("too many top-level skills")
    if picked and op in ("create", "edit", "review") and "release-evidence-gate" not in picked:
        picked.append("release-evidence-gate")
    # Mandatory dependencies cannot be omitted.
    ordered, visited, visiting = [], set(), set()
    def visit(key):
        if key in visiting:
            raise ValueError("dependency cycle: " + key)
        if key in visited:
            return
        if key not in ids or ids[key]["status"] != "active":
            raise ValueError("missing or inactive dependency: " + key)
        visiting.add(key)
        for dep in ids[key]["requires"]:
            visit(dep)
        visiting.remove(key)
        visited.add(key)
        ordered.append(key)
    for key in picked:
        visit(key)
    # HTML deliverables must include the domain browser/visual acceptance gates,
    # even when the lexical match was only a layout or first-pass skill.
    if op != "plan" and "html-robocell-first-pass" in visited:
        visit("html3d-concept-qa")
        visit("visual-acceptance-gate")
    if set(omit) & visited:
        raise ValueError("cannot omit mandatory dependency or release gate")
    records = [read_skill(root, ids[k]) for k in ordered]
    size = sum(x["bytes"] for x in records)
    over = size > max_bytes
    obs = observations(inventory if inventory is not None else {})
    caps = []
    required = requirements(ordered, op)
    for cap in require_capabilities:
        required[cap] = True
    for cap, critical in required.items():
        alternatives = CAPS[cap]
        available = [a for a in alternatives if obs[a]["status"] == "available"]
        caps.append({"capability": cap, "critical": critical, "alternatives": list(alternatives),
                     "selected": available[0] if available else None,
                     "status": "HOST_ATTESTED" if available else
                               "UNAVAILABLE" if all(obs[a]["status"] == "unavailable" for a in alternatives)
                               else "UNKNOWN",
                     "observations": {a: obs[a] for a in alternatives}})
    # Do not quietly discard requirements or truncate a skill.
    for record in records:
        if over or not include_text:
            record.pop("text")
    payload = {"schema": 1, "task_sha256": digest(query.encode("utf-8")),
               "registry_sha256": digest(raw), "operation": op,
               "selected": picked, "lexical_suggestions": routed["selected"],
               "external_repositories": routed["external_repositories"],
               "skills": records, "skill_bytes": size, "budget_bytes": max_bytes,
               "capabilities": caps,
               "status": "BUDGET_BLOCKED" if over else
                         "NO_MATCH" if not picked else
                         "CAPABILITY_UNKNOWN" if any(c["critical"] and not c["selected"] for c in caps)
                         else "PLAN_REVIEW_REQUIRED",
               "note": "Host must confirm relevance, capability equivalence, permissions and QA. No execution or activation is implied."}
    payload["plan_sha256"] = digest(canonical(payload))
    return payload


def audit(plan, ledger):
    """Checks coverage and artifact binding, NOT truth of host attestations."""
    unsigned = {k:v for k,v in plan.items() if k != "plan_sha256"}
    if plan.get("plan_sha256") != digest(canonical(unsigned)):
        raise ValueError("plan digest mismatch")
    if ledger.get("plan_sha256") != plan["plan_sha256"]:
        raise ValueError("ledger bound to different plan")
    def entries(key, id_key):
        seq = ledger.get(key, [])
        if not isinstance(seq, list):
            raise ValueError("invalid ledger list")
        out = {}
        for e in seq:
            if not isinstance(e, dict) or not isinstance(e.get(id_key), str) or e[id_key] in out:
                raise ValueError("invalid/duplicate ledger entry: " + key)
            out[e[id_key]] = e
        return out
    skills = entries("skills", "id")
    checks = entries("checks", "id")
    used = entries("tools", "id")
    problems = []
    for s in plan["skills"]:
        e = skills.get(s["id"], {})
        if e.get("sha256") != s["sha256"] or e.get("applied") is not True:
            problems.append("skill not attested: " + s["id"])
    for c in plan["capabilities"]:
        if not c["critical"]:
            continue
        if not any(c["observations"][a]["status"] == "available"
                   and used.get(a, {}).get("used") is True
                   and isinstance(used[a].get("evidence"), str) and used[a]["evidence"].strip()
                   for a in c["alternatives"]):
            problems.append("no tool-use evidence: " + c["capability"])
    if plan["status"] in ("BUDGET_BLOCKED", "NO_MATCH", "CAPABILITY_UNKNOWN"):
        problems.append("unresolved plan: " + plan["status"])
    if plan["operation"] != "plan":
        # Required QA IDs are the applied QA skills, plus the release gate. Host also adds domain-specific checks.
        gate_ids = {s["id"] for s in plan["skills"] if s["id"].endswith("-qa")
                    or s["id"].endswith("-gate") or s["id"] in
                    ("office-render-qa", "software-release-acceptance", "cad-deterministic-validator",
                     "engineering-calculation-review", "project-security-audit")}
        artifact = ledger.get("artifact_sha256")
        if not isinstance(artifact, str) or not re.fullmatch("[0-9a-f]{64}", artifact):
            problems.append("missing artifact digest")
        for key in sorted(gate_ids | set(checks)):
            e = checks.get(key, {})
            if e.get("status") != "PASS" or e.get("artifact_sha256") != artifact or not isinstance(e.get("evidence"), str) or not e["evidence"].strip():
                problems.append("QA not passed/attested for artifact: " + key)
        if not gate_ids:
            problems.append("no release QA configured")
    return {"status": "REVIEW_REQUIRED" if problems else "ATTESTATIONS_COMPLETE",
            "problems": problems,
            "note": "Completeness only; independently inspect evidence and artifact before claiming PASS."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    plan = sub.add_parser("plan")
    plan.add_argument("query", nargs="?")
    plan.add_argument("--stdin", action="store_true", help="read task from stdin, avoid shell history")
    plan.add_argument("--operation", choices=VALID_OPS, default="plan")
    plan.add_argument("--skill", action="append", default=[])
    plan.add_argument("--omit", action="append", default=[])
    plan.add_argument("--inventory", type=pathlib.Path)
    plan.add_argument("--require-capability", choices=sorted(CAPS), action="append", default=[],
                      help="Host-confirmed necessary capability, e.g. CRM operation or actual local inference")
    plan.add_argument("--limit", type=int, default=3)
    plan.add_argument("--max-bytes", type=int, default=120000)
    plan.add_argument("--include-text", action="store_true")
    check = sub.add_parser("audit")
    check.add_argument("plan", type=pathlib.Path)
    check.add_argument("ledger", type=pathlib.Path)
    args = p.parse_args()
    try:
        if args.cmd == "plan":
            if args.stdin == (args.query is not None):
                p.error("provide exactly one of query or --stdin")
            query = sys.stdin.read() if args.stdin else args.query
            out = make_plan(query, args.operation, args.skill, args.omit,
                            load_json(args.inventory) if args.inventory else None,
                            limit=args.limit, max_bytes=args.max_bytes, include_text=args.include_text,
                            require_capabilities=args.require_capability)
        else:
            out = audit(load_json(args.plan), load_json(args.ledger))
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 2 if out["status"] in ("REVIEW_REQUIRED", "BUDGET_BLOCKED", "NO_MATCH", "CAPABILITY_UNKNOWN") else 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print("ERROR: " + str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
