#!/usr/bin/env python3
"""Collect a reproducible, metadata-only corpus of ABAQUS bridge modelling literature.

The collector queries the OpenAlex API, applies deterministic relevance filters, and
writes normalized records plus a query audit log. No abstracts are invented: every
field is taken from the upstream record or left empty.
"""
from __future__ import annotations

import argparse
import json
import re
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SELECT = ",".join([
    "id", "doi", "title", "display_name", "publication_year", "publication_date",
    "type", "language", "primary_location", "authorships",
    "abstract_inverted_index", "cited_by_count", "open_access", "keywords",
    "concepts", "ids", "locations", "referenced_works_count", "biblio",
])

CORE_QUERIES = [
    ("title_and_abstract.search:abaqus bridge,publication_year:>1980", "core", 5),
]
TARGETED = [
    "abaqus cable-stayed bridge", "abaqus suspension bridge", "abaqus arch bridge",
    "abaqus truss bridge", "abaqus box girder bridge", "abaqus concrete bridge",
    "abaqus steel bridge", "abaqus composite bridge", "abaqus prestressed bridge",
    "abaqus segmental bridge", "abaqus bridge seismic", "abaqus bridge vehicle",
    "abaqus bridge moving load", "abaqus bridge pile", "abaqus bridge foundation",
    "abaqus bridge thermal", "abaqus bridge fatigue", "abaqus bridge blast",
    "abaqus bridge wind", "abaqus bridge bearing", "abaqus bridge pier",
    "abaqus bridge railway", "abaqus bridge cable", "abaqus bridge damage",
]
ZH_QUERIES = [
    "abaqus 桥梁", "abaqus 斜拉桥", "abaqus 连续梁桥", "abaqus 拱桥",
    "abaqus 悬索桥", "abaqus 桥墩", "abaqus 车桥耦合", "abaqus 钢桥",
]

BRIDGE_RE = re.compile(
    r"(bridge|viaduct|overpass|footbridge|cable[- ]stayed|suspension bridge|"
    r"arch bridge|box girder|girder|pylon|bridge deck|bridge pier|"
    r"桥梁|桥面|桥墩|箱梁|斜拉桥|悬索桥|拱桥|梁桥|桥塔|桥台)", re.I)
FALSE_POSITIVE_RE = re.compile(
    r"(bridge crane|dental bridge|wheatstone|bridge circuit|bridge rectifier|"
    r"bridge amplifier|bridge plug|bridge loan|bridge the gap|bridging|"
    r"bridge game|bridge player|network bridge|bridge mode|bridge pattern|"
    r"bridge (?:in|of) graph|bridge tournament|bridge club|bridge collapse disaster)", re.I)
TECH_RE = re.compile(
    r"(abaqus|finite element|finite-element|numerical model|numerical simulation|"
    r"fem\b|fe model|simulation|有限元|数值模拟|数值分析|仿真|建模)", re.I)


def invert_abstract(inv: dict | None) -> str:
    if not inv:
        return ""
    positions: list[tuple[int, str]] = []
    for word, idxs in inv.items():
        for idx in idxs:
            positions.append((idx, word))
    positions.sort()
    return " ".join(w for _, w in positions)


def fetch(url: str, retries: int = 5) -> dict:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "abaqus-bridge-atlas/1.0 (open scholarly metadata)",
            "Accept": "application/json",
        },
    )
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                return json.load(resp)
        except Exception as exc:  # pragma: no cover - network dependent
            if attempt == retries - 1:
                raise
            wait = 3 * (attempt + 1)
            print(f"  retry {attempt + 1}/{retries} after {exc}; sleeping {wait}s")
            time.sleep(wait)
    raise RuntimeError("unreachable")


def openalex_url(filter_expr: str, per_page: int, page: int = 1, sort: str = "relevance_score:desc") -> str:
    params = {
        "filter": filter_expr,
        "per-page": per_page,
        "page": page,
        "select": SELECT,
        "sort": sort,
    }
    return "https://api.openalex.org/works?" + urllib.parse.urlencode(params)


def normalize(work: dict, query: str, query_group: str) -> dict:
    loc = work.get("primary_location") or {}
    src = loc.get("source") or {}
    authors = []
    for a in work.get("authorships") or []:
        name = (a.get("author") or {}).get("display_name")
        if name:
            authors.append(name)
    abstract = invert_abstract(work.get("abstract_inverted_index"))
    oa = work.get("open_access") or {}
    best_oa = oa.get("oa_url") or ""
    landing = loc.get("landing_page_url") or ""
    doi = (work.get("doi") or "").replace("https://doi.org/", "")
    url = landing or (f"https://doi.org/{doi}" if doi else "")
    return {
        "id": "OA-" + (work.get("id") or "").rsplit("/", 1)[-1],
        "source_api": "OpenAlex",
        "query": query,
        "query_group": query_group,
        "title": work.get("title") or work.get("display_name") or "",
        "authors": authors,
        "year": work.get("publication_year"),
        "date": work.get("publication_date"),
        "type": work.get("type") or "unknown",
        "language": work.get("language") or "und",
        "venue": src.get("display_name") or "",
        "publisher": src.get("host_organization_name") or "",
        "doi": doi,
        "url": url,
        "oa_url": best_oa,
        "is_oa": bool(oa.get("is_oa")),
        "cited_by_count": work.get("cited_by_count") or 0,
        "abstract": abstract,
        "keywords": [k.get("display_name") for k in (work.get("keywords") or []) if k.get("display_name")],
        "openalex_id": work.get("id"),
        "openalex_concepts": [c.get("display_name") for c in (work.get("concepts") or [])[:8] if c.get("display_name")],
        "raw_type": work.get("type"),
    }


def relevant(rec: dict) -> bool:
    text = f"{rec['title']} {rec['abstract']} {' '.join(rec['keywords'])}"
    if not rec["title"]:
        return False
    if FALSE_POSITIVE_RE.search(text):
        return False
    if not BRIDGE_RE.search(text):
        return False
    if not TECH_RE.search(text):
        return False
    if rec["year"] and rec["year"] < 1981:
        return False
    return True


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "data" / "sources.json"))
    ap.add_argument("--raw", default=str(RAW / "openalex_works.json"))
    ap.add_argument("--core-pages", type=int, default=5)
    ap.add_argument("--targeted", type=int, default=24)
    ap.add_argument("--zh", type=int, default=8)
    ap.add_argument("--sleep", type=float, default=0.25)
    args = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    retrieved = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    raw_records: dict[str, dict] = {}
    log = []

    tasks: list[tuple[str, str, int, int]] = []
    for expr, group, pages in CORE_QUERIES:
        for page in range(1, min(args.core_pages, pages) + 1):
            tasks.append((expr, group, 200, page))
    for q in TARGETED[: args.targeted]:
        tasks.append((f"title_and_abstract.search:{q},publication_year:>1980", "targeted", 100, 1))
    for q in ZH_QUERIES[: args.zh]:
        tasks.append((f"language:zh,title_and_abstract.search:{q}", "chinese", 50, 1))

    for i, (expr, group, per_page, page) in enumerate(tasks, 1):
        url = openalex_url(expr, per_page, page)
        print(f"[{i}/{len(tasks)}] {expr} p{page}")
        data = fetch(url)
        meta = data.get("meta", {})
        log.append({
            "query": expr, "group": group, "page": page, "per_page": per_page,
            "returned": len(data.get("results", [])), "total": meta.get("count"),
            "cost_usd": meta.get("cost_usd"), "retrieved_at": retrieved,
        })
        for work in data.get("results", []):
            wid = work.get("id")
            if not wid:
                continue
            rec = normalize(work, expr, group)
            if relevant(rec):
                raw_records.setdefault(rec["id"], rec)
        time.sleep(args.sleep)

    records = sorted(raw_records.values(), key=lambda r: (r["year"] or 0, r["title"]), reverse=True)
    for idx, rec in enumerate(records, 1):
        rec["source_id"] = f"S{idx:04d}"
        rec["retrieved_at"] = retrieved
        rec["verification"] = "metadata_from_api"
    # add stable order mapping by id
    out = {
        "schema_version": "1.0",
        "generated_at": retrieved,
        "description": "Metadata-only corpus of ABAQUS bridge modelling sources. Titles, authors, venues, DOIs and abstracts are from OpenAlex; no metadata was fabricated.",
        "count": len(records),
        "queries": log,
        "sources": records,
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    with open(args.raw, "w", encoding="utf-8") as f:
        json.dump({"generated_at": retrieved, "queries": log, "records": records}, f, ensure_ascii=False)
    print(f"wrote {len(records)} relevant records to {args.out}")


if __name__ == "__main__":
    main()
