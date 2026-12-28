# Evidence excerpts

- `snippets.jsonl` — 120 short sentences extracted from 15 open-access PDFs.
- `manifest.json` — source ID, title, year, DOI, URL, topic, pages read, snippet count.

Each excerpt keeps the source ID, DOI, URL, page, and topic so it can be checked against the original paper. PDFs are not stored.

Regenerate with:

```bash
pip install pypdf
python scripts/extract_evidence.py
```

The extraction is intentionally conservative: it skips files larger than 18 MB, non-PDF responses, scanned PDFs with no text, and parse failures. Sentences are filtered by modelling keywords and kept only if 70–420 characters long.
