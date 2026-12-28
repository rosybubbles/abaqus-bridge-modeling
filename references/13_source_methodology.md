# 13 — Source corpus methodology

## 1. What is in the corpus

| Family | Count | Source |
|---|---:|---|
| Scholarly records | 1,191 | OpenAlex API |
| Official Abaqus 2024 documentation entries | 47 | Dassault Systèmes SIMULIA portal (`help.3ds.com`) |
| Public GitHub repositories | 27 | GitHub REST API |
| **Total** | **1,265** | |
| Chinese-language records | 131 | OpenAlex language metadata |
| Records with DOI | 884 | OpenAlex |
| Records with abstract | 1,165 | OpenAlex |
| Open-access records | 660 | OpenAlex `is_oa` |
| Evidence excerpts | 120 sentences from 15 open-access PDFs | `data/evidence/` |

The graph contains 1,514 nodes and 7,599 edges: 1,265 sources, 168 concepts, 70 rules, and 11 bridge archetypes.

Counts are regenerated from `data/sources.json`; if the corpus is refreshed, the exact numbers may change. The website reads its counts from `graph.json` at load time.

## 2. Scholarly collection

`scripts/collect_sources.py` queries OpenAlex with:

- a core `title_and_abstract.search:abaqus bridge` query, 5 pages × 200 records;
- 24 targeted queries covering cable-stayed, suspension, arch, truss, box-girder, concrete, steel, composite, prestressed, segmental, seismic, vehicle, moving load, pile, foundation, thermal, fatigue, blast, wind, bearing, pier, railway, cable, and damage;
- 8 Chinese-language queries (`language:zh`).

The 37 queries and their returned counts/costs are recorded in `data/sources.json` under `queries`. The API returned metadata only; abstracts are reconstructed from OpenAlex's inverted index.

### Relevance filters

A record is kept when:

- its title/abstract/keywords contain a bridge term (bridge, viaduct, girder, box girder, pylon, deck, pier, cable-stayed, suspension, arch, truss, Chinese bridge terms);
- it contains a finite-element/ABAQUS/numerical-modelling term;
- it is not a false positive (bridge crane, dental implant bridge, Wheatstone bridge, sensor/neural network, etc.);
- it is published after 1980.

`normalize_sources.py` removes additional out-of-domain records, deduplicates by DOI and normalized title, and assigns stable IDs:

- `S####` — scholarly record;
- `M####` — official Abaqus documentation entry;
- `G####` — GitHub repository.

The original OpenAlex work ID is retained as `openalex_work_id`.

## 3. Official documentation entries

The 47 manual records point to the Abaqus 2024 documentation portal (`help.3ds.com/2024/English/...`). They cover:

- the Analysis, Example Problems, Benchmarks, Theory, Verification, Keywords, Scripting, CAE, User Subroutines, and Getting Started guides;
- keyword pages for `*BEAM SECTION`, `*SHELL SECTION`, `*SOLID SECTION`, `*TRUSS SECTION`, `*MATERIAL`, `*ELASTIC`, `*DENSITY`, `*CONCRETE DAMAGED PLASTICITY`, `*CONCRETE COMPRESSION HARDENING`, `*CONCRETE TENSION STIFFENING`, `*TIE`, `*COUPLING`, `*RIGID BODY`, `*MPC`, `*EQUATION`, `*SPRING`, `*CONNECTOR SECTION`, `*BOUNDARY`, `*CLOAD`, `*DLOAD`, `*AMPLITUDE`, `*STEP`, `*STATIC`, `*DYNAMIC`, `*FREQUENCY`, `*BUCKLE`, `*OUTPUT`, `*INITIAL CONDITIONS`, `*TEMPERATURE`, `*EMBEDDED REGION`, `*CONTACT PAIR`, `*SURFACE`, `*NODE`, `*ELEMENT`, `*NSET`, `*ELSET`.

These pages require a Dassault Systèmes account or institutional access. The metadata records the canonical URL, document ID, and scope; the content is not redistributed. Verify keyword parameters against the target release.

## 4. GitHub repositories

`enrich_sources.py` queries GitHub for `abaqus bridge`, `abaqus cable-stayed bridge`, `abaqus suspension bridge`, `abaqus arch bridge`, `abaqus box girder`, `abaqus bridge seismic`, `abaqus concrete damaged plasticity`, `abaqus python bridge`, and related terms. Repository names, descriptions, stars, language, and URLs are stored from the GitHub API. Repositories are labelled `G####` and are included as practical scripting/example resources, not as peer-reviewed evidence.

## 5. Evidence extraction

`scripts/extract_evidence.py` selects open-access PDFs across topics, downloads a limited set (maximum 18 MB per file), extracts text with `pypdf`, and keeps short sentences containing modelling keywords. The current run produced 15 documents and 120 excerpts. PDFs are not committed; only short quoted sentences with page, source ID, DOI, and URL are stored in `data/evidence/snippets.jsonl`.

The excerpts are used to ground case patterns in `references/09_case_patterns.md` and to check that the knowledge base reflects real modelling practice. They are not a substitute for reading the full paper.

## 6. Knowledge graph construction

`scripts/build_knowledge_base.py` merges:

- 168 concepts in 11 families;
- 70 rules with severity and verification hooks;
- 11 bridge archetypes with bilingual playbooks;
- 1,265 sources;
- explicit `supported_by`, `related`, `uses`, `governs`, and `mentions` edges.

Source-to-concept `mentions` edges are derived from title/abstract keywords using the topic rules in the builder. Explicit concept/rule/archetype `source_ids` are curated links. The website shows core edges by default and reveals source-to-concept links when a node is selected.

Positions are deterministic: bridge types sit on a readable ring, other concept families cluster by type, rules sit near their related concepts, and sources form an outer halo biased toward their primary topic with a deterministic isotropic component. No random seed changes between builds.

## 7. Limitations

- The corpus is metadata + abstracts + 120 excerpts, not full text for all 1,265 records. Some abstracts are missing or truncated.
- OpenAlex coverage varies by year and language; Chinese coverage is 131 records and is not a complete CNKI/wanfang survey.
- Official documentation URLs require login; the metadata does not prove the content of a specific section in every release.
- The relevance filter is keyword-based and can still include borderline records.
- The 27 GitHub repositories are a convenience sample, not a systematic survey.
- The graph's `mentions` edges are derived, not manually verified for every source.
- The evidence excerpts are sentence-level; they can omit context. Read the source before citing a specific claim.

## 8. Reproducing and updating

```bash
# 1. Collect OpenAlex metadata (network, ~37 requests)
python scripts/collect_sources.py

# 2. Add official documentation and GitHub repositories
python scripts/enrich_sources.py

# 3. Normalize IDs, deduplicate, remove out-of-domain records
python scripts/normalize_sources.py

# 4. Optional: extract open-access evidence excerpts
python scripts/extract_evidence.py

# 5. Rebuild concepts/rules/archetypes/graph and website data
python scripts/build_knowledge_base.py
```

`pypdf` is required only for step 4. The core generator, linter, auditor, search, and graph builder use the Python standard library.

After rebuilding, run:

```bash
python -m unittest discover -s tests -v
```

and refresh the website screenshots if the counts or layout change.
