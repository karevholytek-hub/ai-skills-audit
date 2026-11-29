import contextlib
import io
import pathlib
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
import pptx_visual_regression as qa

P = qa.NS["p"]
A = qa.NS["a"]
R = qa.NS["r"]
PK = qa.PKG[1:-1]


def make_deck(path, pages):
    # Minimal synthetic OOXML fixture for the reader, not a renderable slide deck.
    with zipfile.ZipFile(path, "w") as z:
        ids = "".join(f'<p:sldId id="{256+i}" r:id="rId{i}"/>' for i in range(len(pages)))
        z.writestr("ppt/presentation.xml", f'<p:presentation xmlns:p="{P}" xmlns:r="{R}"><p:sldIdLst>{ids}</p:sldIdLst><p:sldSz cx="100000" cy="80000"/></p:presentation>')
        rels = "".join(f'<Relationship Id="rId{i}" Target="slides/slide{i+7}.xml"/>' for i in range(len(pages)))
        z.writestr("ppt/_rels/presentation.xml.rels", f'<Relationships xmlns="{PK}">{rels}</Relationships>')
        for i, images in enumerate(pages):
            pics, rels = [], []
            for j, (blob, w, h, crop) in enumerate(images):
                name = f"image-{i}-{j}.bin"
                z.writestr("ppt/media/" + name, blob)
                rels.append(f'<Relationship Id="rId{j}" Target="../media/{name}"/>')
                pics.append(f'<p:pic><p:nvPicPr><p:cNvPr id="{j+2}" name="Picture {j}"/></p:nvPicPr><p:blipFill><a:blip r:embed="rId{j}"/><a:srcRect l="{crop}"/></p:blipFill><p:spPr><a:xfrm><a:ext cx="{w}" cy="{h}"/></a:xfrm></p:spPr></p:pic>')
            z.writestr(f"ppt/slides/slide{i+7}.xml", f'<p:sld xmlns:p="{P}" xmlns:a="{A}" xmlns:r="{R}"><p:cSld><p:spTree>{"".join(pics)}</p:spTree></p:cSld></p:sld>')
            z.writestr(f"ppt/slides/_rels/slide{i+7}.xml.rels", f'<Relationships xmlns="{PK}">{"".join(rels)}</Relationships>')


class TestRegression(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.a = pathlib.Path(self.tmp.name) / "a.pptx"
        self.b = pathlib.Path(self.tmp.name) / "b.pptx"
        self.photo = (b"photo", 200, 100, 0)
        self.logo = (b"logo", 100, 100, 0)
        make_deck(self.a, [[self.photo, self.logo]])

    def run_compare(self, pages, keep=("s1:p1", "s1:p2"), maximum=None):
        make_deck(self.b, pages)
        return qa.compare(qa.inspect(self.a), qa.inspect(self.b), list(keep), maximum)

    def test_preserved_reordered_and_scaled(self):
        r = self.run_compare([[], [self.logo, (b"photo", 400, 200, 0)]])
        self.assertEqual(r["status"], "PASS")
        self.assertEqual(r["checks"][0]["target"], "s2:p2")

    def test_missing_and_reencoded_require_review(self):
        self.assertEqual(self.run_compare([[self.logo]])["status"], "REVIEW")
        self.assertEqual(self.run_compare([[(b"reencoded", 200, 100, 0), self.logo]])["status"], "REVIEW")

    def test_distortion_and_crop(self):
        for photo in [(b"photo", 100, 100, 0), (b"photo", 200, 100, 5000)]:
            self.assertEqual(self.run_compare([[photo, self.logo]])["status"], "REVIEW")

    def test_max_slides(self):
        self.assertEqual(self.run_compare([[self.photo, self.logo], []], maximum=1)["status"], "FAIL")

    def test_duplicate_not_reused(self):
        make_deck(self.a, [[self.photo, self.photo]])
        self.assertEqual(self.run_compare([[self.photo]])["status"], "REVIEW")

    def test_unknown_keep(self):
        with self.assertRaises(ValueError):
            self.run_compare([[self.photo]], keep=("s9:p1",))

    def test_cli_read_only_and_exit_codes(self):
        make_deck(self.b, [[self.logo]])
        saved = self.b.read_bytes()
        with contextlib.redirect_stdout(io.StringIO()):
            code = qa.main(["compare", str(self.a), str(self.b), "--keep", "s1:p1"])
        self.assertEqual(code, 2)
        self.assertEqual(saved, self.b.read_bytes())

    def test_shipped_templates_parse(self):
        root = pathlib.Path(__file__).resolve().parents[1]
        for name in ("Robot_Cell_Proposal_Template.pptx", "Laser_Machine_Proposal_Commercial.pptx"):
            path = root / "knowledge" / "kp" / "templates" / name
            with self.subTest(name=name):
                deck = qa.inspect(path)
                self.assertGreater(deck["slide_count"], 0)
                self.assertIsNotNone(deck["slide_size_emu"])


if __name__ == "__main__":
    unittest.main()
