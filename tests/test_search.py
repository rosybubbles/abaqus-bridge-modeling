import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SearchTests(unittest.TestCase):
    def _run(self, *args):
        p = subprocess.run([sys.executable, str(ROOT / "scripts/search_corpus.py"), *args],
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout

    def test_english_source_search(self):
        out = self._run("cable-stayed bridge modal cable tension", "--top", "5")
        self.assertIn("S0", out)
        self.assertIn("cable", out.lower())

    def test_chinese_source_search(self):
        out = self._run("斜拉桥 车桥耦合", "--top", "5", "--mode", "all")
        self.assertIn("斜拉桥", out)
        self.assertIn("S0", out)

    def test_concept_and_rule_search(self):
        out = self._run("concrete damaged plasticity", "--top", "6", "--mode", "concepts")
        self.assertIn("mat_cdp", out)
        out2 = self._run("bearing spring zero length", "--top", "6", "--mode", "rules")
        self.assertIn("R028", out2)


if __name__ == "__main__":
    unittest.main()
