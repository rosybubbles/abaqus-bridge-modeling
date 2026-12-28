import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from bridge_generator import DEFAULT_SPEC, deep_merge
from bridge_generator_special import generate_cable_stayed, generate_suspension
from bridge_generator_other import generate_arch, generate_truss, generate_pier_foundation
from bridge_generator import generate_girder, generate_box_girder
from validate_inp import validate
from audit_realism import audit

DISPATCH = {
    "girder": generate_girder, "box_girder": generate_box_girder,
    "cable_stayed": generate_cable_stayed, "suspension": generate_suspension,
    "arch": generate_arch, "truss": generate_truss, "pier_foundation": generate_pier_foundation,
}


class GeneratorTests(unittest.TestCase):
    def _run_spec(self, name):
        raw = json.loads((ROOT / "examples/specs" / name).read_text(encoding="utf-8"))
        spec = deep_merge(DEFAULT_SPEC, raw)
        btype = spec["bridge"]["type"]
        model, meta = DISPATCH[btype](spec)
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "model.inp"
            inp.write_text(model.render(), encoding="utf-8")
            spec_path = Path(td) / "spec.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            v = validate(inp)
            a = audit(inp, spec_path)
            return inp.read_text(encoding="utf-8"), v, a, meta

    def test_all_examples_generate_and_pass(self):
        for name in sorted(p.name for p in (ROOT / "examples/specs").glob("*.json")):
            with self.subTest(name=name):
                text, v, a, meta = self._run_spec(name)
                self.assertTrue(v["ok"], f"{name}: {v['errors']}")
                self.assertNotEqual(a["status"], "fail", f"{name}: {a['errors']}")
                self.assertIn("*STEP", text)
                self.assertIn("*END STEP", text)
                self.assertIn("*OUTPUT", text)
                self.assertTrue(meta["concept_ids"])

    def test_cable_tension_only(self):
        text, v, a, meta = self._run_spec("cable_stayed_100-300-100.json")
        self.assertIn("*TRUSS SECTION, ELSET=STAY_CABLES, MATERIAL=CABLE_STEEL, NO COMPRESSION", text)
        self.assertGreaterEqual(text.count("*ELEMENT, TYPE=T3D2"), 1)
        self.assertIn("T3D2", text)

    def test_suspension_tension_only(self):
        text, v, a, meta = self._run_spec("suspension_200-800-200.json")
        self.assertIn("MAIN_CABLES", text)
        self.assertIn("HANGERS", text)
        self.assertIn("NO COMPRESSION", text)
        self.assertEqual(v["stats"]["element_types"].get("T3D2", 0) > 0, True)

    def test_box_shell_and_normals(self):
        text, v, a, meta = self._run_spec("box_girder_40.json")
        self.assertIn("*SHELL SECTION", text)
        self.assertIn("TOP_SLAB", text)
        self.assertIn("BOTTOM_SLAB", text)
        self.assertIn("DIAPHRAGM", text)
        self.assertTrue(any(c["code"] == "A_SHELL_NORMAL" for c in a["checks"]))

    def test_cdp_material_generation(self):
        raw = json.loads((ROOT / "examples/specs/box_girder_40.json").read_text(encoding="utf-8"))
        raw["bridge"]["material_model"] = "cdp"
        spec = deep_merge(DEFAULT_SPEC, raw)
        model, meta = generate_box_girder(spec)
        text = model.render()
        self.assertIn("*CONCRETE DAMAGED PLASTICITY", text)
        self.assertIn("*CONCRETE COMPRESSION HARDENING", text)
        self.assertIn("*CONCRETE TENSION STIFFENING, TYPE=STRAIN", text)
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "cdp.inp"
            inp.write_text(text, encoding="utf-8")
            spec_path = Path(td) / "spec.json"
            spec_path.write_text(json.dumps(spec), encoding="utf-8")
            v = validate(inp)
            a = audit(inp, spec_path)
            self.assertTrue(v["ok"], v["errors"])
            self.assertNotEqual(a["status"], "fail", a["errors"])

    def test_moving_load_steps(self):
        raw = json.loads((ROOT / "examples/specs/girder_2x30.json").read_text(encoding="utf-8"))
        raw["analysis"]["moving_load"] = True
        spec = deep_merge(DEFAULT_SPEC, raw)
        model, meta = generate_girder(spec)
        text = model.render()
        self.assertIn("MOVE_01", text)
        self.assertIn("*CLOAD, OP=NEW", text)

    def test_linter_catches_bad_units(self):
        text, v, a, meta = self._run_spec("girder_2x30.json")
        bad = text.replace("3.45E+10", "3.45E+04")
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "bad.inp"
            inp.write_text(bad, encoding="utf-8")
            res = validate(inp)
            self.assertFalse(res["ok"])
            self.assertTrue(any(e["code"] == "E_UNIT_E" for e in res["errors"]))

    def test_linter_catches_zero_length_spring(self):
        text, v, a, meta = self._run_spec("girder_2x30.json")
        # Replace the first SPRINGA connectivity with two identical nodes.
        import re
        bad = re.sub(r"(?m)^(\d+), (\d+), (\d+)$", lambda m: f"{m.group(1)}, {m.group(2)}, {m.group(2)}", text, count=1)
        # The first matching line may be a node; make a focused tiny deck instead.
        tiny = """*HEADING
bad spring
*NODE
1, 0., 0., 0.
2, 0., 0., 0.
*ELEMENT, TYPE=SPRINGA
1, 1, 2
*SPRING, ELSET=SPRINGS
1.0E6
*ELSET, ELSET=SPRINGS
1
*MATERIAL, NAME=M
*ELASTIC
2.0E11, 0.3
*DENSITY
7850.
*STEP
*STATIC
0.1, 1.0, 1.0E-6, 0.1
*BOUNDARY
1, ENCASTRE
*END STEP
"""
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "bad.inp"
            inp.write_text(tiny, encoding="utf-8")
            res = validate(inp)
            self.assertTrue(any(e["code"] == "E_ZERO_SPRING" for e in res["errors"]))

    def test_unknown_bridge_type_rejected(self):
        with self.assertRaises(ValueError):
            generate_girder(deep_merge(DEFAULT_SPEC, {"bridge": {"type": "girder", "spans_m": []}}))


if __name__ == "__main__":
    unittest.main()
