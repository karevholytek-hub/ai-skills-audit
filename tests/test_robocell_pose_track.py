import json
import math
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from robocell_pose_track import export_track, three_matrix
from robocell_core import IDENTITY


class TrackTests(unittest.TestCase):
    def test_basis_units_and_columns(self):
        m=three_matrix((IDENTITY,(1000.,2000.,3000.)))
        self.assertEqual(m,[1.,0.,0.,0.,0.,1.,0.,0.,0.,0.,1.,0.,1.,3.,-2.,1.])

    def test_waypoints_and_samples(self):
        s=json.loads((ROOT/"knowledge/robocell/example-scene.json").read_text(encoding="utf-8"))
        t=export_track(s,2)
        self.assertEqual([x["t_s"] for x in t["samples"]],[0,0.5,1,1.5,2])
        self.assertAlmostEqual(t["samples"][2]["q"]["J1"],math.pi/4)
        m=t["samples"][-1]["world_matrix_column_major_m"]["arm"]
        self.assertAlmostEqual(m[0],0,places=6)
        self.assertAlmostEqual(m[2],-1,places=6)
        self.assertEqual(t["engineering_status"],"UNKNOWN")


if __name__=="__main__":
    unittest.main()
