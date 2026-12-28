#!/usr/bin/env python3
"""Normalize source identifiers, remove out-of-domain records, and deduplicate."""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"
EVIDENCE = ROOT / "data" / "evidence" / "snippets.jsonl"
MANIFEST = ROOT / "data" / "evidence" / "manifest.json"

REMOVE_TITLE = re.compile(
    r"dental|implant[- ]supported|mandibular|osteoporot|bone remodell|prosthetic|"
    r"suture bridge|implant restoration|sensor network|island[- ]bridge|"
    r"nanoindentation|simpack|language[- ]bridge|polycrystalline|neural network(?!.*bridge)|"
    r"aircraft smart skin", re.I)
REMOVE_REPOS = {"G0006", "G0009", "G0029"}
KEEP_REPO = re.compile(r"abaqus|bridge|cdp|concrete damaged|fem|finite element|orthotropic", re.I)


def main() -> None:
    data = json.loads(SOURCES.read_text(encoding="utf-8"))
    records = []
    removed = []
    for s in data["sources"]:
        text = f"{s.get('title','')} {s.get('abstract','')[:400]}"
        if s["source_api"] == "OpenAlex" and REMOVE_TITLE.search(text):
            removed.append((s["id"], s["title"]))
            continue
        if s["source_id"] in REMOVE_REPOS:
            removed.append((s["source_id"], s["title"]))
            continue
        if s["type"] == "repository" and not KEEP_REPO.search(text):
            removed.append((s["source_id"], s["title"]))
            continue
        records.append(s)

    # Deduplicate by DOI, then by normalized title; keep the record with the richer metadata.
    def richness(s: dict) -> tuple:
        return (bool(s.get("abstract")), len(s.get("authors") or []), s.get("cited_by_count") or 0)

    by_doi: dict[str, dict] = {}
    no_doi = []
    for s in records:
        doi = (s.get("doi") or "").lower().strip()
        if doi:
            if doi not in by_doi or richness(s) > richness(by_doi[doi]):
                by_doi[doi] = s
        else:
            no_doi.append(s)
    by_title: dict[str, dict] = {}
    for s in list(by_doi.values()) + no_doi:
        t = re.sub(r"\W+", " ", (s.get("title") or "").lower()).strip()
        if not t:
            continue
        if t not in by_title or richness(s) > richness(by_title[t]):
            by_title[t] = s
    records = list(by_title.values())

    # Stable IDs by family, with the original OpenAlex work id retained.
    counters = Counter()
    old_to_new = {}
    for s in sorted(records, key=lambda x: (x.get("year") or 0, x.get("title") or ""), reverse=True):
        family = "S" if s["source_api"] == "OpenAlex" else ("M" if s.get("type") == "manual" else "G")
        counters[family] += 1
        new_id = f"{family}{counters[family]:04d}"
        old_id = s["id"]
        if s.get("openalex_id"):
            s["openalex_work_id"] = old_id if old_id.startswith("OA-") else s["openalex_id"].rsplit("/", 1)[-1]
        old_to_new[old_id] = new_id
        old_to_new[s["source_id"]] = new_id
        s["id"] = new_id
        s["source_id"] = new_id
    # Keep scholarly first, then manuals, then repositories.
    order = {"S": 0, "M": 1, "G": 2}
    records.sort(key=lambda x: (order[x["id"][0]], x["id"]))

    data["sources"] = records
    data["count"] = len(records)
    data["manual_count"] = sum(1 for s in records if s["type"] == "manual")
    data["repository_count"] = sum(1 for s in records if s["type"] == "repository")
    data["scholarly_count"] = sum(1 for s in records if s["source_api"] == "OpenAlex")
    data["chinese_count"] = sum(1 for s in records if s.get("language") == "zh")
    data["removed_count"] = len(removed)
    data["removed_examples"] = removed[:12]
    data["normalized_at"] = data.get("generated_at")
    SOURCES.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    # Remap evidence source ids.
    if EVIDENCE.exists():
        lines = [json.loads(line) for line in EVIDENCE.read_text(encoding="utf-8").splitlines() if line.strip()]
        out = []
        for sn in lines:
            sid = old_to_new.get(sn["source_id"], sn["source_id"])
            sn["source_id"] = sid
            out.append(sn)
        EVIDENCE.write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in out) + "\n", encoding="utf-8")
    if MANIFEST.exists():
        man = json.loads(MANIFEST.read_text(encoding="utf-8"))
        for d in man.get("documents", []):
            d["source_id"] = old_to_new.get(d["source_id"], d["source_id"])
        MANIFEST.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"kept={len(records)} removed={len(removed)} chinese={data['chinese_count']} manuals={data['manual_count']} repos={data['repository_count']}")


if __name__ == "__main__":
    main()
