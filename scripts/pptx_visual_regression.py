#!/usr/bin/env python3
"""Read-only PPTX image-preservation regression check; not a visual renderer."""
import argparse
import hashlib
import json
import posixpath
import sys
import zipfile
from xml.etree import ElementTree as ET

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
}
RID = "{" + NS["r"] + "}"
PKG = "{http://schemas.openxmlformats.org/package/2006/relationships}"


def relations(z, part):
    folder, name = posixpath.split(part)
    relpath = posixpath.join(folder, "_rels", name + ".rels")
    if relpath not in z.namelist():
        return {}
    result = {}
    for rel in ET.fromstring(z.read(relpath)).findall(PKG + "Relationship"):
        if rel.get("TargetMode") == "External":
            continue
        target = rel.attrib["Target"]
        target = (target.lstrip("/") if target.startswith("/") else
                  posixpath.normpath(posixpath.join(folder, target)))
        result[rel.attrib["Id"]] = target
    return result


def inspect(path):
    with zipfile.ZipFile(path) as z:
        part = "ppt/presentation.xml"
        pres = ET.fromstring(z.read(part))
        rels = relations(z, part)
        slides = pres.findall("p:sldIdLst/p:sldId", NS)
        size = pres.find("p:sldSz", NS)
        result = {"slide_count": len(slides),
                  "slide_size_emu": [int(size.get("cx")), int(size.get("cy"))] if size is not None else None,
                  "pictures": [], "unsupported_picture_count": 0}
        for sn, sid in enumerate(slides, 1):
            slidepart = rels[sid.attrib[RID + "id"]]
            root = ET.fromstring(z.read(slidepart))
            srels = relations(z, slidepart)
            tree = root.find("p:cSld/p:spTree", NS)
            if tree is None:
                raise ValueError("Missing slide shape tree")
            direct = tree.findall("p:pic", NS)
            result["unsupported_picture_count"] += len(tree.findall(".//p:pic", NS)) - len(direct)
            for pn, pic in enumerate(direct, 1):
                blip = pic.find("p:blipFill/a:blip", NS)
                target = srels.get(blip.get(RID + "embed")) if blip is not None else None
                ext = pic.find("p:spPr/a:xfrm/a:ext", NS)
                crop = pic.find("p:blipFill/a:srcRect", NS)
                props = pic.find("p:nvPicPr/p:cNvPr", NS)
                w = int(ext.get("cx")) if ext is not None else 0
                h = int(ext.get("cy")) if ext is not None else 0
                digest = hashlib.sha256(z.read(target)).hexdigest() if target else None
                result["pictures"].append({
                    "id": f"s{sn}:p{pn}",
                    "slide": sn,
                    "name": props.get("name", "") if props is not None else "",
                    "sha256": digest, "frame_ratio": w / h if w > 0 and h > 0 else None,
                    "crop": [int(crop.get(k, "0")) for k in ("l", "t", "r", "b")] if crop is not None else [0, 0, 0, 0],
                })
                if not digest:
                    result["unsupported_picture_count"] += 1
        return result


def compare(before, after, keep, max_slides=None, tolerance=0.01):
    original = {p["id"]: p for p in before["pictures"]}
    if len(set(keep)) != len(keep):
        raise ValueError("Duplicate KEEP id")
    if not keep and max_slides is None:
        raise ValueError("Specify --keep and/or --max-slides")
    if max_slides is not None and max_slides < 1:
        raise ValueError("max-slides must be positive")
    if not 0 <= tolerance < 1:
        raise ValueError("ratio tolerance must be in [0, 1)")
    unknown = set(keep) - original.keys()
    if unknown:
        raise ValueError("Unknown KEEP ids: " + ", ".join(sorted(unknown)))
    checks = []
    if max_slides is not None:
        checks.append({"check": "slide_count_cap", "status": "PASS" if after["slide_count"] <= max_slides else "FAIL",
                       "actual": after["slide_count"], "maximum": max_slides})
    used = set()
    # Match protected occurrences one-to-one. Prefer exact crop and matching frame ratios.
    def compatible(a, b):
        x, y = a["frame_ratio"], b["frame_ratio"]
        return x is not None and y is not None and abs(y / x - 1) <= tolerance and a["crop"] == b["crop"]
    # Maximum bipartite matching avoids greedy false negatives for repeated pictures.
    match = {}
    def assign(key, seen):
        a = original[key]
        if not a["sha256"]:
            return False
        for b in after["pictures"]:
            bid = b["id"]
            if bid in seen or a["sha256"] != b["sha256"] or not compatible(a, b):
                continue
            seen.add(bid)
            if bid not in match or assign(match[bid], seen):
                match[bid] = key
                return True
        return False
    for key in keep:
        assign(key, set())
    assigned = {key: bid for bid, key in match.items()}
    used.update(match.keys())
    for key in keep:
        a = original[key]
        if key in assigned:
            checks.append({"check": "protected_picture", "source": key, "target": assigned[key],
                           "status": "PASS", "reason": "exact bytes, frame ratio and crop preserved"})
            continue
        same = [b for b in after["pictures"] if a["sha256"] and a["sha256"] == b["sha256"]]
        if not a["sha256"] or not same:
            reason = "source unavailable or exact bytes absent: inspect deletion, replacement, recompression or unsupported embedding"
        elif any(compatible(a, b) for b in same):
            reason = "protected duplicate occurrence not independently preserved"
        else:
            reason = "same image bytes but frame ratio or crop changed or unavailable"
        checks.append({"check": "protected_picture", "source": key,
                       "status": "REVIEW", "reason": reason, "same_bytes_candidates": [b["id"] for b in same]})
    statuses = {c["status"] for c in checks}
    return {"status": "FAIL" if "FAIL" in statuses else "REVIEW" if "REVIEW" in statuses else "PASS",
            "scope": "selected direct embedded pictures and optional slide count only",
            "before_slide_count": before["slide_count"], "after_slide_count": after["slide_count"],
            "before_unsupported_pictures": before["unsupported_picture_count"],
            "after_unsupported_pictures": after["unsupported_picture_count"],
            "checks": checks, "visual_review": "REQUIRED"}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="command", required=True)
    a = sub.add_parser("inspect")
    a.add_argument("pptx")
    a = sub.add_parser("compare")
    a.add_argument("baseline")
    a.add_argument("candidate")
    a.add_argument("--keep", action="append", default=[], help="protected id from inspect, repeatable")
    a.add_argument("--max-slides", type=int)
    a.add_argument("--ratio-tolerance", type=float, default=0.01)
    args = p.parse_args(argv)
    try:
        if args.command == "inspect":
            result = inspect(args.pptx)
            code = 0
        else:
            result = compare(inspect(args.baseline), inspect(args.candidate), args.keep,
                             args.max_slides, args.ratio_tolerance)
            code = {"PASS": 0, "FAIL": 1, "REVIEW": 2}[result["status"]]
    except (OSError, ValueError, KeyError, TypeError, ET.ParseError, zipfile.BadZipFile, RecursionError) as exc:
        result = {"status": "ERROR", "error": str(exc)}
        code = 3
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
