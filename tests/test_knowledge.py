import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


class KnowledgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = json.loads((ROOT / "data/sources.json").read_text(encoding="utf-8"))
        cls.concepts = json.loads((ROOT / "data/concepts.json").read_text(encoding="utf-8"))
        cls.rules = json.loads((ROOT / "data/rules.json").read_text(encoding="utf-8"))
        cls.archetypes = json.loads((ROOT / "data/archetypes.json").read_text(encoding="utf-8"))
        cls.graph = json.loads((ROOT / "data/graph.json").read_text(encoding="utf-8"))
        cls.sids = {s["id"] for s in cls.sources["sources"]}
        cls.cids = {c["id"] for c in cls.concepts["concepts"]}

    def test_corpus_size_and_provenance(self):
        self.assertGreaterEqual(self.sources["count"], 1200)
        self.assertGreaterEqual(self.sources["manual_count"], 40)
        self.assertGreaterEqual(self.sources["repository_count"], 20)
        self.assertGreaterEqual(self.sources["chinese_count"], 100)
        ids = [s["id"] for s in self.sources["sources"]]
        self.assertEqual(len(ids), len(set(ids)))
        for s in self.sources["sources"]:
            self.assertTrue(s.get("url"), f"missing url: {s['id']}")
            self.assertTrue(s.get("title"), f"missing title: {s['id']}")
            self.assertIn(s["source_api"], {"OpenAlex", "curated_official_documentation", "GitHub REST API"})
        self.assertGreaterEqual(sum(1 for s in self.sources["sources"] if s.get("doi")), 800)
        self.assertGreaterEqual(sum(1 for s in self.sources["sources"] if s.get("abstract")), 1100)
        self.assertGreaterEqual(sum(1 for s in self.sources["sources"] if s.get("is_oa")), 600)

    def test_concepts(self):
        self.assertEqual(self.concepts["count"], 168)
        for c in self.concepts["concepts"]:
            self.assertTrue(c["name_en"] and c["name_zh"])
            self.assertTrue(c["desc_en"] and c["desc_zh"])
            for sid in c["source_ids"]:
                self.assertIn(sid, self.sids, f"{c['id']} missing source {sid}")
            for rel in c["related"]:
                self.assertIn(rel, self.cids, f"{c['id']} missing related {rel}")

    def test_rules(self):
        self.assertEqual(self.rules["count"], 70)
        for r in self.rules["rules"]:
            self.assertTrue(r["title_en"] and r["title_zh"])
            self.assertTrue(r["statement_en"] and r["statement_zh"])
            self.assertIn(r["severity"], {"critical", "high", "medium"})
            for sid in r["source_ids"]:
                self.assertIn(sid, self.sids, f"{r['id']} missing source {sid}")

    def test_archetypes(self):
        self.assertEqual(self.archetypes["count"], 11)
        for a in self.archetypes["archetypes"]:
            self.assertTrue(a["name_en"] and a["name_zh"])
            self.assertTrue(a.get("idealization_zh"))
            self.assertTrue(a.get("checks_zh"))
            self.assertTrue(a.get("limitations_zh"))
            for sid in a["source_ids"]:
                self.assertIn(sid, self.sids, f"{a['id']} missing source {sid}")
            for rel in a["related_concepts"]:
                self.assertIn(rel, self.cids, f"{a['id']} missing concept {rel}")

    def test_graph_integrity(self):
        nodes = self.graph["nodes"]
        edges = self.graph["edges"]
        self.assertEqual(self.graph["stats"]["nodes"], len(nodes))
        self.assertEqual(self.graph["stats"]["edges"], len(edges))
        self.assertEqual(len(nodes), 1514)
        self.assertEqual(len(edges), 7599)
        ids = [n["id"] for n in nodes]
        self.assertEqual(len(ids), len(set(ids)))
        id_set = set(ids)
        for e in edges:
            self.assertIn(e["source"], id_set)
            self.assertIn(e["target"], id_set)
            self.assertNotEqual(e["source"], e["target"])
        self.assertEqual(sum(1 for n in nodes if n["type"] == "source"), self.sources["count"])
        self.assertEqual(sum(1 for n in nodes if n["type"] == "concept"), self.concepts["count"])
        self.assertEqual(sum(1 for n in nodes if n["type"] == "rule"), self.rules["count"])
        self.assertEqual(sum(1 for n in nodes if n["type"] == "archetype"), self.archetypes["count"])
        # Coordinates must be finite and bounded.
        for n in nodes:
            for axis in ("x", "y", "z"):
                self.assertTrue(-200 <= n[axis] <= 200, f"{n['id']} coordinate out of range")

    def test_evidence(self):
        lines = [json.loads(l) for l in (ROOT / "data/evidence/snippets.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        self.assertEqual(len(lines), 120)
        for sn in lines:
            self.assertIn(sn["source_id"], self.sids)
            self.assertGreater(len(sn["text"]), 40)

    def test_website_data(self):
        web_graph = json.loads((ROOT / "web/data/graph.json").read_text(encoding="utf-8"))
        self.assertEqual(web_graph["stats"], self.graph["stats"])
        self.assertTrue((ROOT / "web/assets/three.min.js").exists())
        self.assertTrue((ROOT / "web/assets/OrbitControls.js").exists())
        html = (ROOT / "web/index.html").read_text(encoding="utf-8")
        self.assertNotIn("cdn.", html)
        self.assertIn('id="langToggle"', html)


if __name__ == "__main__":
    unittest.main()
