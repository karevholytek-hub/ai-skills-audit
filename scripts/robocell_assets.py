#!/usr/bin/env python3
"""Check a local asset register without uploading CAD or executing asset files."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import sys


def check(manifest, base):
    if manifest.get("schema") != "robocell-assets-1":
        raise ValueError("Unknown manifest schema")
    base=base.resolve()
    rows=[]
    seen=set()
    for a in manifest["assets"]:
        name=a.get("id")
        if not isinstance(name,str) or not name or name in seen:
            raise ValueError("Invalid/duplicate asset id")
        seen.add(name)
        issues=[]
        for field in ("manufacturer","model","revision","source","usage_rights","asset_kind","coordinate_frame","units","path","sha256"):
            if not isinstance(a.get(field),str) or not a[field].strip() or a[field].upper()=="UNKNOWN":
                issues.append("MISSING:"+field)
        if a.get("asset_kind") not in ("vendor_cad","vendor_native","client_cad","derived_mesh","parametric","placeholder"):
            issues.append("INVALID_ASSET_KIND")
        if a.get("units") not in ("mm","m"):
            issues.append("INVALID_UNITS")
        dims=a.get("bbox_mm")
        if not isinstance(dims,list) or len(dims)!=3 or any(isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<=0 for x in dims):
            issues.append("MISSING_OR_INVALID_BBOX")
        rel=Path(a.get("path",""))
        p=(base/rel).resolve()
        actual=None
        if rel.is_absolute() or not p.is_relative_to(base) or any((base.joinpath(*rel.parts[:i])).is_symlink() for i in range(1,len(rel.parts)+1)):
            issues.append("UNSAFE_PATH")
        elif not p.is_file():
            issues.append("FILE_MISSING")
        else:
            h=hashlib.sha256()
            with p.open("rb") as f:
                for block in iter(lambda:f.read(1024*1024),b""):
                    h.update(block)
            actual=h.hexdigest()
            if not re.fullmatch(r"[0-9a-f]{64}",str(a.get("sha256",""))) or actual!=a.get("sha256"):
                issues.append("HASH_MISMATCH")
        if a.get("asset_kind")=="derived_mesh":
            if not a.get("source_asset_id") or not a.get("conversion_tool"):
                issues.append("DERIVATION_UNDOCUMENTED")
        if a.get("asset_kind")=="placeholder":
            issues.append("PLACEHOLDER_NOT_VENDOR_GEOMETRY")
        rows.append({"id":name,"status":"REVIEW" if issues else "PASS","issues":issues,"actual_sha256":actual})
    if not rows:
        return {"manifest_status":"UNKNOWN","assets":[],"engineering_status":"UNKNOWN"}
    for a,row in zip(manifest["assets"],rows):
        if a.get("asset_kind")=="derived_mesh" and (a.get("source_asset_id") not in seen or a.get("source_asset_id")==a["id"]):
            row["issues"].append("INVALID_DERIVATION_REFERENCE")
            row["status"]="REVIEW"
    return {"manifest_status":"REVIEW" if any(r["issues"] for r in rows) else "PASS",
            "assets":rows,"engineering_status":"UNKNOWN",
            "scope":"metadata completeness and file hashes only; rights, dimensions and kinematics require independent evidence"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("manifest",type=Path)
    p.add_argument("--asset-root",type=Path,required=True)
    a=p.parse_args()
    try:
        result=check(json.loads(a.manifest.read_text(encoding="utf-8")),a.asset_root)
        print(json.dumps(result,ensure_ascii=False,indent=2))
        return 0 if result["manifest_status"]=="PASS" else 1
    except (OSError,ValueError,TypeError,KeyError,AttributeError) as e:
        print(json.dumps({"manifest_status":"UNKNOWN","error":str(e)},ensure_ascii=False))
        return 2


if __name__=="__main__":
    sys.exit(main())
