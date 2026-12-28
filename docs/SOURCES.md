# Sources and provenance

This document records what is in the corpus, how it was collected, and how to refresh it.

## 1. Counts

| Metric | Count |
|---|---:|
| Total sources | 1,265 |
| Scholarly records (OpenAlex) | 1,191 |
| Official Abaqus 2024 documentation entries | 47 |
| Public GitHub repositories | 27 |
| Chinese-language sources | 131 |
| Records with DOI | 884 |
| Records with abstract | 1,165 |
| Open-access records | 660 |
| Evidence excerpts | 120 |
| Evidence documents | 15 |
| Concepts | 168 |
| Rules | 70 |
| Bridge archetypes | 11 |
| Graph nodes | 1,514 |
| Graph edges | 7,599 |

Counts are read from `data/sources.json` and `data/graph.json`; refresh them if the corpus is rebuilt.

## 2. Source ID scheme

| Prefix | Meaning | Example |
|---|---|---|
| `S####` | Scholarly record from OpenAlex | `S0444` |
| `M####` | Official Abaqus 2024 documentation entry | `M0042` |
| `G####` | Public GitHub repository | `G0002` |

Every concept, rule, and archetype cites source IDs. The graph's `supported_by` edges point to these IDs. Source records retain the original OpenAlex work ID as `openalex_work_id`.

## 3. OpenAlex queries

The collector runs 37 queries:

- **Core (5 pages × 200):** `title_and_abstract.search:abaqus bridge,publication_year:>1980`
- **Targeted (24 queries × 100):** cable-stayed bridge, suspension bridge, arch bridge, truss bridge, box girder bridge, concrete bridge, steel bridge, composite bridge, prestressed bridge, segmental bridge, bridge seismic, bridge vehicle, bridge moving load, bridge pile, bridge foundation, bridge thermal, bridge fatigue, bridge blast, bridge wind, bridge bearing, bridge pier, bridge railway, bridge cable, bridge damage.
- **Chinese (8 queries × 50, `language:zh`):** `abaqus 桥梁`, `abaqus 斜拉桥`, `abaqus 连续梁桥`, `abaqus 拱桥`, `abaqus 悬索桥`, `abaqus 桥墩`, `abaqus 车桥耦合`, `abaqus 钢桥`.

Each query is recorded in `data/sources.json` under `queries` with group, page, per-page, returned count, total count, cost, and timestamp.

### Relevance filters

Kept when:

- title/abstract/keywords contain a bridge term (bridge, viaduct, overpass, footbridge, cable-stayed, suspension bridge, arch bridge, box girder, girder, pylon, bridge deck, bridge pier, Chinese bridge terms);
- text contains an ABAQUS/FE/numerical-modelling term;
- text does not match false-positive patterns (bridge crane, dental bridge, Wheatstone bridge, sensor/neural network, etc.);
- year > 1980.

Normalization additionally removes out-of-domain records (dental/implant/biomechanical, sensor networks, unrelated repositories), deduplicates by DOI and normalized title, and reassigns IDs.

## 4. Official Abaqus documentation entries

47 entries point to `https://help.3ds.com/2024/English/...`. They cover:

- guides: Analysis User's Guide, Example Problems, Benchmarks, Theory, Verification, Keywords, Scripting, CAE, User Subroutines, Getting Started;
- keyword pages: `*BEAM SECTION`, `*BEAM GENERAL SECTION`, `*SHELL SECTION`, `*SOLID SECTION`, `*TRUSS SECTION`, `*MATERIAL`, `*ELASTIC`, `*DENSITY`, `*CONCRETE DAMAGED PLASTICITY`, `*CONCRETE COMPRESSION HARDENING`, `*CONCRETE TENSION STIFFENING`, `*TIE`, `*COUPLING`, `*RIGID BODY`, `*MPC`, `*EQUATION`, `*SPRING`, `*CONNECTOR SECTION`, `*BOUNDARY`, `*CLOAD`, `*DLOAD`, `*AMPLITUDE`, `*STEP`, `*STATIC`, `*DYNAMIC`, `*FREQUENCY`, `*BUCKLE`, `*OUTPUT`, `*INITIAL CONDITIONS`, `*TEMPERATURE`, `*EMBEDDED REGION`, `*CONTACT PAIR`, `*SURFACE`, `*NODE`, `*ELEMENT`, `*NSET`, `*ELSET`.

Access requires a Dassault Systèmes account or institutional login. The package stores the canonical URL, document ID, and a short scope note; it does not redistribute the documentation.

## 5. GitHub repositories

The GitHub REST API search covers `abaqus bridge`, `abaqus cable-stayed bridge`, `abaqus suspension bridge`, `abaqus arch bridge`, `abaqus box girder`, `abaqus bridge seismic`, `abaqus concrete damaged plasticity`, `abaqus python bridge`, and related terms. Metadata includes repository name, owner, description, stars, language, created/updated date, and URL.

Repositories are labelled `G####` and are included as practical scripting/example resources. They are not peer-reviewed evidence. Examples include:

- `zjkl19/AbaqusPython` — Abaqus Python scripts for bridge structures;
- `markusweberg/grenland_bridge_model` — cable-stayed bridge model;
- `Fei-hu111/Text-to-bridge` — text-to-bridge FEM workflow;
- `zzysmilezzy/abaqus-cae-bridge-skill` — Abaqus/CAE bridge connection;
- `seungwookseok/ABAQUS-version-CDPM2` — concrete damage plasticity VUMAT;
- `joesy3721/ABAQUS_CDP_TOOL` — CDP setup tool;
- `YB-LIM/CoMat` — CDP input generator;
- `amolshiro/OrthotropicBridgeDeck` — orthotropic deck macros.

## 6. Evidence excerpts

`scripts/extract_evidence.py` selects open-access PDFs across topics, downloads at most 18 MB per file, extracts text with `pypdf`, and keeps short sentences containing modelling keywords.

Current manifest: 15 documents, 120 excerpts. Documents include:

| Source | Topic | Title |
|---|---|---|
| `S0444` | cable-stayed | Analysis of Vertical Temperature Gradients and Their Effects on Hybrid Girder Cable-Stayed Bridges |
| `S0615` | fatigue | Corrosion-Fatigue Analysis of High-Strength Steel Wire… |
| `S0416` | segmental | Fatigue Life Evaluation of Orthotropic Steel Deck… |
| `S0683` | modal | Ambient Vibration Testing of a Pedestrian Bridge… |
| `S0534` | blast | Prestressed bridge deck responses to blast loads |
| `S0462` | foundation | Shaking Table Test and Numerical Simulation Study on Tunnel-Soil-Bridge Pile Structure Interaction System |
| `S0503` | segmental | Cyclic Testing on Seismic Behavior of Segmental Assembled CFST Bridge Pier… |
| `S0537` | cfrp | Numerical investigation on the fatigue life of non-cracked metallic plates repaired with bonded CFRP |
| `S0638` | cable-stayed | Research on the Damage Evolution Process of Steel Wire with Pre-Corroded Defects in Cable-Stayed Bridges |
| `S0280` | suspension | Ultimate Load-Bearing Capacity and Sustainable Performance of Pile Foundations of Yanji Suspension Bridge in Fault Zone… |
| `S0375` | box-girder | Simulation Study on Sunshine Temperature Field of a Concrete Box Girder of the Cable-Stayed Bridge |
| `S0446` | vehicle | A Vehicle–Bridge Interaction Element: Implementation in ABAQUS and Verification |
| `S0643` | steel | Parametric Study of Seismic Performance of Steel Bridges Pier Rehabilitated with Composite Connection |
| `S0402` | segmental | Modeling and Testing of a Composite Steel–Concrete Joint for Hybrid Girder Bridges |
| `S0335` | uhpc | Experimental Study on Flexural Resistance of UHPC Wet Joint Precast Reinforced Concrete Bridge Deck Slabs with Variable Cross-Section |

PDFs are not committed. Only short excerpts with page, source ID, DOI, and URL are stored in `data/evidence/snippets.jsonl`.

## 7. Limitations

- Metadata + abstracts + 120 excerpts, not full text for all records.
- OpenAlex coverage varies by year, language, and discipline; Chinese coverage is 131 records, not a complete CNKI/wanfang survey.
- Official documentation URLs require login; the metadata does not prove the content of a specific section in every release.
- Keyword relevance filtering can still include borderline records.
- GitHub repositories are a convenience sample, not a systematic survey.
- Graph `mentions` edges are derived from titles/abstracts/keywords, not manually verified for every source.
- Sentence-level excerpts can omit context; read the source before citing a specific claim.

## 8. Refresh procedure

```bash
python scripts/collect_sources.py
python scripts/enrich_sources.py
python scripts/normalize_sources.py
python scripts/extract_evidence.py      # optional; needs pypdf
python scripts/build_knowledge_base.py
python scripts/render_reference_index.py
python -m unittest discover -s tests -v
```

After rebuilding:

1. update counts in `README.md`, `README.zh-CN.md`, `docs/USER_GUIDE*.md`, `docs/EFFECTS*.md`, `docs/SOURCES.md`, `SKILL.md`;
2. refresh `web/data/*.json` copies;
3. refresh screenshots and diagrams if the layout changed;
4. check `CITATION.cff` version if appropriate.

The collector depends on network access to OpenAlex, GitHub, and open-access PDF hosts. If a source is unavailable, the collector logs a failure and continues; the corpus is a snapshot, not a live database.
