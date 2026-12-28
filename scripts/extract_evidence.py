#!/usr/bin/env python3
"""Download a small set of open-access papers and extract modelling evidence.

Only short, cited sentences are retained. PDFs are never committed. The script is
deliberately conservative: it skips large, non-PDF, unreadable or scanned files.
"""
from __future__ import annotations

import io
import json
import re
import time
import urllib.request
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "data" / "sources.json"
OUT = ROOT / "data" / "evidence" / "snippets.jsonl"
META = ROOT / "data" / "evidence" / "manifest.json"

TOPIC_PATTERNS = {
    "cable_stayed": r"cable[- ]stayed|斜拉桥",
    "suspension": r"suspension bridge|悬索桥",
    "arch": r"arch bridge|拱桥",
    "box_girder": r"box girder|box-girder|箱梁",
    "seismic": r"seismic|earthquake|抗震|地震",
    "vehicle": r"vehicle[- ]bridge|moving load|车桥|移动荷载",
    "thermal": r"thermal|temperature field|温度场|温度",
    "fatigue": r"fatigue|疲劳",
    "blast": r"blast|explosion|爆炸",
    "foundation": r"pile|foundation|soil[- ]structure|桩|基础|土",
    "concrete": r"concrete|混凝土",
    "steel": r"steel bridge|steel girder|钢桥|钢箱",
    "composite": r"composite|组合",
    "prestressed": r"prestress|prestressed|预应力",
    "segmental": r"segmental|segment|节段",
    "railway": r"railway|train|high-speed|铁路|列车",
    "wind": r"wind|风",
    "impact": r"impact|collision|撞击|冲击",
    "corrosion": r"corrosion|corroded|腐蚀",
    "uhpc": r"UHPC|ultra-high performance|超高性能",
    "cfrp": r"CFRP|FRP|纤维",
    "buckling": r"buckling|屈曲",
    "modal": r"modal|frequency|mode shape|模态|频率",
    "damage": r"damage|fracture|crack|损伤|裂缝",
}
EVIDENCE_PATTERNS = [
    r"\bAbaqus\b|\bABAQUS\b",
    r"finite element|FE model|numerical model",
    r"element type|solid element|shell element|beam element|truss element|C3D8|S4R|B31|T3D2",
    r"mesh|discreti[sz]ation|convergence",
    r"boundary condition|constraint|tie|coupling|bearing|spring",
    r"concrete damaged plasticity|CDP|damage plasticity|Mohr-Coulomb|Drucker-Prager",
    r"prestress|initial stress|temperature load|thermal expansion",
    r"modal|frequency|eigenvalue|buckling|dynamic|implicit|explicit",
    r"vehicle[- ]bridge|moving load|seismic|blast|impact|fatigue",
    r"网格|单元|边界条件|约束|支座|混凝土损伤塑性|预应力|模态|抗震|车桥",
]


def classify(text: str) -> list[str]:
    return [k for k, p in TOPIC_PATTERNS.items() if re.search(p, text, re.I)]


def clean(text: str) -> str:
    text = re.sub(r"-\s*\n\s*", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def sentences(text: str) -> list[str]:
    text = clean(text)
    parts = re.split(r"(?<=[.!?。！？])\s+", text)
    out = []
    for p in parts:
        if 70 <= len(p) <= 420 and any(re.search(pat, p, re.I) for pat in EVIDENCE_PATTERNS):
            out.append(p)
    return out


def fetch_pdf(url: str) -> bytes | None:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; abaqus-bridge-atlas/1.0)"})
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            ctype = (r.headers.get("Content-Type") or "").lower()
            data = r.read(18_000_000)
            if "pdf" not in ctype and not data.startswith(b"%PDF"):
                return None
            return data
    except Exception as exc:
        print("  download failed:", exc)
        return None


def main() -> None:
    data = json.loads(SOURCES.read_text(encoding="utf-8"))
    candidates = []
    for s in data["sources"]:
        if s["source_api"] != "OpenAlex" or not s.get("is_oa"):
            continue
        url = s.get("oa_url") or s.get("url") or ""
        if "pdf" not in url.lower():
            continue
        text = f"{s['title']} {s['abstract']} {' '.join(s.get('keywords', []))}"
        topics = classify(text)
        if not topics or len(s.get("abstract") or "") < 120:
            continue
        candidates.append((s, topics))

    # Round-robin across topics, preferring highly cited papers.
    by_topic: dict[str, list] = {k: [] for k in TOPIC_PATTERNS}
    for s, topics in candidates:
        for t in topics:
            by_topic[t].append(s)
    for t in by_topic:
        by_topic[t].sort(key=lambda x: x.get("cited_by_count", 0), reverse=True)
    selected, seen = [], set()
    for round_idx in range(4):
        for t, items in by_topic.items():
            if round_idx < len(items):
                s = items[round_idx]
                if s["id"] not in seen:
                    seen.add(s["id"])
                    selected.append((s, t))
    selected = selected[:45]

    OUT.parent.mkdir(parents=True, exist_ok=True)
    manifest = []
    with OUT.open("w", encoding="utf-8") as f:
        for i, (s, topic) in enumerate(selected, 1):
            print(f"[{i}/{len(selected)}] {s['id']} {s['title'][:80]}")
            pdf = fetch_pdf(s["oa_url"] or s["url"])
            if not pdf:
                continue
            try:
                reader = PdfReader(io.BytesIO(pdf))
                pages = min(len(reader.pages), 30)
                snippets = []
                for pno in range(pages):
                    try:
                        txt = reader.pages[pno].extract_text() or ""
                    except Exception:
                        continue
                    for sent in sentences(txt):
                        snippets.append({"page": pno + 1, "text": sent})
                        if len(snippets) >= 8:
                            break
                    if len(snippets) >= 8:
                        break
            except Exception as exc:
                print("  parse failed:", exc)
                continue
            if not snippets:
                print("  no extractable text")
                continue
            manifest.append({
                "source_id": s["id"], "title": s["title"], "year": s["year"],
                "doi": s["doi"], "url": s["oa_url"] or s["url"], "topic": topic,
                "pages_read": pages, "snippets": len(snippets),
            })
            for sn in snippets:
                f.write(json.dumps({
                    "source_id": s["id"], "title": s["title"], "year": s["year"],
                    "doi": s["doi"], "url": s["oa_url"] or s["url"], "topic": topic,
                    "page": sn["page"], "text": sn["text"],
                }, ensure_ascii=False) + "\n")
            time.sleep(0.3)
    META.write_text(json.dumps({
        "method": "Open-access PDF download; pypdf text extraction; sentence-level filtering for modelling keywords; short excerpts only.",
        "documents": manifest, "document_count": len(manifest),
        "snippet_count": sum(m["snippets"] for m in manifest),
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"documents={len(manifest)} snippets={sum(m['snippets'] for m in manifest)}")


if __name__ == "__main__":
    main()
