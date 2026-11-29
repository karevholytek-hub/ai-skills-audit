#!/usr/bin/env python3
"""Offline robocell concept checks. No robot controller connection or motion commands."""
import argparse
import hashlib
import itertools
import json
import math
from pathlib import Path
import sys

EPS = 1e-9
IDENTITY = ((1., 0., 0.), (0., 1., 0.), (0., 0., 1.))
MAX_DEPTH = 12
MAX_INTERVALS = 100000


def number(x):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError("Expected finite number")
    return float(x)


def vec(x):
    if not isinstance(x, (list, tuple)) or len(x) != 3:
        raise ValueError("Expected three coordinates")
    return tuple(number(y) for y in x)


def plus(a, b):
    return tuple(x + y for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def norm(a):
    return math.sqrt(dot(a, a))


def scale(a, s):
    return tuple(x*s for x in a)


def unit(a):
    a = vec(a)
    n = norm(a)
    if n <= EPS:
        raise ValueError("Zero direction")
    return scale(a, 1/n)


def mv(m, v):
    return tuple(dot(row, v) for row in m)


def mm(a, b):
    return tuple(tuple(dot(row, col) for col in zip(*b)) for row in a)


def rotation(axis, q):
    x, y, z = axis
    c, s, d = math.cos(q), math.sin(q), 1-math.cos(q)
    return ((c+x*x*d, x*y*d-z*s, x*z*d+y*s),
            (y*x*d+z*s, c+y*y*d, y*z*d-x*s),
            (z*x*d-y*s, z*y*d+x*s, c+z*z*d))


def rpy(angles):
    r, p, y = vec(angles)
    return mm(mm(rotation((0,0,1), y), rotation((0,1,0), p)), rotation((1,0,0), r))


def compose(a, b):
    return mm(a[0], b[0]), plus(a[1], mv(a[0], b[1]))


def point(tf, p):
    return plus(tf[1], mv(tf[0], p))


def unique(items, key="id"):
    out = {}
    for row in items:
        name = row[key]
        if not isinstance(name, str) or not name or name in out:
            raise ValueError("Empty or duplicate ID")
        out[name] = row
    return out


class Cell:
    def __init__(self, spec):
        if spec.get("schema") != "robocell-1" or spec.get("units") != {"length":"mm","angle":"rad","time":"s"}:
            raise ValueError("Explicit robocell-1 units mm/rad/s required")
        self.spec = spec
        self.frames = unique(spec["frames"])
        if not self.frames or len(self.frames) > 200:
            raise ValueError("Frame count outside supported range")
        self.joints = {}
        self.parents = {}
        for name, frame in self.frames.items():
            parent = frame.get("parent")
            if parent is not None and parent not in self.frames:
                raise ValueError("Unknown parent")
            self.parents[name] = parent
            vec(frame["origin_mm"])
            vec(frame.get("rpy_rad", [0,0,0]))
            j = frame.get("joint")
            if j:
                if j["id"] in self.joints or j["type"] not in ("revolute","prismatic"):
                    raise ValueError("Duplicate or unsupported joint")
                unit(j["axis"])
                lo, hi = map(number, j["limits"])
                if lo > hi or number(j["max_speed"]) <= 0:
                    raise ValueError("Invalid joint limits/speed")
                self.joints[j["id"]] = j
        self.chains = {n:self.chain(n) for n in self.frames}
        self.spheres = unique(spec["collision_spheres"])
        if len(self.spheres) > 500:
            raise ValueError("Too many collision spheres")
        for s in self.spheres.values():
            if s["frame"] not in self.frames or number(s["radius_mm"]) <= 0:
                raise ValueError("Invalid collision sphere")
            vec(s["center_mm"])
        self.margin = number(spec.get("clearance_mm", 0))
        if self.margin < 0:
            raise ValueError("Negative clearance")
        self.allowed = set()
        for row in spec.get("allowed_contacts", []):
            a, b = row["pair"]
            if a == b or a not in self.spheres or b not in self.spheres or not row.get("reason"):
                raise ValueError("Allowed contact requires valid pair and reason")
            self.allowed.add(frozenset((a,b)))
        self.pairs = [(a,b) for a,b in itertools.combinations(self.spheres, 2)
                      if self.spheres[a]["frame"] != self.spheres[b]["frame"]
                      and frozenset((a,b)) not in self.allowed]
        self.tcp = spec.get("tcp")
        if self.tcp:
            self.check_target(self.tcp)

    def chain(self, n):
        chain = []
        while n is not None:
            if n in chain:
                raise ValueError("Cyclic frame tree")
            chain.append(n)
            n = self.parents[n]
        return list(reversed(chain))

    def check_target(self, t):
        if t["frame"] not in self.frames:
            raise ValueError("Unknown target frame")
        vec(t["point_mm"])
        unit(t["axis"])

    def fk(self, q):
        if set(q) != set(self.joints):
            raise ValueError("Joint state must contain exactly all declared joints")
        q = {k:number(v) for k,v in q.items()}
        result = {}
        for chain in self.chains.values():
            for n in chain:
                if n in result:
                    continue
                f = self.frames[n]
                base = (rpy(f.get("rpy_rad", [0,0,0])), vec(f["origin_mm"]))
                j = f.get("joint")
                if j:
                    a, v = unit(j["axis"]), q[j["id"]]
                    motion = (rotation(a,v), (0.,0.,0.)) if j["type"] == "revolute" else (IDENTITY, scale(a,v))
                    base = compose(base, motion)
                parent = self.parents[n]
                result[n] = compose(result[parent], base) if parent is not None else base
        return result

    def centers(self, q):
        tf = self.fk(q)
        return {n:point(tf[s["frame"]], vec(s["center_mm"])) for n,s in self.spheres.items()}

    def gap(self, centers, a, b):
        return norm(sub(centers[a], centers[b])) - self.spheres[a]["radius_mm"] - self.spheres[b]["radius_mm"]

    def travel_bound(self, sphere, q0, q1):
        # Path-length upper bound for a center on a serial tree chain under linear joint interpolation.
        s = self.spheres[sphere]
        remaining = norm(vec(s["center_mm"]))
        bound = 0.
        for n in reversed(self.chains[s["frame"]]):
            f = self.frames[n]
            j = f.get("joint")
            if j:
                a, b = q0[j["id"]], q1[j["id"]]
                if j["type"] == "revolute":
                    bound += abs(b-a)*remaining
                else:
                    bound += abs(b-a)
                    remaining += max(abs(a), abs(b))
            remaining += norm(vec(f["origin_mm"]))
        return bound

    def segment(self, q0, q1, t0, t1):
        # Adaptive conservative bound over the *continuous linear joint path*, not just keyframes.
        # A conservative sphere envelope can flag false positives; unverified coverage remains UNKNOWN.
        if not self.pairs:
            return {"status":"UNKNOWN","reason":"No distinct unexcluded sphere pairs"}
        cache = {}
        def at(u):
            if u not in cache:
                cache[u] = self.centers({k:q0[k]+(q1[k]-q0[k])*u for k in q0})
            return cache[u]
        speeds = {n:self.travel_bound(n,q0,q1) for n in self.spheres}
        stack = [(0.,1.,0,self.pairs)]
        unresolved = 0
        tested = 0
        closest = math.inf
        while stack:
            lo, hi, depth, pairs = stack.pop()
            tested += 1
            if tested > MAX_INTERVALS:
                return {"status":"UNKNOWN","reason":"Interval budget exceeded","intervals":tested}
            c0,c1 = at(lo),at(hi)
            need = []
            for a,b in pairs:
                g0,g1 = self.gap(c0,a,b),self.gap(c1,a,b)
                closest = min(closest,g0,g1)
                for u,g in ((lo,g0),(hi,g1)):
                    if g <= self.margin+EPS:
                        return {"status":"FAIL","kind":"PROXY_CLEARANCE_VIOLATION","pair":[a,b],
                                "time_s":t0+(t1-t0)*u,"gap_mm":g,"required_mm":self.margin,"intervals":tested}
                lower = min(g0,g1) - (speeds[a]+speeds[b])*(hi-lo)/2
                if lower <= self.margin+EPS:
                    need.append((a,b))
            if need:
                if depth >= MAX_DEPTH:
                    unresolved += len(need)
                else:
                    mid = (lo+hi)/2
                    stack.extend([(mid,hi,depth+1,need),(lo,mid,depth+1,need)])
        return {"status":"UNKNOWN" if unresolved else "PASS","scope":"sphere proxies / linear interpolation only",
                "unresolved_intervals":unresolved,"minimum_sampled_gap_mm":closest,"intervals":tested}

    def audit(self):
        waypoints = self.spec["waypoints"]
        if not waypoints or len(waypoints) > 10000:
            raise ValueError("Waypoint count outside supported range")
        issues, segments, welds = [], [], []
        previous = None
        for w in waypoints:
            t, q = number(w["t_s"]), {k:number(v) for k,v in w["q"].items()}
            tf = self.fk(q)
            if t < 0 or previous and t <= previous[0]:
                raise ValueError("Times must be nonnegative and strictly increasing")
            for name,j in self.joints.items():
                lo,hi = j["limits"]
                if not lo-EPS <= q[name] <= hi+EPS:
                    issues.append({"kind":"JOINT_LIMIT","joint":name,"time_s":t,"value":q[name],"limits":[lo,hi]})
                if previous:
                    speed = abs(q[name]-previous[1][name])/(t-previous[0])
                    if speed > j["max_speed"]+EPS:
                        issues.append({"kind":"JOINT_SPEED","joint":name,"time_s":t,"speed":speed,"limit":j["max_speed"]})
            target = w.get("weld_target")
            if target:
                if not self.tcp:
                    raise ValueError("Weld target without TCP")
                self.check_target(target)
                a,b = self.tcp,target
                pa,pb = point(tf[a["frame"]],vec(a["point_mm"])),point(tf[b["frame"]],vec(b["point_mm"]))
                da,db = mv(tf[a["frame"]][0],unit(a["axis"])),mv(tf[b["frame"]][0],unit(b["axis"]))
                error = norm(sub(pa,pb))
                angle = math.degrees(math.acos(max(-1.,min(1.,dot(da,db)))))
                tol,atol = number(b["position_tolerance_mm"]),number(b["angle_tolerance_deg"])
                if tol < 0 or not 0 <= atol <= 180:
                    raise ValueError("Invalid weld tolerance")
                welds.append({"time_s":t,"position_error_mm":error,"axis_error_deg":angle,
                              "status":"PASS" if error <= tol+EPS and angle <= atol+EPS else "FAIL"})
            if previous:
                segments.append(self.segment(previous[1],q,previous[0],t))
            previous = (t,q)
        if len(waypoints)==1:
            segments.append(self.segment(previous[1],previous[1],previous[0],previous[0]))
        return {"joint_check":"FAIL" if issues else "PASS","joint_issues":issues,
                "proxy_check":"FAIL" if any(x["status"]=="FAIL" for x in segments) else
                "UNKNOWN" if any(x["status"]=="UNKNOWN" for x in segments) else "PASS",
                "proxy_segments":segments,"weld_waypoint_check":"FAIL" if any(x["status"]=="FAIL" for x in welds)
                else "PASS" if welds else "UNKNOWN","weld_waypoints":welds,
                "engineering_status":"UNKNOWN",
                "limitations":["Sphere envelope coverage and asset provenance not independently verified",
                               "Weld checked only at declared waypoints; no continuous process proof",
                               "No acceleration, jerk, singularity, payload, cable, controller or safety validation",
                               "No IK or autonomous trajectory generation; audits supplied joint path only"]}


def schedule(operations):
    # Deterministic feasible list scheduling. No claim of optimality; supplied durations are assumptions.
    ops = unique(operations)
    done, busy = {}, {}
    pending = list(ops)
    while pending:
        ready = next((n for n in pending if all(x in done for x in ops[n].get("after",[]))),None)
        if ready is None:
            raise ValueError("Cyclic or unknown operation dependency")
        o = ops[ready]
        duration = number(o["duration_s"])
        resources = o.get("resources",[])
        if duration <= 0 or not isinstance(resources,list) or any(not isinstance(x,str) or not x for x in resources) or len(set(resources))!=len(resources):
            raise ValueError("Invalid operation duration/resources")
        start = max([0.] + [done[x]["end_s"] for x in o.get("after",[])] + [busy.get(x,0.) for x in resources])
        end = start+duration
        done[ready] = {"id":ready,"start_s":start,"end_s":end,"resources":resources}
        for res in resources:
            busy[res]=end
        pending.remove(ready)
    return {"operations":list(done.values()),"cycle_s":max([0.]+[x["end_s"] for x in done.values()]),
            "status":"ESTIMATE","method":"feasible list scheduling, not optimal; supplied durations"}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("scene",type=Path)
    args=p.parse_args(argv)
    try:
        raw=args.scene.read_bytes()
        if len(raw)>10*1024*1024:
            raise ValueError("Scene too large")
        spec=json.loads(raw)
        result=Cell(spec).audit()
        if "operations" in spec:
            result["cycle"]=schedule(spec["operations"])
        result["input_sha256"]=hashlib.sha256(raw).hexdigest()
        print(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False))
        return 1 if "FAIL" in (result["joint_check"],result["proxy_check"],result["weld_waypoint_check"]) else 2
    except (OSError,ValueError,KeyError,TypeError,OverflowError,AttributeError) as exc:
        print(json.dumps({"engineering_status":"UNKNOWN","error":str(exc)},ensure_ascii=False))
        return 3


if __name__=="__main__":
    sys.exit(main())
