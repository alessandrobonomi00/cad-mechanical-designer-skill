"""Run: python -m unittest discover tests"""
import contextlib
import io
import math
import pathlib
import re
import shlex
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import mech  # noqa: E402


def run(line):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = mech.main(shlex.split(line))
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue(), err.getvalue()


def rows(text):
    table = [l.strip("| ").split(" | ") for l in text.splitlines() if l.startswith("| ")][1:]
    return {r[0]: (float(r[3].split()[0]), r[5].split()[0], r[6]) for r in table}


class Sections(unittest.TestCase):
    def test_round(self):
        s = mech.Section("round:20")
        self.assertAlmostEqual(s.Ix, 7853.98, 1)
        self.assertAlmostEqual(s.Wt, math.pi * 20**3 / 16, 6)

    def test_catalogue_ipe200_without_root_radii(self):
        s = mech.Section("I:100,200,5.6,8.5")
        self.assertAlmostEqual(s.Ix / 1943e4, 1, delta=0.06)  # catalogue includes radii
        self.assertLess(s.Ix, 1943e4)

    def test_solid_limits(self):
        # Hollow sections with an almost closed hole approach the solid section.
        box, rect = mech.Section("box:20,40,9.9999"), mech.Section("rect:20,40")
        self.assertAlmostEqual(box.Ix / rect.Ix, 1, 3)
        self.assertAlmostEqual(box.av / rect.av, 1, 3)
        tube, rod = mech.Section("tube:20,9.9999"), mech.Section("round:20")
        self.assertAlmostEqual(tube.av / rod.av, 1, 3)

    def test_square_torsion(self):
        s = mech.Section("rect:10,10")
        self.assertAlmostEqual(s.J / 1e4, 0.1406, 2)
        self.assertAlmostEqual(s.Wt / 1e3, 0.208, 2)


class Checks(unittest.TestCase):
    def test_beam(self):
        base = "beam --force 1000 --length 500 --section rect:20,40 --E 210000 --Sy 235 --sf 1.5 --max_defl 2"
        _, out, _ = run(base + " --case cantilever-end")
        r = rows(out)
        self.assertAlmostEqual(r["bending"][0], 93.75, 1)
        self.assertAlmostEqual(r["shear"][0], 1.875, 2)
        self.assertAlmostEqual(r["deflection"][0], 1.860, 2)
        self.assertIn("RESULT: OK", out)
        self.assertIn("RESULT: NO", run(base.replace("1.5", "3") + " --case cantilever-end")[1])
        r = rows(run(base + " --case simple-udl")[1])
        self.assertAlmostEqual(r["bending"][0], 11.72, 1)

    def test_combined(self):
        r = rows(run("stress --section round:30 --bending 200000 --torque 300000 --Sy 355 --sf 2")[1])
        self.assertAlmostEqual(r["combined stress"][0], 32 / (math.pi * 27000)
                               * math.sqrt(2e5**2 + 0.75 * 3e5**2), 0)

    def test_torsion(self):
        r = rows(run("torsion --section round:20 --torque 100000 --length 1000 --G 81000 --Sy 355 --sf 2 --max_twist 5")[1])
        self.assertAlmostEqual(r["torsion"][0], 63.66, 1)
        self.assertAlmostEqual(r["twist"][0], 4.503, 2)

    def test_buckling(self):
        base = "buckling --section round:20 --ends pinned-pinned --E 210000 --Sy 235 --sf 3 --force 1000 --length "
        out = run(base + "1000")[1]
        self.assertIn("Euler", out)
        self.assertAlmostEqual(float(rows(out)["buckling (Euler)"][1]), 16.28, 1)
        self.assertIn("Johnson", run(base + "200")[1])

    def test_fatigue(self):
        r = rows(run("fatigue --smax 100 --smin=-100 --Kf 1.5 --Se 200 --Su 600 --Sy 355 --sf 1.3")[1])
        self.assertAlmostEqual(r["fatigue (Goodman)"][0], 0.75, 3)

    def test_bolt(self):
        code, out, _ = run("bolt --size 10 --grade 8.8 --tension 2000 --shear 500 --mu 0.12 --sf 1.5")
        self.assertIn("preload=25980", out)
        self.assertIn("torque=51.97 Nm", out)
        self.assertAlmostEqual(float(rows(out)["joint separation"][1]), 9.744, 2)
        self.assertAlmostEqual(float(rows(out)["joint slip"][1]), 0.12 * (19488 - 2000) / 500, 2)
        lost = run("bolt --size 5 --grade 8.8 --tension 9000 --shear 500 --mu 0.12 --sf 1.5")[1]
        self.assertEqual(rows(lost)["joint slip"][1:], ("0", "NO"))

    def test_bolt_share(self):
        out = run("bolt --size 10 --grade 8.8 --tension 4000 --share 0.25 --sf 1.5")[1]
        self.assertAlmostEqual(float(rows(out)["bolt yield"][1]), 4.64, 2)

    def test_boltgroup(self):
        square = 'boltgroup --points "0,0;100,0;0,80;100,80" '
        out = run(square + "--shear_y=-500 --moment_x 150000 --tension 400")[1]
        self.assertIn("--tension 1038 --shear 125", out)
        out = run(square + "--torque 164000")[1]  # T*r/sum(r^2), r = 64.03, sum = 16400
        self.assertIn("--shear 640.3", out)

    def test_pin(self):
        r = rows(run("pin --force 10000 --pin 12 --planes 2 --thickness 10 --width 40 --edge 20 --fork 6 --gap 1 --Sy_pin 640 --Sy 355 --sf 1.5")[1])
        self.assertAlmostEqual(r["pin shear"][0], 44.21, 1)
        self.assertAlmostEqual(r["pin bending"][0], 191.6, 0)
        self.assertAlmostEqual(r["plate bearing"][0], 83.33, 1)
        self.assertAlmostEqual(r["plate net tension"][0], 35.71, 1)
        self.assertAlmostEqual(r["plate tear-out"][0], 35.71, 1)

    def test_weld(self):
        r = rows(run("weld --force 10000 --moment 500000 --count 2 --length 58 --throat 4 --distance 50 --Su 360 --beta 0.8 --sf 1.25")[1])
        self.assertAlmostEqual(r["fillet weld"][0], (100 + 200) / 4, 2)

    def test_thermal_and_stack(self):
        self.assertAlmostEqual(rows(run("thermal --alpha 12e-6 --length 1000 --dT 50 --gap 1")[1])["thermal growth"][0], 0.6, 6)
        out = run("stack --dims=50:0.1,-49.5:0/-0.2 --min 0.4 --max 0.8")[1]
        self.assertIn("RESULT: OK", out)
        self.assertIn("| 0.4000 to 0.8000 mm |", out)
        self.assertIn("RESULT: NO", run("stack --dims=50:0.1,-49.5:0/-0.2 --min 0.5 --max 0.8")[1])


class Inputs(unittest.TestCase):
    def test_bad_input_is_refused(self):
        for line in ("section --section rect:20", "section --section tube:20,10",
                     "section --section rect:nan,3", "torsion --section I:100,200,5,8 --torque 1 --length 1 --G 81000 --Sy 235 --sf 2 --max_twist 1",
                     "bolt --size 11 --grade 8.8 --tension 10 --sf 2",
                     "bolt --size 10 --grade 8.8 --shear 10 --sf 2",
                     "thermal --alpha 12e-6 --length 10 --dT 5",
                     'boltgroup --points "0,0;100,0" --moment_x 100',
                     'boltgroup --points "0,0;0,0" --tension 100',
                     'boltgroup --points "0,0;1" --tension 100',
                     "stack --dims=abc --min 0 --max 1",
                     "weld --force 10 --count 0 --length 50 --throat 3 --Su 360 --sf 2"):
            code, out, err = run(line)
            self.assertEqual(code, 2, line)
            self.assertNotIn("RESULT", out)
            self.assertTrue(err)

    def test_unit_warning(self):
        self.assertIn("Check units", run("beam --case simple-udl --force 10 --length 500 --section rect:20,40 --E 210 --Sy 235 --sf 2 --max_defl 9")[1])


class Documentation(unittest.TestCase):
    def test_documented_commands_run(self):
        found = 0
        for doc in [ROOT / "SKILL.md", ROOT / "README.md", *(ROOT / "references").glob("*.md")]:
            for line in re.findall(r"^python scripts/mech\.py (.+)$", doc.read_text("utf-8"), re.M):
                found += 1
                code, _, err = run(line)
                self.assertEqual(code, 0, f"{doc.name}: {line}\n{err}")
        self.assertGreaterEqual(found, 11)

    def test_links_exist(self):
        for doc in [ROOT / "SKILL.md", ROOT / "README.md", *(ROOT / "references").glob("*.md")]:
            for path in re.findall(r"(?:references|scripts)/[\w-]+\.(?:md|py)", doc.read_text("utf-8")):
                self.assertTrue((ROOT / path).exists(), f"{doc.name}: {path}")


if __name__ == "__main__":
    unittest.main()
