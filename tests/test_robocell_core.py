import copy
import json
import math
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from robocell_core import Cell, schedule, point


class RobocellTests(unittest.TestCase):
    def setUp(self):
        self.s=json.loads((ROOT/"knowledge/robocell/example-scene.json").read_text(encoding="utf-8"))

    def test_fk_and_weld(self):
        c=Cell(self.s)
        tf=c.fk({"J1":math.pi/2})
        p=point(tf["arm"],(100,0,0))
        self.assertAlmostEqual(p[0],0)
        self.assertAlmostEqual(p[1],100)
        result=c.audit()
        self.assertEqual(result["proxy_check"],"PASS")
        self.assertEqual(result["weld_waypoint_check"],"PASS")
        self.assertEqual(result["engineering_status"],"UNKNOWN")

    def test_midpoint_collision_despite_clear_endpoints(self):
        self.s["frames"][2]["origin_mm"]=[0,100,0]
        self.s["waypoints"][1]["q"]["J1"]=math.pi
        c=Cell(self.s)
        for q in (0,math.pi):
            self.assertGreater(c.gap(c.centers({"J1":q}),"arm_tip_envelope","fixture_envelope"),5)
        result=c.audit()
        self.assertEqual(result["proxy_check"],"FAIL")
        self.assertAlmostEqual(result["proxy_segments"][0]["time_s"],1.)

    def test_joint_limit_and_speed(self):
        self.s["waypoints"][1]["q"]["J1"]=4
        self.s["waypoints"][1]["t_s"]=0.5
        result=Cell(self.s).audit()
        self.assertEqual({i["kind"] for i in result["joint_issues"]},{"JOINT_LIMIT","JOINT_SPEED"})

    def test_prismatic_and_moving_target(self):
        self.s["frames"][2]["joint"]={"id":"L","type":"prismatic","axis":[1,0,0],"limits":[0,100],"max_speed":100}
        for w in self.s["waypoints"]:
            w["q"]["L"]=0
        c=Cell(self.s)
        self.assertEqual(point(c.fk({"J1":0,"L":50})["fixture"],(0,0,0)),(350.,0.,0.))

    def test_self_collision_not_blanket_ignored(self):
        self.s["collision_spheres"].append({"id":"base","frame":"world","center_mm":[100,0,0],"radius_mm":10})
        self.assertEqual(Cell(self.s).audit()["proxy_check"],"FAIL")

    def test_no_pairs_is_unknown(self):
        self.s["allowed_contacts"]=[{"pair":["arm_tip_envelope","fixture_envelope"],"reason":"synthetic exclusion"}]
        self.assertEqual(Cell(self.s).audit()["proxy_check"],"UNKNOWN")

    def test_invalid_inputs(self):
        for change in ("units","cycle","missing_joint","nan"):
            s=copy.deepcopy(self.s)
            if change=="units": s["units"]["length"]="m"
            if change=="cycle": s["frames"][0]["parent"]="arm"
            if change=="missing_joint": s["waypoints"][0]["q"]={}
            if change=="nan": s["frames"][1]["origin_mm"][0]=float("nan")
            with self.subTest(change=change),self.assertRaises(ValueError):
                Cell(s).audit()

    def test_cycle_parallel(self):
        r=schedule(self.s["operations"])
        self.assertEqual(r["cycle_s"],43)
        self.assertEqual(r["operations"][0]["start_s"],r["operations"][1]["start_s"])
        self.assertEqual(r["status"],"ESTIMATE")

    def test_cycle_exclusive_resource(self):
        r=schedule([{"id":"a","duration_s":5,"resources":["robot"]},{"id":"b","duration_s":7,"resources":["robot"]}])
        self.assertEqual(r["cycle_s"],12)
        with self.assertRaises(ValueError):
            schedule([{"id":"a","duration_s":1,"after":["a"]}])


if __name__=="__main__":
    unittest.main()
