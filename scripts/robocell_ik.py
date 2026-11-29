#!/usr/bin/env python3
"""Offline numerical candidate IK for a declared tree and point + tool axis targets.
Not a controller program, full-orientation solver or global motion planner.
"""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import sys

from robocell_core import Cell, EPS, dot, mv, norm, number, point, sub, unit, vec


def linear_solve(a, b):
    """Small dense system with partial pivoting."""
    a=[list(row)+[v] for row,v in zip(a,b)]
    n=len(a)
    for j in range(n):
        k=max(range(j,n),key=lambda i:abs(a[i][j]))
        if abs(a[k][j])<1e-18:
            raise ValueError("Degenerate system")
        a[j],a[k]=a[k],a[j]
        v=a[j][j]
        a[j]=[x/v for x in a[j]]
        for i in range(n):
            if i!=j:
                v=a[i][j]
                a[i]=[x-v*y for x,y in zip(a[i],a[j])]
    return [row[-1] for row in a]


def errors(cell,q,target):
    cell.check_target(target)
    a,b=cell.tcp,target
    tf=cell.fk(q)
    dp=sub(point(tf[a["frame"]],vec(a["point_mm"])),point(tf[b["frame"]],vec(b["point_mm"])))
    da,db=mv(tf[a["frame"]][0],unit(a["axis"])),mv(tf[b["frame"]][0],unit(b["axis"]))
    angle=math.degrees(math.acos(max(-1.,min(1.,dot(da,db)))))
    return dp,sub(da,db),angle


def solve_target(cell, previous, target, dt, tries=12, iterations=100):
    if not cell.tcp or dt<=0:
        raise ValueError("TCP and positive segment time required")
    cell.check_target(target)
    pt,at=number(target["position_tolerance_mm"]),number(target["angle_tolerance_deg"])
    if not (pt>0 and 0<at<=180):
        raise ValueError("Positive finite position and angle tolerances required")
    bounds={}
    for name,j in cell.joints.items():
        lo,hi=j["limits"]
        d=dt*j["max_speed"]
        lo,hi=max(lo,previous[name]-d),min(hi,previous[name]+d)
        if lo>hi:
            raise ValueError("Initial state violates reachable bounds")
        bounds[name]=(lo,hi)
    free=[k for k,(lo,hi) in bounds.items() if hi-lo>EPS]
    if len(free)>20:
        raise ValueError("Numerical IK supports at most 20 free joints")
    fixed={k:lo for k,(lo,hi) in bounds.items() if k not in free}
    def unpack(u):
        q=dict(fixed)
        q.update({k:bounds[k][0]+v*(bounds[k][1]-bounds[k][0]) for k,v in zip(free,u)})
        return q
    angular_chord=2*math.sin(math.radians(at)/2)
    def residual(u):
        dp,da,_=errors(cell,unpack(u),target)
        return [x/pt for x in dp]+[x/angular_chord for x in da]
    def score(r):
        return dot(r,r)
    def accept(u):
        q=unpack(u)
        dp,_,angle=errors(cell,q,target)
        if norm(dp)<=pt+EPS and angle<=at+EPS:
            return q
        return None
    seed=[max(0.,min(1.,(previous[k]-bounds[k][0])/(bounds[k][1]-bounds[k][0]))) for k in free]
    rng=random.Random(0)
    starts=[seed,[.5]*len(free)]+[[rng.random() for _ in free] for _ in range(max(0,tries-2))]
    candidates=[]
    for start in starts[:tries]:
        u=list(start)
        damping=1e-3
        for _ in range(iterations):
            q=accept(u)
            if q is not None:
                break
            if not free:
                break
            res=residual(u)
            cols=[]
            for j,v in enumerate(u):
                lo,hi=max(0.,v-1e-5),min(1.,v+1e-5)
                ul,uh=list(u),list(u)
                ul[j],uh[j]=lo,hi
                cols.append([(a-b)/(hi-lo) for a,b in zip(residual(uh),residual(ul))])
            h=[[dot(a,b)+(damping if i==j else 0.) for j,b in enumerate(cols)] for i,a in enumerate(cols)]
            try:
                step=linear_solve(h,[-dot(a,res) for a in cols])
            except ValueError:
                break
            updated=False
            for f in (1.,.5,.25,.1,.03):
                candidate=[max(0.,min(1.,x+f*d)) for x,d in zip(u,step)]
                if score(residual(candidate))<score(res)-1e-12:
                    u=candidate
                    damping=max(1e-9,damping*.3)
                    updated=True
                    break
            if not updated:
                damping*=10
                if damping>1e9:
                    break
        q=accept(u)
        if q is not None:
            motion=sum(((q[k]-previous[k])/max(bounds[k][1]-bounds[k][0],EPS))**2 for k in free)
            candidates.append((motion,q))
    return [q for _,q in sorted(candidates,key=lambda x:x[0])]


def plan(spec):
    cell=Cell(spec)
    start=spec["initial_state"]
    t=number(start["t_s"])
    q={k:number(v) for k,v in start["q"].items()}
    cell.fk(q)
    if t<0 or any(not j["limits"][0]<=q[k]<=j["limits"][1] for k,j in cell.joints.items()):
        raise ValueError("Invalid initial time or joint state")
    waypoints=[{"t_s":t,"q":q}]
    rejected=[]
    targets=spec["targets"]
    if not targets or len(targets)>500:
        raise ValueError("Target count outside supported range")
    for i,item in enumerate(targets):
        end=number(item["t_s"])
        target=item["target"]
        if end<=t:
            raise ValueError("Target times must increase")
        candidates=solve_target(cell,q,target,end-t)
        chosen=None
        for candidate in candidates:
            check=cell.segment(q,candidate,t,end)
            if check["status"]=="PASS":
                chosen=candidate
                break
        if chosen is None:
            rejected.append({"index":i,"t_s":end,"ik_candidates":len(candidates),
                             "reason":"No candidate with certified proxy clearance and waypoint tolerances; not proof of infeasibility"})
            break
        q,t=chosen,end
        waypoints.append({"t_s":t,"q":q,"weld_target":target})
    audit=Cell(dict(spec,waypoints=waypoints)).audit()
    return {"candidate_status":"UNKNOWN" if rejected else "CANDIDATE",
            "waypoints":waypoints,"unresolved_targets":rejected,"audit":audit,
            "engineering_status":"UNKNOWN",
            "limitations":["Local numerical point + axis IK; free roll not constrained",
                           "Fixed target times; no global planning or interpolation of weld pose between targets",
                           "Proxy coverage unverified; no controller-ready program or safety validation"]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene",type=Path)
    args=p.parse_args()
    try:
        raw=args.scene.read_bytes()
        result=plan(json.loads(raw))
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
        return 2 if result["candidate_status"]=="UNKNOWN" else 0
    except (OSError,ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:
        print(json.dumps({"engineering_status":"UNKNOWN","error":str(e)},ensure_ascii=False))
        return 3


if __name__=="__main__":
    sys.exit(main())
