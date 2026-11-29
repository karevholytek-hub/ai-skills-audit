import hashlib
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from robocell_assets import check
from robocell_cad import inspect_step,roundtrip,static_clearance


class AssetTests(unittest.TestCase):
    def test_hash_and_missing(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            p=root/"asset.step"
            p.write_bytes(b"synthetic")
            row={"id":"a","manufacturer":"fixture","model":"test","revision":"1","source":"synthetic",
                 "usage_rights":"test only","asset_kind":"parametric","coordinate_frame":"world",
                 "units":"mm","bbox_mm":[1,2,3],"path":"asset.step","sha256":hashlib.sha256(b"synthetic").hexdigest()}
            spec={"schema":"robocell-assets-1","assets":[row]}
            self.assertEqual(check(spec,root)["manifest_status"],"PASS")
            p.write_bytes(b"changed")
            self.assertIn("HASH_MISMATCH",check(spec,root)["assets"][0]["issues"])
            p.unlink()
            self.assertIn("FILE_MISSING",check(spec,root)["assets"][0]["issues"])

    def test_path_escape_and_placeholder(self):
        with tempfile.TemporaryDirectory() as t:
            row={"id":"a","path":"../other.step","asset_kind":"placeholder"}
            result=check({"schema":"robocell-assets-1","assets":[row]},Path(t))
            self.assertIn("UNSAFE_PATH",result["assets"][0]["issues"])
            self.assertIn("PLACEHOLDER_NOT_VENDOR_GEOMETRY",result["assets"][0]["issues"])


@unittest.skipUnless(importlib.util.find_spec("cadquery"),"CadQuery runtime not installed")
class CadTests(unittest.TestCase):
    def test_step_roundtrip_and_brep_intersections(self):
        import cadquery as cq
        with tempfile.TemporaryDirectory() as t:
            d=Path(t)
            for name,x in [("base",0),("clear",15),("overlap",7),("contained",0)]:
                sh=(cq.Workplane("XY").box(2,2,2) if name=="contained" else cq.Workplane("XY").box(10,20,30)).translate((x,0,0))
                cq.exporters.export(sh,str(d/(name+".step")))
            a=d/"base.step"
            self.assertAlmostEqual(inspect_step(a)["volume_mm3"],6000)
            self.assertEqual(roundtrip(a)["aggregate_geometry_status"],"PASS")
            clear=static_clearance(a,d/"clear.step",1)
            self.assertEqual(clear["static_geometry_status"],"PASS")
            self.assertAlmostEqual(clear["distance_mm"],5)
            overlap=static_clearance(a,d/"overlap.step",1)
            self.assertEqual(overlap["static_geometry_status"],"FAIL")
            self.assertAlmostEqual(overlap["intersection_volume_mm3"],1800)
            contained=static_clearance(a,d/"contained.step",1)
            self.assertEqual(contained["static_geometry_status"],"FAIL")
            self.assertAlmostEqual(contained["intersection_volume_mm3"],8)


if __name__=="__main__":
    unittest.main()
