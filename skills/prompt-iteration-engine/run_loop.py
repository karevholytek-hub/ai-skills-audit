#!/usr/bin/env python3
"""Bounded local generate-check-revise loop; requires existing generator/checker CLIs.

Usage: python run_loop.py --config example_config.json

Checker prints JSON to stdout:
  {"hard_gates_passed": false, "manual_review_required": true,
   "score": null, "failures": [{"code": "GEOMETRY", "fix": "..."}]}

This tool does not know whether a render is beautiful or manufacturable. It never
turns an unverified score into independent human approval.
"""
import argparse
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path


def run_cmd(args, subs, timeout):
    command = [str(a).format_map(subs) for a in args]
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, check=False)


def revise(original, feedback, iteration):
    issues = feedback.get("failures") or []
    fixes = []
    for item in issues[:8]:
        if isinstance(item, dict):
            code = str(item.get("code", "UNSPECIFIED"))
            fix = str(item.get("fix", "проверить и устранить дефект"))
            fixes.append(f"- {code}: {fix}")
        else:
            fixes.append(f"- {item}")
    if not fixes:
        fixes = ["- QUALITY: исправить обнаруженный недостаток, не меняя неизменяемые требования"]
    return (original.rstrip() + "\n\n## Коррекция после QA, итерация " + str(iteration) +
            "\nСохрани все исходные MUST. Следующие ошибки исправь предметно, "
            "не добавляя декор и не рисуя отчёты QA в самом артефакте:\n" +
            "\n".join(fixes) + "\nЕсли ошибка повторяется, меняй метод, а не "
            "просто усиливай отрицательный промпт.\n")


def execute(config):
    mandatory = ("initial_prompt", "generator_cmd", "checker_cmd")
    missing = [k for k in mandatory if not config.get(k)]
    if missing:
        raise ValueError("Missing config keys: " + ", ".join(missing))
    if not isinstance(config["generator_cmd"], list) or not isinstance(config["checker_cmd"], list):
        raise ValueError("generator_cmd and checker_cmd must be argument lists (no shell)")
    work = Path(config.get("work_dir", "./iterations")).resolve()
    work.mkdir(parents=True, exist_ok=True)
    # Exclusive marker prevents concurrent or resumed runs from reusing old evidence.
    if any(work.iterdir()):
        raise ValueError("work_dir must be empty; use a new directory for each run")
    (work / ".run-started").touch(exist_ok=False)
    max_attempts = max(1, min(int(config.get("max_attempts", 5)), 20))
    timeout = max(5, int(config.get("timeout_seconds", 240)))
    threshold = float(config.get("target_score", 95))
    requires_human = config.get("requires_human_review", True)
    if type(requires_human) is not bool:
        raise ValueError("requires_human_review must be boolean")
    if not math.isfinite(threshold) or not 0 <= threshold <= 100:
        raise ValueError("target_score must be between 0 and 100")
    ext = str(config.get("file_extension", ".png"))
    if not ext.startswith(".") or len(ext) > 12 or "/" in ext or "\\" in ext:
        raise ValueError("file_extension must be an extension such as .png")
    original = str(config["initial_prompt"])
    prompt = original
    last_hash = None
    last_error_key = None
    repeated = 0
    final = {"state": "LIMIT_REACHED", "attempts": 0}
    for num in range(1, max_attempts + 1):
        p = work / f"prompt_v{num:02d}.md"
        out = work / f"candidate_v{num:02d}{ext}"
        if out.exists() or out.is_symlink():
            final = {"state": "TOOL_ERROR", "attempts": num, "error": "candidate already exists"}
            break
        p.write_text(prompt, encoding="utf-8")
        vals = {"prompt": str(p), "output": str(out), "attempt": str(num), "work_dir": str(work)}
        try:
            generation = run_cmd(config["generator_cmd"], vals, timeout)
        except (OSError, subprocess.TimeoutExpired) as exc:
            final = {"state": "TOOL_ERROR", "attempts": num, "error": str(exc)}
            break
        if generation.returncode or out.is_symlink() or not out.is_file() or not out.stat().st_size:
            final = {"state": "TOOL_ERROR", "attempts": num, "error": generation.stderr[-500:] or "missing output"}
            break
        digest = hashlib.sha256(out.read_bytes()).hexdigest()
        if digest == last_hash:
            final = {"state": "STAGNATED", "attempts": num, "reason": "same output SHA256"}
            break
        last_hash = digest
        try:
            check = run_cmd(config["checker_cmd"], vals, timeout)
            if check.returncode:
                raise ValueError(check.stderr[-500:] or "checker returned failure")
            feedback = json.loads(check.stdout.strip())
            if not isinstance(feedback, dict):
                raise ValueError("checker JSON must be an object")
            for flag in ("hard_gates_passed", "manual_review_required"):
                if type(feedback.get(flag)) is not bool:
                    raise ValueError(f"checker {flag} must be boolean")
            if "qa_uncertain" in feedback and type(feedback["qa_uncertain"]) is not bool:
                raise ValueError("checker qa_uncertain must be boolean")
            if not isinstance(feedback.get("failures"), list):
                raise ValueError("checker failures must be a list")
            score = feedback.get("score")
            if score is not None and (type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 100):
                raise ValueError("checker score must be null or a finite number from 0 to 100")
            if feedback.get("artifact_sha256") not in (None, digest):
                raise ValueError("checker reported a different artifact hash")
            if out.is_symlink() or not out.is_file() or hashlib.sha256(out.read_bytes()).hexdigest() != digest:
                raise ValueError("artifact changed during QA")
        except (OSError, subprocess.TimeoutExpired, ValueError, json.JSONDecodeError) as exc:
            final = {"state": "QA_ERROR", "attempts": num, "error": str(exc)}
            break
        feedback["artifact_sha256"] = digest
        (work / f"qa_v{num:02d}.json").write_text(json.dumps(feedback, ensure_ascii=False, indent=2), encoding="utf-8")
        if feedback.get("qa_uncertain") is True:
            final = {"state": "NEEDS_REVIEW", "attempts": num, "artifact": str(out), "reason": "checker result uncertain; do not regenerate blindly"}
            break
        failures = feedback.get("failures") or []
        hard = feedback.get("hard_gates_passed") is True
        quality = feedback.get("score")
        manual = feedback.get("manual_review_required", True)
        if hard and not failures and (quality is None or quality >= threshold) and (manual or requires_human):
            final = {"state": "NEEDS_REVIEW", "attempts": num, "artifact": str(out), "reason": "manual/independent quality gate"}
            break
        if hard and not failures and quality is not None and quality >= threshold and not requires_human and not manual:
            final = {"state": "PASS_AUTOMATED", "attempts": num, "artifact": str(out), "score": quality}
            break
        if not failures and quality is None:
            final = {"state": "NEEDS_REVIEW", "attempts": num, "artifact": str(out), "reason": "insufficient QA evidence"}
            break
        key = json.dumps([x.get("code") if isinstance(x, dict) else x for x in failures], ensure_ascii=False)
        repeated = repeated + 1 if key == last_error_key else 0
        last_error_key = key
        if repeated >= 2:
            final = {"state": "STAGNATED", "attempts": num, "artifact": str(out), "reason": "same failure codes in 3 consecutive attempts"}
            break
        prompt = revise(original, feedback, num)
        final = {"state": "LIMIT_REACHED", "attempts": num, "artifact": str(out)}
    (work / "summary.json").write_text(json.dumps(final, ensure_ascii=False, indent=2), encoding="utf-8")
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True)
    ns = ap.parse_args()
    try:
        config = json.loads(Path(ns.config).read_text(encoding="utf-8"))
        if not isinstance(config, dict):
            raise ValueError("config must be an object")
        result = execute(config)
    except (OSError, ValueError, TypeError) as exc:
        result = {"state": "CONFIG_ERROR", "error": str(exc)}
    print(json.dumps(result, ensure_ascii=False))
    return 0 if result["state"] == "PASS_AUTOMATED" else 2


if __name__ == "__main__":
    sys.exit(main())
