import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CliTests(unittest.TestCase):
    def test_generate_cli_writes_artifacts(self):
        with tempfile.TemporaryDirectory() as td:
            p = subprocess.run([sys.executable, str(ROOT / "scripts/generate_model.py"),
                                str(ROOT / "examples/specs/girder_2x30.json"),
                                "--out-dir", td, "--name", "demo"], capture_output=True, text=True, timeout=120)
            self.assertEqual(p.returncode, 0, p.stderr)
            for suffix in (".inp", "_model_card.md", "_spec_used.json", "_source_trace.json", "_validate.json", "_audit.json"):
                self.assertTrue((Path(td) / ("demo" + suffix)).exists(), suffix)
            audit = json.loads((Path(td) / "demo_audit.json").read_text(encoding="utf-8"))
            self.assertNotEqual(audit["status"], "fail")

    def test_validate_cli_exit_code(self):
        p = subprocess.run([sys.executable, str(ROOT / "scripts/validate_inp.py"),
                            str(ROOT / "examples/outputs/girder_2x30.inp")], capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
