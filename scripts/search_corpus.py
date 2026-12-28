#!/usr/bin/env python3
"""BM25 search over the local source corpus, concepts, and rules."""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def tokenize(text: str) -> list[str]:
    text = (text or "").lower()
    return re.findall(r"[a-z0-9_]+|[\u4e00-\u9fff]", text)


class BM25:
    def __init__(self, docs: list[dict], fields: list[str], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.texts = [" ".join(str(d.get(f, "") or "") for f in fields) for d in docs]
        self.tokens = [tokenize(t) for t in self.texts]
        self.tfs = [Counter(t) for t in self.tokens]
        self.lengths = [len(t) for t in self.tokens]
        self.avg = sum(self.lengths) / max(1, len(self.lengths))
        self.df = Counter()
        for tf in self.tfs:
            for term in tf:
                self.df[term] += 1
        self.N = len(docs)

    def score(self, query: str, i: int) -> float:
        q = tokenize(query)
        if not q:
            return 0.0
        tf = self.tfs[i]
        dl = self.lengths[i]
        s = 0.0
        for term in q:
            df = self.df.get(term, 0)
            if df == 0:
                continue
            idf = math.log(1 + (self.N - df + 0.5) / (df + 0.5))
            f = tf.get(term, 0)
            denom = f + self.k1 * (1 - self.b + self.b * dl / max(1e-9, self.avg))
            s += idf * (f * (self.k1 + 1) / denom) if f else 0.0
        # Exact phrase bonus for titles/abstracts.
        phrase = query.strip().lower()
        if phrase and len(phrase) > 3 and phrase in self.texts[i].lower():
            s += 3.0
        return s

    def search(self, query: str, top_k: int = 8, filter_fn=None) -> list[tuple[float, dict]]:
        scored = []
        for i, d in enumerate(self.docs):
            if filter_fn and not filter_fn(d):
                continue
            sc = self.score(query, i)
            if sc > 0:
                scored.append((sc, d))
        scored.sort(key=lambda x: x[0], reverse=True)
        return scored[:top_k]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("query")
    ap.add_argument("--mode", choices=["sources", "concepts", "rules", "all"], default="sources")
    ap.add_argument("--top", type=int, default=8)
    ap.add_argument("--language", default=None, help="filter sources by language (en, zh, ...)")
    ap.add_argument("--year-min", type=int, default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    sources = json.loads((DATA / "sources.json").read_text(encoding="utf-8"))["sources"]
    concepts = json.loads((DATA / "concepts.json").read_text(encoding="utf-8"))["concepts"]
    rules = json.loads((DATA / "rules.json").read_text(encoding="utf-8"))["rules"]
    results = []
    if args.mode in ("sources", "all"):
        def filt(s):
            if args.language and s.get("language") != args.language:
                return False
            if args.year_min and (s.get("year") or 0) < args.year_min:
                return False
            return True
        bm = BM25(sources, ["title", "abstract", "keywords", "venue", "authors"])
        for sc, s in bm.search(args.query, args.top, filt):
            results.append(("source", sc, s))
    if args.mode in ("concepts", "all"):
        bm = BM25(concepts, ["name_en", "name_zh", "desc_en", "desc_zh", "abaqus", "best_for", "tags"])
        for sc, c in bm.search(args.query, args.top):
            results.append(("concept", sc, c))
    if args.mode in ("rules", "all"):
        bm = BM25(rules, ["title_en", "title_zh", "statement_en", "statement_zh", "category"])
        for sc, r in bm.search(args.query, args.top):
            results.append(("rule", sc, r))
    results.sort(key=lambda x: x[1], reverse=True)
    results = results[: args.top]

    if args.json:
        print(json.dumps([{"kind": k, "score": round(s, 3), "item": x} for k, s, x in results],
                         ensure_ascii=False, indent=2))
        return
    if not results:
        print("No matches. Try a broader query or use --mode all.")
        return
    for kind, sc, item in results:
        if kind == "source":
            print(f"[{sc:6.2f}] {item['id']} ({item.get('year')}) {item.get('title')}")
            print(f"         {item.get('venue') or item.get('publisher') or ''} | {item.get('language')} | {item.get('url')}")
            if item.get("abstract"):
                print(f"         {item['abstract'][:260]}")
        elif kind == "concept":
            print(f"[{sc:6.2f}] {item['id']} [{item['type']}] {item['name_en']} / {item['name_zh']}")
            print(f"         {item['desc_en'][:260]}")
            print(f"         Abaqus: {', '.join(item.get('abaqus', [])) or '-'}")
        else:
            print(f"[{sc:6.2f}] {item['id']} [{item['category']}/{item['severity']}] {item['title_en']} / {item['title_zh']}")
            print(f"         {item['statement_en'][:260]}")
        print()


if __name__ == "__main__":
    main()
