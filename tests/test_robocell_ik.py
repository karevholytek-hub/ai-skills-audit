import json
import math
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from robocell_ik import plan


class IKTests(unittest.TestCase):
    def setUp(self):
        self.s=json.loads((ROOT/"knowledge/robocell/example-scene.json").read_text(encoding="utf-8"))
        self.s["initial_state"]={"t_s":0,"q":{"J1":0}}
        self.s["targets"]=[{"t_s":2,"target":{"frame":"world","point_mm":[0,100,0],"axis":[0,1,0],
                                               "position_tolerance_mm":0.1,"angle_tolerance_deg":0.1}}]

    def test_revolute_target(self):
        r=plan(self.s)
        self.assertEqual(r["candidate_status"],"CANDIDATE")
        self.assertAlmostEqual(r["waypoints"][-1]["q"]["J1"],math.pi/2,places=2)
        self.assertEqual(r["audit"]["weld_waypoint_check"],"PASS")
        self.assertEqual(r["engineering_status"],"UNKNOWN")

    def test_impossible_target_not_false_pass(self):
        self.s["targets"][0]["target"]["point_mm"]=[0,1000,0]
        self.assertEqual(plan(self.s)["candidate_status"],"UNKNOWN")

    def test_collision_blocks_candidate(self):
        self.s["frames"][2]["origin_mm"]=[70.710678,70.710678,0]
        self.assertEqual(plan(self.s)["candidate_status"],"UNKNOWN")


if __name__=="__main__":
    unittest.main()
