#!/usr/bin/env python3
"""Render Markdown indexes of concepts, rules, and archetypes from JSON."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REF = ROOT / "references"


def main() -> None:
    concepts = json.loads((DATA / "concepts.json").read_text(encoding="utf-8"))["concepts"]
    rules = json.loads((DATA / "rules.json").read_text(encoding="utf-8"))["rules"]
    archetypes = json.loads((DATA / "archetypes.json").read_text(encoding="utf-8"))["archetypes"]

    lines = ["# 15 — Concept index", "", "Auto-generated from `data/concepts.json`. Use the ID in model cards and source traces.", ""]
    by_type = {}
    for c in concepts:
        by_type.setdefault(c["type"], []).append(c)
    for typ in sorted(by_type):
        lines += [f"## {typ} ({len(by_type[typ])})", "", "| ID | English | 中文 | Abaqus keywords | Key sources |", "|---|---|---|---|---|"]
        for c in sorted(by_type[typ], key=lambda x: x["id"]):
            kw = ", ".join(f"`{k}`" for k in c["abaqus"][:4])
            src = ", ".join(c["source_ids"][:4])
            lines.append(f"| `{c['id']}` | {c['name_en']} | {c['name_zh']} | {kw} | {src} |")
        lines.append("")
    (REF / "15_concept_index.md").write_text("\n".join(lines), encoding="utf-8")

    lines = ["# 16 — Rule index", "", "Auto-generated from `data/rules.json`. Severity: critical, high, medium.", "",
             "| ID | Category | Severity | Rule | 规则 | Check |", "|---|---|---|---|---|---|"]
    for r in rules:
        lines.append(f"| `{r['id']}` | {r['category']} | {r['severity']} | {r['title_en']} | {r['title_zh']} | `{r['check']}` |")
    lines.append("")
    (REF / "16_rule_index.md").write_text("\n".join(lines), encoding="utf-8")

    lines = ["# 17 — Archetype index", "", "Auto-generated from `data/archetypes.json`.", "",
             "| ID | English | 中文 | Span | Generator | Related concepts |", "|---|---|---|---|---|---|"]
    for a in archetypes:
        rel = ", ".join(f"`{x}`" for x in a["related_concepts"][:5])
        lines.append(f"| `{a['id']}` | {a['name_en']} | {a['name_zh']} | {a['span_range']} | `{a.get('generator') or '-'}` | {rel} |")
    lines.append("")
    (REF / "17_archetype_index.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"concepts={len(concepts)} rules={len(rules)} archetypes={len(archetypes)}")


if __name__ == "__main__":
    main()
