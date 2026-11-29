#!/usr/bin/env python3
"""Run marketplace cover generator/checker CLIs until 20 independently verified accepts or budget limit.
Requires external generator and independent vision QA; cannot call built-in ChatGPT image_gen.
"""
import argparse
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from shutil import copy2

try:
    from PIL import Image
except ImportError:
    Image = None

ENGINE = Path(__file__).resolve().parents[1] / "prompt-iteration-engine" / "run_loop.py"
GATES = ("hard_gates_passed", "format_pass", "fact_pass", "visual_observed",
         "visual_pass", "typography_pass", "art_direction_pass",
         "distinct_product", "independent_review")

def signature(path):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if Image is None:
        return digest, None
    with Image.open(path) as im:
        values = list(im.convert("L").resize((8, 8), Image.Resampling.LANCZOS).getdata())
    mean = sum(values) / 64
    return digest, "".join("1" if x > mean else "0" for x in values)

def duplicate(sig, earlier):
    sha, hash64 = sig
    for record in earlier:
        if record.get("sha256") == sha:
            return True
        old = record.get("perceptual_hash")
        if hash64 and old and sum(x != y for x, y in zip(hash64, old)) <= 5:
            return True
    return False

def independent_pass(qa):
    if any(qa.get(key) is not True for key in GATES):
        return False
    if qa.get("manual_review_required") is not False or qa.get("qa_uncertain") is True:
        return False
    if qa.get("failures") != []:
        return False
    evidence = qa.get("visual_evidence")
    return (isinstance(evidence, list) and len(evidence) >= 3
            and all(isinstance(x, str) and len(x.strip()) >= 12 for x in evidence))

def run(catalog, config, output):
    if not isinstance(config.get("generator_cmd"), list) or not isinstance(config.get("checker_cmd"), list):
        raise ValueError("Connect real generator_cmd and checker_cmd CLIs before execution")
    requires_human = config.get("requires_human_review", True)
    if type(requires_human) is not bool:
        raise ValueError("requires_human_review must be boolean")
    target = int(config.get("target", catalog.get("target", 20)))
    budget = min(1000, max(1, int(config.get("total_attempt_budget", 120))))
    output.mkdir(parents=True, exist_ok=True)
    accepted_dir = output / "accepted"
    accepted_dir.mkdir(exist_ok=True)
    manifest_file = output / "manifest.json"
    manifest = json.loads(manifest_file.read_text(encoding="utf-8")) if manifest_file.exists() else {}
    records = manifest.get("records", {})
    already = [r for r in records.values()
               if r.get("status") == "ACCEPTED" and Path(r.get("accepted_path", "")).is_file()]
    used = sum(int(r.get("attempts", 0)) for r in records.values())
    products = catalog["products"] + catalog.get("reserve", [])
    for product in products:
        if len(already) >= target or used >= budget:
            break
        pid = product["id"]
        previous = records.get(pid, {})
        if previous.get("status") == "ACCEPTED":
            continue
        prior = int(previous.get("attempts", 0))
        # A crash can leave a run directory even without a manifest entry.
        slot_parent = output / "attempts" / pid
        slot_parent.mkdir(parents=True, exist_ok=True)
        slot = Path(tempfile.mkdtemp(prefix="run_%03d_" % (prior + 1), dir=slot_parent))
        cap = min(int(config.get("max_attempts_per_product", 5)), budget - used)
        template = config.get("prompt_template",
              "Create ONE complete, independently laid out, premium vertical marketplace "
              "cover, in Russian, for {category}. Creative direction: {art}. "
              "Strong product hero and readable title; never a collage; no fictional "
              "numbers, brands, certifications, or unverified specifications.")
        prompt = template.format(category=product["category"], art=product["art"])
        single = {
            "initial_prompt": prompt, "work_dir": str(slot),
            "generator_cmd": config["generator_cmd"], "checker_cmd": config["checker_cmd"],
            "file_extension": config.get("file_extension", ".png"),
            "timeout_seconds": int(config.get("timeout_seconds", 240)),
            "max_attempts": max(1, cap),
            "target_score": float(config.get("target_score", 90)),
            "requires_human_review": requires_human,
        }
        cfg_file = slot.with_suffix(".json")
        cfg_file.write_text(json.dumps(single, ensure_ascii=False, indent=2), encoding="utf-8")
        result = subprocess.run([sys.executable, str(ENGINE), "--config", str(cfg_file)],
                                capture_output=True, text=True, check=False)
        summary_file = slot / "summary.json"
        summary = (json.loads(summary_file.read_text(encoding="utf-8"))
                   if summary_file.exists() else {"state": "TOOL_ERROR", "error": result.stderr[-500:], "attempts": 0})
        attempts = int(summary.get("attempts", 0))
        used += attempts
        record = {"category": product["category"], "status": "REJECTED",
                  "attempts": prior + attempts, "last_engine_state": summary.get("state"),
                  "work_dir": str(slot), "reason": summary.get("reason", summary.get("error", ""))}
        artifact = Path(summary["artifact"]) if summary.get("artifact") else None
        qa_file = slot / ("qa_v%02d.json" % attempts)
        expected_artifact = slot / ("candidate_v%02d" % attempts + single["file_extension"])
        if (1 <= attempts <= single["max_attempts"] and artifact == expected_artifact
                and artifact.is_file() and not artifact.is_symlink() and qa_file.is_file()):
            qa = json.loads(qa_file.read_text(encoding="utf-8"))
            digest, hash64 = signature(artifact)
            record.update({"sha256": digest, "perceptual_hash": hash64, "qa": str(qa_file)})
            if qa.get("artifact_sha256") != digest:
                record.update({"status": "REJECTED", "reason": "QA hash does not match candidate"})
            elif duplicate((digest, hash64), already):
                record.update({"status": "REJECTED_DUPLICATE", "reason": "Visual/byte duplicate"})
            elif (result.returncode == 0 and not single["requires_human_review"] and
                  summary.get("state") == "PASS_AUTOMATED" and independent_pass(qa)):
                final = accepted_dir / (pid + artifact.suffix)
                copy2(artifact, final)
                record.update({"status": "ACCEPTED", "accepted_path": str(final),
                               "reason": "Real independent multimodal review passed; owner approval is separate"})
                already.append(record)
            else:
                record.update({"status": "NEEDS_REVIEW", "reason": "No independent completed QA or manual review pending"})
        records[pid] = record
        manifest_file.write_text(json.dumps({"target": target, "accepted": len(already),
                    "attempts": used, "records": records}, ensure_ascii=False, indent=2), encoding="utf-8")
    state = "COMPLETE" if len(already) >= target else "INCOMPLETE"
    result = {"state": state, "target": target, "accepted": len(already),
              "remaining": max(0, target - len(already)), "attempts": used,
              "records": records}
    manifest_file.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--config", required=True)
    p.add_argument("--catalog", default=str(Path(__file__).with_name("catalog_20.json")))
    p.add_argument("--out", default="iterations/marketplace-portfolio-20")
    opts = p.parse_args()
    result = run(json.loads(Path(opts.catalog).read_text(encoding="utf-8")),
                 json.loads(Path(opts.config).read_text(encoding="utf-8")),
                 Path(opts.out).resolve())
    print(json.dumps({k: v for k, v in result.items() if k != "records"}, ensure_ascii=False))
    return 0 if result["state"] == "COMPLETE" else 2

if __name__ == "__main__":
    sys.exit(main())
