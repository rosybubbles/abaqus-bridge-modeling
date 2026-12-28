---
name: abaqus-bridge-modeling
description: Grounded ABAQUS bridge modelling from a drawing, sketch, or text brief. Selects a bridge archetype, generates parametric input decks, audits model realism, and cites a bilingual 1,265-source knowledge graph.
license: MIT
metadata:
  version: "1.0.0"
  languages: ["en", "zh"]
  knowledge_sources: 1265
  concepts: 168
  rules: 70
  archetypes: 11
---

# ABAQUS Bridge Modelling

Use this skill when the user asks for an ABAQUS model of a bridge, a bridge modelling plan, an input deck, a model review, or a bridge-modelling knowledge lookup. The skill is bilingual: generated artifacts and code are in English, while the knowledge graph, concept descriptions, and documentation support English and Chinese.

## What this skill does

- Turns a bridge drawing, sketch, or paragraph into a structured modelling brief.
- Selects the closest bridge archetype and idealization level (spine, grillage, shell, solid, hybrid).
- Generates deterministic Abaqus input decks for seven archetypes: girder grillage, box-girder shell, cable-stayed, suspension, arch, truss, and pier/foundation.
- Validates input syntax and references with `scripts/validate_inp.py`.
- Audits mass, gravity coverage, bearing/cable counts, proportions, shell normals, and support stability with `scripts/audit_realism.py`.
- Retrieves evidence from a 1,265-source corpus with `scripts/search_corpus.py`.
- Produces a model card, source trace, and explicit unknowns.
- Serves an interactive 3D bilingual knowledge graph from `web/index.html`.

## Non-negotiable rules

1. Do not invent Abaqus keywords or parameter orders. Use the official manual entries (`M0001`–`M0047`), the keyword cookbook, or the target release's documentation.
2. Do not mix units. Declare one coherent system and write it in the model card. Check E, density, gravity, loads, and spring stiffness together.
3. Do not invent geometry or support conditions. List missing values as unknowns. A labelled assumption is acceptable; an unlabelled guess is not.
4. Do not call a syntax check a solved model. The generated deck has not been run in Abaqus unless you run it.
5. Do not share deck and pier nodes at bearings. Use springs/connectors plus equations; offset the pier top by the bearing height.
6. Do not allow cable compression. Use `TRUSS SECTION, NO COMPRESSION` for cables and hangers; check positive tension.
7. Do not hide the idealization. State what the model cannot answer (local stress, cracking, local buckling, bond slip, code compliance).
8. Do not fabricate citations. Use source IDs from `data/sources.json`.
9. Do not deliver without the model card. Geometry, units, materials, constraints, mesh, steps, assumptions, unknowns, sources, and verification status must be recorded.
10. Disclose unverified items. Nonlinear convergence, contact, cable slack, version-dependent keywords, and design-code compliance require engineering review.

## Workflow

### 1. Parse the brief

Read `references/00_workflow_and_contract.md`. Extract spans, deck width, depth, pier height, materials, supports, loads, analysis objective, drawing source, and units. Record unknowns.

### 2. Select the archetype

Read `references/01_bridge_archetypes.md`. Choose the lowest idealization that answers the question. Do not use a grillage to claim local slab stress; do not use a solid model for a whole bridge.

### 3. Search the evidence

Before a non-trivial decision, run:

```bash
python scripts/search_corpus.py "<query>" --top 8
python scripts/search_corpus.py "<中文查询>" --top 8 --mode all
```

Use the returned source IDs in the model card. Read the relevant reference file; do not cite a source you did not retrieve.

### 4. Build or adapt the spec

Use `templates/bridge_spec.schema.json` and the examples in `examples/specs/`. Supported types:

| `bridge.type` | Output |
|---|---|
| `girder` | 3D beam grillage with piers, bearings, modal |
| `box_girder` | shell box girder with diaphragms and piers |
| `cable_stayed` | edge-girder deck, pylons, tension-only cables |
| `suspension` | edge-girder deck, towers, main cables, hangers, anchors |
| `arch` | arch ribs, deck, spandrel columns or hangers |
| `truss` | pin-jointed 3D truss with deck grillage |
| `pier_foundation` | pier, cap, piles, Winkler soil springs |

For composite, railway, pedestrian, rigid-frame, movable, or segmental bridges, use the playbook and keyword cookbook; do not pretend a generator exists.

### 5. Generate

```bash
python scripts/generate_model.py examples/specs/girder_2x30.json \
  --out-dir examples/outputs --name girder_2x30
```

Outputs:

```text
<name>.inp
<name>_model_card.md
<name>_spec_used.json
<name>_source_trace.json
<name>_validate.json
<name>_audit.json
```

### 6. Validate and audit

```bash
python scripts/validate_inp.py examples/outputs/girder_2x30.inp
python scripts/audit_realism.py examples/outputs/girder_2x30.inp \
  examples/outputs/girder_2x30_spec_used.json
```

Fix all linter errors. Investigate every audit warning. The linter checks syntax, references, sections, materials, equations, loads, zero-length springs, orphan nodes, and unit heuristics. The auditor checks mass/weight, gravity coverage, bearing/cable/pile counts, proportions, shell normals, and support stability.

### 7. Solve and verify in Abaqus

Run the deck in the target release. Check:

- sum of reactions equals applied load and moments balance;
- no spurious rigid-body modes;
- first frequencies and mode shapes are plausible;
- cable/hanger forces are positive;
- deformed shape follows the load path;
- explicit energy balance is acceptable;
- mesh sensitivity is reported.

### 8. Deliver

Deliver the `.inp`, model card, source trace, validation/audit reports, and a short list of unresolved unknowns. State clearly that the deck is a starter model and has not been design-reviewed.

## Reference map

| File | Content |
|---|---|
| `references/00_workflow_and_contract.md` | workflow, input/output contract, refusal criteria |
| `references/01_bridge_archetypes.md` | 11 bridge archetypes and recipes |
| `references/02_elements_and_sections.md` | element selection, beam orientation, sections, equivalent properties |
| `references/03_materials.md` | elastic, CDP, steel, soil, UHPC, FRP, thermal, UMAT |
| `references/04_constraints_bearings.md` | tie/coupling/MPC/equation/contact, bearings, soil, prestress |
| `references/05_mesh_and_quality.md` | mesh density, convergence, hourglass, quality |
| `references/06_analysis_loads.md` | static, dynamic, modal, buckling, thermal, loads, step sequencing |
| `references/07_outputs_and_verification.md` | output variables, ODB, verification report |
| `references/08_pitfalls_and_fixes.md` | 50 failure modes with symptoms and fixes |
| `references/09_case_patterns.md` | 12 patterns distilled from the corpus |
| `references/10_abaqus_keyword_cookbook.md` | validated input-file patterns |
| `references/11_units_and_notation.md` | unit systems, conversions, signs |
| `references/12_glossary_zh_en.md` | bilingual glossary |
| `references/13_source_methodology.md` | corpus construction and limitations |
| `references/14_model_review_checklist.md` | review checklist |
| `references/15_concept_index.md` | all 168 concepts |
| `references/16_rule_index.md` | all 70 rules |
| `references/17_archetype_index.md` | all 11 archetypes |

## Knowledge base

- `data/sources.json` — 1,265 sources: 1,191 scholarly records, 47 official Abaqus 2024 documentation entries, 27 GitHub repositories; 131 Chinese-language records.
- `data/concepts.json` — 168 bilingual concepts in 11 families.
- `data/rules.json` — 70 rules with severity and verification hooks.
- `data/archetypes.json` — 11 bilingual bridge playbooks.
- `data/graph.json` — 1,514 nodes and 7,599 edges.
- `data/evidence/snippets.jsonl` — 120 short excerpts from 15 open-access papers.
- `web/index.html` — interactive 3D bilingual knowledge graph.

## Knowledge graph

Open the site through a local server:

```bash
# from the repository root
python scripts/serve_atlas.py --port 8000
# http://127.0.0.1:8000/
```

The site is dependency-free apart from vendored Three.js and OrbitControls. It includes search, layer filters, source library, inspector, English/Chinese toggle, and a 3D orbit view. Do not open `web/index.html` directly from `file://`; the JSON fetch will be blocked.

## Failure modes to watch

- Units: m geometry with MPa modulus; kg/m³ density in a mm–t model.
- Beam orientation: depth/width swapped by a 90° orientation error.
- Bearings: shared deck/pier nodes; zero-length springs; all bearings longitudinally fixed.
- Cables: missing `NO COMPRESSION`; negative cable force; no pretension calibration.
- Shells: inconsistent normals; one thickness for webs/slabs/diaphragms.
- CDP: stress table in MPa with Pa modulus; mesh-dependent softening; treating SDEG as crack width.
- Seismic: uniform body acceleration instead of support excitation.
- Vehicle: static midspan load instead of moving load/vehicle model.
- Modal: artificial constraints to suppress zero modes.
- Verification: clean linter output treated as proof of physical correctness.

## Limits

This skill is a modelling aid. It does not replace the Abaqus solver, a design code, or an engineer of record. The corpus is metadata + abstracts + 120 excerpts, not full text for every record. Official documentation entries require a Dassault Systèmes account. Verify all keywords, material parameters, and results in the target release.
