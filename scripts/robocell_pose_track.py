#!/usr/bin/env python3
"""Export common offline frame poses for renderers; no motion commands."""
import argparse
import bisect
import hashlib
import json
import math
from pathlib import Path
import sys

from robocell_core import Cell, mm, mv, number

# Right-handed engineering Z-up -> right-handed renderer Y-up (x,z,-y).
B=((1.,0.,0.),(0.,0.,1.),(0.,-1.,0.))
BT=tuple(zip(*B))


def three_matrix(tf):
    r,p=tf
    m=mm(mm(B,r),BT)
    t=tuple(x/1000 for x in mv(B,p))
    # THREE.Matrix4.fromArray expects column-major.
    return [m[0][0],m[1][0],m[2][0],0.,
            m[0][1],m[1][1],m[2][1],0.,
            m[0][2],m[1][2],m[2][2],0.,
            t[0],t[1],t[2],1.]


def export_track(spec,fps=20):
    fps=number(fps)
    if not 0<fps<=120:
        raise ValueError("FPS outside (0,120]")
    c=Cell(spec)
    w=spec["waypoints"]
    if not w:
        raise ValueError("No waypoints")
    times=[number(x["t_s"]) for x in w]
    if times[0]<0 or any(b<=a for a,b in zip(times,times[1:])):
        raise ValueError("Invalid times")
    count=math.ceil((times[-1]-times[0])*fps)
    if count>20000 or (count+len(times)+1)*len(c.frames)>250000:
        raise ValueError("Pose export budget exceeded")
    stamps=sorted(set(times+[min(times[-1],times[0]+i/fps) for i in range(count+1)]))
    for x in w:
        c.fk(x["q"])
    samples=[]
    for t in stamps:
        i=max(0,bisect.bisect_right(times,t)-1)
        q=w[i]["q"]
        if i<len(w)-1:
            u=(t-times[i])/(times[i+1]-times[i])
            q={k:v+(w[i+1]["q"][k]-v)*u for k,v in q.items()}
        matrices={k:three_matrix(v) for k,v in c.fk(q).items()}
        samples.append({"t_s":t,"q":q,"world_matrix_column_major_m":matrices})
    return {"schema":"robocell-track-1","basis":"right-handed Y-up; from Z-up (x,z,-y)",
            "mesh_contract":"Local mesh vertices must be converted by same basis and mm-to-m scale. World matrices for flat instances; derive parent-relative transforms for nested nodes.",
            "interpolation":"linear joint coordinates, sampled world poses; use exact FK for unsampled times",
            "source_waypoints":w,"fps":fps,"samples":samples,"engineering_status":"UNKNOWN"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene",type=Path)
    p.add_argument("--fps",type=float,default=20)
    a=p.parse_args()
    try:
        raw=a.scene.read_bytes()
        result=export_track(json.loads(raw),a.fps)
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
        print(json.dumps(result,ensure_ascii=False,allow_nan=False))
        return 0
    except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError) as exc:
        print(json.dumps({"engineering_status":"UNKNOWN","error":str(exc)}))
        return 2


if __name__=="__main__":
    sys.exit(main())
