# ABAQUS Bridge Atlas

A provenance-grounded skill for ABAQUS bridge modelling, with a bilingual 3D knowledge graph.

This repository turns a bridge drawing, sketch, or paragraph into a structured modelling brief, a deterministic ABAQUS input deck, a model card, and a physical-realism audit. It is backed by a metadata-only corpus of 1,265 sources (1,191 scholarly records, 47 official Abaqus 2024 documentation entries, and 27 GitHub repositories), 168 bilingual concepts, 70 modelling rules, and 11 bridge archetypes.

It is built for a specific failure mode of LLM-assisted finite element work: commands that look plausible but do not match the real bridge geometry, supports, sections, or load path. The skill therefore separates three things that are often conflated:

1. Knowledge — what real sources and Abaqus documentation actually say.
2. Generation — a deterministic, inspectable input deck with declared assumptions.
3. Verification — static checks, physical checks, and an explicit solver run.

![ABAQUS Bridge Atlas 3D knowledge graph](docs/images/atlas-en.png)

## What is in the package

| Component | Count / path | Purpose |
|---|---:|---|
| Source corpus | 1,265 records in `data/sources.json` | Metadata, abstracts, DOI/URL, provenance |
| Chinese-language sources | 131 | Chinese bridge modelling literature |
| Official Abaqus documentation entries | 47 | Keywords, guides, theory, verification |
| GitHub repositories | 27 | Scripts, examples, CDP tools |
| Evidence excerpts | 120 sentences from 15 OA papers | Short cited modelling evidence |
| Concepts | 168 in `data/concepts.json` | Bilingual, with Abaqus keywords and sources |
| Rules | 70 in `data/rules.json` | Severity, verification hook, sources |
| Archetypes | 11 in `data/archetypes.json` | Geometry-to-model playbooks |
| 3D graph | 1,514 nodes, 7,599 edges | Interactive bilingual atlas in `web/` |
| Parametric generators | 7 | Girder, box girder, cable-stayed, suspension, arch, truss, pier/foundation |
| Static checks | `scripts/validate_inp.py` | Syntax, references, sections, materials, equations, units |
| Physical audit | `scripts/audit_realism.py` | Mass, gravity, bearing/cable counts, proportions, normals |

## Quick start

Requirements: Python 3.10+ for the core tools (standard library only). `pypdf` is needed only to rebuild evidence excerpts. Node.js is not required to use the site; Three.js is vendored.

```bash
git clone <your-repository-url> abaqus-bridge-modeling
cd abaqus-bridge-modeling

# Run the test suite
python -m unittest discover -s tests -v

# Search the corpus
python scripts/search_corpus.py "cable-stayed modal cable tension" --top 6

# Generate and audit a two-span girder bridge
python scripts/generate_model.py examples/specs/girder_2x30.json \
  --out-dir examples/outputs --name girder_2x30

# Validate and audit explicitly
python scripts/validate_inp.py examples/outputs/girder_2x30.inp
python scripts/audit_realism.py examples/outputs/girder_2x30.inp \
  examples/outputs/girder_2x30_spec_used.json

# Open the 3D atlas (serves both / and /web/)
python scripts/serve_atlas.py --port 8000
# http://127.0.0.1:8000/
```

Do not open `web/index.html` directly from `file://`; browsers block the JSON fetch. Use the local server or GitHub Pages.

After publishing, set `REPO_URL` at the top of `web/assets/app.js` to your repository URL so the GitHub button points to the right place.

## Install as an agent skill

The repository root is the skill directory: `SKILL.md`, `scripts/`, `references/`, `data/`, `templates/`, and `web/` sit together.

For an agent that discovers skills from a directory such as `~/.agents/skills` or `~/.claude/skills`:

```bash
git clone <your-repository-url> ~/.agents/skills/abaqus-bridge-modeling
```

Then ask the agent to use `abaqus-bridge-modeling` for a bridge modelling task. The skill instructs the agent to:

1. parse the brief and list unknowns;
2. select a bridge archetype and idealization level;
3. search the corpus and read the relevant reference;
4. generate or adapt a spec;
5. run the linter and auditor;
6. solve in Abaqus and check reactions, modes, and convergence;
7. deliver the deck with a model card and source trace.

The skill is intentionally conservative. It refuses to invent missing geometry, mix units, share deck/pier nodes at bearings, allow cable compression, or claim a model is correct without a solver run.

## The 3D knowledge graph

The site in `web/` is a dependency-free (apart from vendored Three.js/OrbitControls) interactive atlas:

- 3D orbit view of 1,514 nodes and 7,599 links.
- English / 中文 toggle for the interface, concepts, rules, and archetype playbooks.
- Search across sources, concepts, rules, and archetypes.
- Layer filters for sources, concepts, rules, archetypes; source subfilters for manuals, repositories, and Chinese records.
- Inspector with Abaqus keywords, best/avoid notes, checks, related concepts, and source links.
- Source library with language/type filters, pagination, and full abstracts loaded on demand.
- Selected-node provenance: source-to-concept links are hidden in the overview and revealed when a node is selected.
- Shareable URL hash (`#node=...&lang=zh`).

| English | 中文 |
|---|---|
| ![English atlas](docs/images/atlas-en.png) | ![中文知识图谱](docs/images/atlas-zh.png) |
| ![Cable-stayed inspector](docs/images/inspector-en.png) | ![斜拉桥详情](docs/images/inspector-zh.png) |

The graph is generated from `data/graph.json`; every source node links to its URL and every knowledge node cites source IDs. The layout is deterministic: bridge types sit on a readable ring, concept families cluster by type, rules sit near their related concepts, and sources form an outer halo biased toward their primary topic.

## Bridge archetypes and generators

![Seven generators and eleven playbooks](docs/images/archetypes.png)

| `bridge.type` | Generator | Idealization | Example |
|---|---|---|---|
| `girder` | `generate_girder` | 3D beam grillage, piers, bearing springs, modal | `examples/specs/girder_2x30.json` |
| `box_girder` | `generate_box_girder` | shell box girder, diaphragms, piers | `examples/specs/box_girder_40.json` |
| `cable_stayed` | `generate_cable_stayed` | edge-girder deck, pylons, tension-only cables | `examples/specs/cable_stayed_100-300-100.json` |
| `suspension` | `generate_suspension` | edge-girder deck, towers, main cables, hangers, anchors | `examples/specs/suspension_200-800-200.json` |
| `arch` | `generate_arch` | arch ribs, deck, spandrel columns or hangers | `examples/specs/arch_120.json` |
| `truss` | `generate_truss` | pin-jointed 3D truss, deck grillage | `examples/specs/truss_100.json` |
| `pier_foundation` | `generate_pier_foundation` | pier, cap, piles, Winkler soil springs | `examples/specs/pier_foundation.json` |

Composite, railway, pedestrian, rigid-frame, movable, and segmental bridges have playbooks in `references/01_bridge_archetypes.md` and keyword patterns in `references/10_abaqus_keyword_cookbook.md`, but no parametric generator. The skill does not pretend otherwise.

### What a generated model contains

```text
<name>.inp                    Abaqus input deck
<name>_model_card.md          geometry, units, materials, constraints, assumptions, unknowns, sources
<name>_spec_used.json         merged specification actually used
<name>_source_trace.json      concept/rule/source IDs
<name>_validate.json          static syntax/reference check
<name>_audit.json             physical-realism audit
```

The generators use SI (m, kg, s, N, Pa). They produce static gravity, optional live load, optional quasi-static moving-load steps, and modal extraction. They do not generate calibrated prestress stages, contact, blast, seismic time histories, or vehicle–bridge interaction user elements. Those require the playbooks and a solver run.

## Validation and realism audit

![Validation pipeline](docs/images/validation.png)

`validate_inp.py` checks:

- keyword recognition and node/element references;
- element connectivity counts and duplicate IDs;
- section/material references and element type compatibility;
- beam orientation vectors, shell thickness, truss area, spring stiffness;
- material completeness, including CDP hardening/softening;
- equation node/DOF/coefficient validity and duplicate-DOF warnings;
- boundary/load references and DOF ranges;
- gravity direction and density coverage;
- zero-length springs, orphan nodes, duplicate coordinates, free components;
- unit-system heuristics.

`audit_realism.py` checks:

- structural mass and expected weight from sections and densities;
- gravity coverage and direction;
- live-load sum against the spec;
- bearing, pier, cable, and pile counts;
- span/depth, rise/span, sag ratio, pylon/tower height ratios;
- shell normal orientation for box girders;
- tension-only cable sections;
- truss support count.

Neither tool proves convergence or physical correctness. The final check is an Abaqus run: reaction equilibrium, no spurious rigid-body modes, plausible frequencies and mode shapes, positive cable forces, acceptable energy balance, and mesh sensitivity.

## Corpus and provenance

The corpus is metadata-only. It does not redistribute full papers or official documentation.

- OpenAlex: 1,191 records from 37 queries (5 core pages, 24 targeted topics, 8 Chinese-language queries), with deterministic relevance filters and deduplication.
- Abaqus 2024 documentation: 47 entries pointing to `help.3ds.com/2024/English/...`, covering guides and keyword pages. Access requires a Dassault Systèmes account or institutional login.
- GitHub: 27 public repositories found through the GitHub REST API.
- Evidence: 120 short sentences from 15 open-access PDFs, stored with page, source ID, DOI, and URL in `data/evidence/snippets.jsonl`.

Full methodology, limitations, and reproduction commands are in [`references/13_source_methodology.md`](references/13_source_methodology.md). The source IDs are stable within this release; if the corpus is refreshed, counts and IDs can change.

## Repository layout

```text
abaqus-bridge-modeling/
├── SKILL.md                     agent skill instructions
├── README.md                    English overview (this file)
├── README.zh-CN.md              Chinese overview
├── LICENSE                      MIT for code
├── DATA_LICENSE.md              CC BY 4.0 for original docs/data; third-party rights noted
├── THIRD_PARTY_NOTICES.md       Three.js/OrbitControls and source notices
├── CITATION.cff                 citation metadata
├── Makefile                     common commands
├── requirements.txt             optional evidence-extraction dependency
├── references/                  18 technical reference files (workflow, elements, materials, ...)
├── data/
│   ├── sources.json             1,265 records
│   ├── concepts.json            168 bilingual concepts
│   ├── rules.json               70 rules
│   ├── archetypes.json          11 playbooks
│   ├── graph.json               1,514 nodes, 7,599 edges
│   └── evidence/                120 cited excerpts + manifest
├── templates/
│   ├── bridge_spec.schema.json  input JSON Schema
│   └── spec_template.json       blank brief
├── scripts/
│   ├── collect_sources.py       OpenAlex collection
│   ├── enrich_sources.py        manuals + GitHub
│   ├── normalize_sources.py     IDs, dedupe, cleaning
│   ├── extract_evidence.py      OA PDF excerpts
│   ├── build_knowledge_base.py  concepts/rules/archetypes/graph
│   ├── search_corpus.py         BM25 retrieval
│   ├── generate_model.py        parametric deck + model card
│   ├── validate_inp.py          static validator
│   ├── audit_realism.py         physical-realism auditor
│   ├── render_diagrams.py       documentation figures
│   └── render_reference_index.py
├── examples/
│   ├── specs/                   7 example briefs
│   └── outputs/                 generated decks, cards, audits
├── tests/                       21 unit/integration tests
├── web/                         interactive 3D atlas
├── docs/                        bilingual user guides, effects, images
└── .github/workflows/           CI and GitHub Pages
```

## Usage details

### Search

```bash
python scripts/search_corpus.py "concrete damaged plasticity" --mode concepts --top 6
python scripts/search_corpus.py "bearing spring zero length" --mode rules --top 6
python scripts/search_corpus.py "斜拉桥 车桥耦合" --top 8 --mode all
python scripts/search_corpus.py "thermal box girder" --language en --year-min 2018
```

The search is BM25 over titles, abstracts, keywords, venues, and authors, with a phrase bonus. Chinese queries use character tokens; results include source IDs, venues, URLs, and abstracts.

### Generate

```bash
python scripts/generate_model.py examples/specs/cable_stayed_100-300-100.json \
  --out-dir examples/outputs --name cable_stayed_100-300-100
```

The generator writes the deck and runs the linter/auditor unless `--no-audit` is passed. Use `--name` to control output filenames.

### Validate and audit separately

```bash
python scripts/validate_inp.py examples/outputs/cable_stayed_100-300-100.inp --json
python scripts/audit_realism.py examples/outputs/cable_stayed_100-300-100.inp \
  examples/outputs/cable_stayed_100-300-100_spec_used.json --json
```

Exit code is 0 when the check passes (audit may return `warn` with exit 0) and 1 on failure.

### Review a model

Use `references/14_model_review_checklist.md`. The short version:

1. Units and gravity.
2. Load path and bearing releases.
3. Section derivation and beam orientation.
4. Material model and parameters.
5. Mesh resolution and convergence.
6. Step sequence and nonlinearity.
7. Reaction equilibrium, frequencies, cable forces, energy.
8. Model card and unresolved unknowns.

## Documentation

| Document | Content |
|---|---|
| [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) | Advanced English guide: spec reference, generators, validation, website, extending |
| [`docs/USER_GUIDE.zh-CN.md`](docs/USER_GUIDE.zh-CN.md) | 中文高级使用说明 |
| [`docs/EFFECTS.md`](docs/EFFECTS.md) | English usage effects: before/after examples, generated artifacts, screenshots |
| [`docs/EFFECTS.zh-CN.md`](docs/EFFECTS.zh-CN.md) | 中文使用效果说明 |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | Data flow, graph schema, generator design, validation layers |
| [`docs/SOURCES.md`](docs/SOURCES.md) | Corpus counts, source families, provenance, refresh procedure |
| [`references/`](references/) | 18 technical reference files and indexes |

![Workflow](docs/images/workflow.png)

## Testing

```bash
python -m unittest discover -s tests -v
```

The suite covers corpus integrity, concept/rule/archetype references, graph integrity, website data, all seven generators, linter error detection (bad units, zero-length spring), CDP generation, moving-load steps, search in English and Chinese, and the CLI artifacts. It uses only the standard library.

GitHub Actions runs the same tests on Python 3.11 and checks that the website data matches the generated graph.

## Limits and honesty

- Not a solver. The generated deck has not been solved in Abaqus unless you or CI runs it. A clean linter/audit is necessary but not sufficient.
- Metadata-only corpus. 1,265 records are metadata + abstracts + 120 excerpts, not full text for every record. Chinese coverage (131 records) is not a complete CNKI/wanfang survey.
- Official docs require login. The 47 documentation entries point to the canonical portal; verify keyword details against your target release.
- Version dependence. Abaqus keywords and defaults change across releases. Pin the target release and test the deck.
- Idealization limits. A grillage cannot report local slab stress; an elastic model cannot report cracking; a beam model cannot report local buckling; a soil spring model cannot capture 3D pile–soil–pile interaction.
- No design compliance claim. The skill does not certify a bridge against a code. An engineer of record must review the model and results.

## Extending

- Add a source: extend `scripts/collect_sources.py` or append a curated record with a real URL and provenance, then run `normalize_sources.py` and `build_knowledge_base.py`.
- Add a concept/rule: edit `scripts/kb_concepts_.py` or `scripts/kb_rules.py`, add source IDs, rebuild the graph, and run tests.
- Add an archetype: add a playbook to `scripts/kb_archetypes.py`, add a generator or mark `generator: null`, add an example spec, and regenerate.
- Change the graph layout: edit `build_knowledge_base.py`; positions are deterministic.
- Refresh screenshots: run the site locally and capture the views listed in `docs/USER_GUIDE.md`.

## Citation

If you use this package in research or a report, cite the repository and the original sources you relied on. A `CITATION.cff` is included for the package; the source records contain their own DOIs/URLs.

## License

- Code (`scripts/`, `tests/`, `web/assets/app.js`, `web/index.html`, `web/assets/styles.css`): MIT.
- Original documentation, concepts, rules, archetypes, diagrams, and generated examples: CC BY 4.0.
- Third-party metadata and abstracts: remain subject to the original source terms. The corpus stores metadata and short excerpts for research/provenance; it does not redistribute full papers or official Abaqus documentation.

See [`LICENSE`](LICENSE), [`DATA_LICENSE.md`](DATA_LICENSE.md), and [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

## Acknowledgements

OpenAlex for scholarly metadata; Dassault Systèmes SIMULIA for the Abaqus documentation portal; the authors and repositories whose work is indexed in the corpus. The package is independent and is not affiliated with or endorsed by Dassault Systèmes.
