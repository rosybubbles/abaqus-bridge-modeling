# Architecture

![System architecture](images/architecture.png)

## 1. Design goals

The package is built around four constraints:

1. **Grounding before generation.** A modelling choice must be traceable to a source, an official keyword page, or an explicitly labelled assumption.
2. **Deterministic artifacts.** The same spec and generator version produce the same input deck, model card, and audit report.
3. **Separate checks.** Syntax/reference checks, physical-realism checks, and solver verification are distinct layers.
4. **Readable knowledge.** The knowledge base is available as JSON, Markdown, and a 3D bilingual graph; it is not hidden in prompts.

## 2. Data flow

```text
OpenAlex API ─┐
Abaqus docs ──┼─► sources.json ─► normalize ─► graph.json ─► web/data/graph.json
GitHub API ───┘                         │
                                        ├─► concepts.json ─┐
                                        ├─► rules.json ────┼─► references/*.md
                                        └─► archetypes.json┘

spec.json ─► generate_model.py ─► .inp + model_card + trace
                                      │
                                      ├─► validate_inp.py ─► validate.json
                                      └─► audit_realism.py ─► audit.json
                                      │
                                      └─► Abaqus solve ─► verification record
```

## 3. Corpus layer

`data/sources.json` is the single source of truth for provenance. Each record has:

```json
{
  "id": "S0444",
  "source_id": "S0444",
  "source_api": "OpenAlex",
  "title": "...",
  "authors": ["..."],
  "year": 2023,
  "type": "article",
  "language": "en",
  "venue": "...",
  "doi": "...",
  "url": "...",
  "oa_url": "...",
  "is_oa": true,
  "cited_by_count": 28,
  "abstract": "...",
  "keywords": ["..."],
  "openalex_work_id": "W...",
  "retrieved_at": "2026-12-28T...",
  "verification": "metadata_from_api"
}
```

Three source families share the file:

| Prefix | Family | Verification |
|---|---|---|
| `S####` | OpenAlex scholarly record | API metadata; DOI/URL; abstract reconstructed from inverted index |
| `M####` | Abaqus 2024 documentation entry | canonical portal URL, document ID, scope; login required |
| `G####` | GitHub repository | GitHub REST API metadata; public URL |

The collector records every query, page, returned count, and API cost in `queries`. Normalization removes out-of-domain records, deduplicates by DOI and normalized title, and renumbers IDs. The original OpenAlex work ID is retained.

## 4. Knowledge layer

### 4.1 Concepts

`data/concepts.json` contains 168 concepts in 11 families: workflow, bridge_type, element, section, material, constraint, mesh, analysis, load, output, pitfall.

Each concept has:

- `id`, `type`, bilingual `name_en`/`name_zh`, `desc_en`/`desc_zh`;
- `abaqus` keyword list;
- `best_for`, `avoid`, `checks`;
- `source_ids` (must resolve);
- `related` concept IDs (must resolve);
- `tags`.

### 4.2 Rules

`data/rules.json` contains 70 rules. Each rule has a category, severity (`critical`, `high`, `medium`), bilingual title and statement, `applies_to`, a `check` hook name, `source_ids`, and related concepts.

The rule set is deliberately small and actionable. It is not a design code.

### 4.3 Archetypes

`data/archetypes.json` contains 11 playbooks. Each has geometry, idealization, elements, sections, materials, constraints, mesh, analyses, loads, outputs, checks, limitations, source IDs, related concepts, and a generator name (or `null`). Seven have deterministic generators; four are playbooks only.

Chinese renderings for idealization, checks, and limitations are stored alongside the English fields.

### 4.4 Graph

`data/graph.json` has:

- `nodes` — sources, concepts, rules, archetypes, with bilingual labels, descriptions, colors, sizes, and 3D coordinates;
- `edges` — `related`, `supported_by`, `uses`, `governs`, `mentions`;
- `stats` — counts, languages, DOI/abstract/open-access counts;
- `concept_colors` — type colors used by the site.

Layout:

- bridge types on a 72-unit ring in the XY plane, facing the default camera;
- other concept families clustered around the origin;
- rules near their related concepts;
- archetypes near their related bridge types;
- sources on an outer halo (radius 104–190) blended between their primary topic direction and a deterministic isotropic direction;
- all positions normalized to a 150-unit radius.

The layout is deterministic: no random seed changes between builds.

## 5. Generation layer

`scripts/inp_model.py` is a small Abaqus input builder. It stores nodes, elements, sets, materials, sections, springs, equations, steps, and writes them in a readable order.

`scripts/bridge_generator.py` implements the common helpers and the girder/box generators:

- material blocks (elastic, CDP);
- beam/shell/truss/spring sections;
- static, live, modal, and moving-load step helpers;
- node sharing cache for intersections;
- equation and spring insertion.

`bridge_generator_special.py` implements cable-stayed and suspension; `bridge_generator_other.py` implements arch, truss, and pier/foundation.

`generate_model.py` merges the spec with defaults, dispatches to the generator, writes the deck and artifacts, and runs validation/audit unless `--no-audit` is passed.

### 5.1 Why deterministic templates

LLMs are good at proposing a modelling approach and poor at remembering exact keyword/data-line order across releases. The generators encode a small set of patterns that are checked by the linter and covered by tests. The agent's role is to select the archetype, fill the spec from the drawing, verify the idealization, and run the solver checks—not to improvise keywords.

### 5.2 What is intentionally not generated

- calibrated prestress stages and losses;
- contact/impact/blast;
- seismic time histories;
- vehicle–bridge interaction user elements;
- local solid submodels;
- design-code checks.

These require project-specific calibration and solver verification. The references and case patterns show how to extend the deck.

## 6. Validation layer

### 6.1 Static linter

`validate_inp.py` parses the deck into blocks and checks:

- node/element IDs and connectivity;
- set references;
- section/material references and element-family compatibility;
- beam dimensions/orientation, shell thickness, truss area, spring stiffness;
- material completeness and CDP tables;
- equation nodes/DOFs/coefficients and duplicate DOF warnings;
- boundary/load references and DOF ranges;
- gravity direction and density coverage;
- zero-length springs, orphan nodes, duplicate coordinates, free components;
- unit-system heuristics.

It is intentionally independent of Abaqus; it can run in CI and on a laptop.

### 6.2 Physical auditor

`audit_realism.py` recomputes mass from sections and densities and checks:

- gravity coverage/direction;
- live-load sum;
- bearing/pier/cable/pile counts;
- bridge proportions;
- shell normals;
- tension-only cable sections;
- truss supports.

The mass integration uses simple geometry (rectangular beam area, shell area × thickness, hex/tet volume). It is a screening tool, not a quantity take-off.

### 6.3 Solver verification

The final layer is Abaqus: equilibrium, modal properties, cable forces, convergence, energy balance, mesh sensitivity. The model card explicitly says the deck has not been solved unless the user or CI runs it.

## 7. Presentation layer

### 7.1 3D atlas

`web/index.html`, `web/assets/styles.css`, `web/assets/app.js` use vendored Three.js r128 and OrbitControls. No CDN is required.

Rendering:

- custom `THREE.Points` shader for glowing nodes, with per-node color and size;
- `THREE.LineSegments` for the knowledge core; source-to-concept links appear on selection;
- starfield, orbit controls, selected-node ring, HTML labels;
- ray-free picking by projecting visible nodes to screen space and selecting the nearest within a pixel threshold.

The base graph draws only non-source edges to keep the 1,265-source halo readable. Selecting a source shows all its concept links; selecting a concept shows explicit support and related links.

### 7.2 Bilingual UI

`UI` contains English and Chinese strings for all interface labels. Concept/rule/archetype content is read from `label_en`/`label_zh`, `desc_en`/`desc_zh`, and `*_zh` playbook fields. Source titles and abstracts remain in their original language.

### 7.3 Data loading

- `web/data/graph.json` — loaded at start (2.2 MB).
- `web/data/archetypes.json` — loaded at start (26 KB) for full playbook details.
- `web/data/sources.json` — loaded on first source selection (3.5 MB) for full abstracts.

The site must be served over HTTP; `file://` blocks fetch.

## 8. Reproducibility and tests

- `python -m unittest discover -s tests -v` runs 21 tests.
- Tests cover corpus counts/provenance, concept/rule/archetype references, graph integrity, website data, all seven generators, linter error detection, CDP generation, moving-load steps, bilingual search, and CLI artifacts.
- CI runs on Python 3.11 and checks that `web/data/graph.json` matches `data/graph.json`.

## 9. Trade-offs

| Decision | Benefit | Cost |
|---|---|---|
| Metadata-only corpus | redistributable, reproducible, no full-text storage | abstracts/excerpts only; not all papers read in full |
| Deterministic templates | inspectable, testable, low hallucination risk | limited to seven archetypes; no arbitrary geometry |
| Separate linter/auditor | fast, dependency-free CI | cannot prove convergence or code compliance |
| Vendored Three.js | works offline/GitHub Pages | 590 KB library in repo |
| Source halo without base edges | readable 1,265-source overview | source links appear only on selection |
| Chinese content in data | true bilingual knowledge | doubles text volume and maintenance |

## 10. Security and privacy

- No credentials, API keys, or personal data are stored.
- The corpus uses public metadata and open-access excerpts.
- The website has no analytics, tracking, or external script calls.
- Generated files are plain text; no executable content is fetched from sources.

## 11. Extending without breaking the contract

1. Keep `source_ids` valid.
2. Keep `concept.related` valid.
3. Keep generator output to the standard artifacts.
4. Run the linter/auditor and tests.
5. Update `web/data/` after rebuilding the graph.
6. Regenerate documentation counts and images if the corpus or layout changes.
