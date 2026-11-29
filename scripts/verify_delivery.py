#!/usr/bin/env python3
"""Confirm exact local output files exist before linking to them.

This verifies presence and integrity-readable bytes, not functionality or content quality.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import sys


def inspect_file(path: Path, min_bytes: int = 1) -> tuple[bool, str]:
    if not path.is_file():
        return False, f"FAIL {path}: file not found"
    try:
        size = path.stat().st_size
        if size < min_bytes:
            return False, f"FAIL {path}: size {size} < {min_bytes}"
        digest = hashlib.sha256()
        with path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        return True, f"PASS {path}: {size} bytes; sha256={digest.hexdigest()}"
    except OSError as exc:
        return False, f"FAIL {path}: cannot read ({exc})"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="+", type=Path, help="Exact files to verify")
    parser.add_argument("--min-bytes", type=int, default=1)
    args = parser.parse_args(argv)
    if args.min_bytes < 1:
        parser.error("--min-bytes must be >= 1")
    results = [inspect_file(p, args.min_bytes) for p in args.paths]
    for _, message in results:
        print(message)
    return 0 if all(success for success, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
