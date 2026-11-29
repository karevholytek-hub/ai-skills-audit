#!/usr/bin/env python3
"""Local B-Rep inspection and geometry comparison; not assembly-metadata validation."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import sys
import tempfile


def load(path):
    import cadquery as cq
    wp = cq.importers.importStep(str(path), unit="MM")
    shape = cq.Compound.makeCompound(wp.vals())
    if not shape.isValid() or not shape.Solids() or any(not s.isValid() for s in shape.Solids()):
        raise ValueError("Invalid B-Rep or no solids")
    return shape


def properties(shape):
    b = shape.BoundingBox()
    return {"bbox_mm":[b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax],
            "solid_count":len(shape.Solids()),"volume_mm3":shape.Volume()}


def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024), b''):
            h.update(block)
    return h.hexdigest()


def inspect_step(path):
    import cadquery as cq
    import OCP
    shape=load(path)
    return {"sha256":digest(path),"units":"mm","cadquery_version":cq.__version__,
            "ocp_version":getattr(OCP,"__version__","UNKNOWN"),**properties(shape),
            "geometry_status":"PASS","assembly_metadata_status":"UNKNOWN"}


def roundtrip(path, length_tol_mm=0.01, rel_volume_tol=1e-6):
    import cadquery as cq
    if not math.isfinite(length_tol_mm) or length_tol_mm<0 or not math.isfinite(rel_volume_tol) or rel_volume_tol<0:
        raise ValueError("Invalid comparison tolerance")
    shape=load(path)
    a=properties(shape)
    with tempfile.TemporaryDirectory() as d:
        out=Path(d)/"roundtrip.step"
        cq.exporters.export(shape,str(out),exportType="STEP",unit="MM")
        b=properties(load(out))
    delta=max(abs(x-y) for x,y in zip(a["bbox_mm"],b["bbox_mm"]))
    vdelta=abs(a["volume_mm3"]-b["volume_mm3"])/max(abs(a["volume_mm3"]),1e-30)
    ok=delta<=length_tol_mm and vdelta<=rel_volume_tol and a["solid_count"]==b["solid_count"]
    return {"sha256":digest(path),"before":a,"after":b,"bbox_delta_mm":delta,
            "relative_volume_delta":vdelta,"length_tolerance_mm":length_tol_mm,
            "relative_volume_tolerance":rel_volume_tol,"aggregate_geometry_status":"PASS" if ok else "FAIL",
            "topology_and_assembly_metadata_status":"UNKNOWN",
            "scope":"aggregate B-Rep solid count, bounding box, volume; not shape equivalence or XDE assembly preservation"}


def static_clearance(a,b,margin_mm,volume_tol_mm3=1e-6):
    if any(not math.isfinite(x) or x<0 for x in (margin_mm,volume_tol_mm3)):
        raise ValueError("Invalid tolerances")
    x,y=load(a),load(b)
    # Shapes must already be in the same coordinate system. Containment must be checked by Boolean common.
    distance=x.distance(y)
    common=x.intersect(y)
    if not common.isValid():
        raise ValueError("Boolean common invalid")
    volume=common.Volume()
    if not all(math.isfinite(v) and v>=0 for v in (distance,volume)):
        raise ValueError("Invalid measured distance/volume")
    status="FAIL" if volume>volume_tol_mm3 or distance<=margin_mm else "PASS"
    return {"a_sha256":digest(a),"b_sha256":digest(b),"distance_mm":distance,"intersection_volume_mm3":volume,
            "required_clearance_mm":margin_mm,"intersection_volume_tolerance_mm3":volume_tol_mm3,
            "static_geometry_status":status,"engineering_status":"UNKNOWN",
            "scope":"static B-Rep pair, same confirmed coordinate system, no swept collision check"}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    for cmd in ("inspect","roundtrip"):
        a=sub.add_parser(cmd); a.add_argument("step",type=Path)
    a=sub.add_parser("clearance"); a.add_argument("a",type=Path); a.add_argument("b",type=Path); a.add_argument("--margin-mm",type=float,required=True)
    args=p.parse_args(argv)
    try:
        if args.cmd=="inspect": result=inspect_step(args.step)
        elif args.cmd=="roundtrip": result=roundtrip(args.step)
        else: result=static_clearance(args.a,args.b,args.margin_mm)
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
        return 1 if "FAIL" in result.values() else 0
    except Exception as exc:
        print(json.dumps({"status":"UNKNOWN","error":type(exc).__name__+": "+str(exc)},ensure_ascii=False))
        return 2


if __name__=="__main__":
    sys.exit(main())
