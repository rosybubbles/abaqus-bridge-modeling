# Advanced user guide

This guide covers the specification, generators, validation tools, 3D atlas, and extension points. It assumes you have read the quick start in `README.md`.

![System architecture](images/architecture.png)

## 1. Installation and layout

The repository is a self-contained skill package. The core tools use only the Python standard library.

```bash
git clone <your-repository-url> abaqus-bridge-modeling
cd abaqus-bridge-modeling
python -m unittest discover -s tests -v
```

Optional dependencies:

- `pypdf` — only for rebuilding `data/evidence/snippets.jsonl` from open-access PDFs.
- The built-in `scripts/serve_atlas.py` static server — no extra dependency.
- Abaqus 2023/2024 or another target release — to solve the generated decks.

The package has four layers:

| Layer | Files | Role |
|---|---|---|
| Source layer | `data/sources.json`, `data/evidence/` | 1,265 sources and 120 excerpts |
| Knowledge layer | `data/concepts.json`, `rules.json`, `archetypes.json`, `graph.json` | bilingual knowledge and 3D graph |
| Action layer | `scripts/` | retrieval, generation, validation, audit |
| Presentation layer | `web/`, `docs/`, `references/` | 3D atlas and documentation |

## 2. The modelling workflow

![Workflow](images/workflow.png)

The skill follows eight steps:

1. **Brief intake** — extract geometry, materials, supports, loads, objective, units, drawing source.
2. **Archetype** — choose the closest bridge family and idealization level.
3. **Units and axes** — fix one unit system and a right-handed global coordinate system.
4. **Load path** — deck → bearing → pier cap → pier → foundation; decide releases and fixities.
5. **Sections and materials** — derive section properties, select material models, record parameters.
6. **Mesh** — resolve the gradient; check through-thickness and web resolution.
7. **Steps and loads** — gravity, prestress, live load, modal/dynamic; enable NLGEOM where needed.
8. **Verify and deliver** — linter, auditor, Abaqus solve, reaction/modal/energy checks, model card.

The detailed procedure, refusal criteria, and output contract are in `references/00_workflow_and_contract.md`.

## 3. Specification reference

The generators read a JSON brief. The full schema is `templates/bridge_spec.schema.json`; a blank example is `templates/spec_template.json`.

### 3.1 Project block

```json
"project": {
  "name": "Two-span 2x30 m concrete girder bridge",
  "description": "Drawing S-01 rev. B; 12 m deck; four girders; 8 m piers."
}
```

`name` is used for the default output filename and model card title. `description` should reference the drawing or text source and revision.

### 3.2 Bridge block

Common fields:

| Field | Unit | Used by | Meaning |
|---|---|---|---|
| `type` | — | all | `girder`, `box_girder`, `cable_stayed`, `suspension`, `arch`, `truss`, `pier_foundation` |
| `spans_m` | m | all | span lengths; cable-stayed/suspension require three; arch/truss one |
| `continuity` | — | girder/box | `continuous` (default) or `simple` (single span only) |
| `deck_width_m` | m | girder/box/cable/susp/arch/truss | total deck width |
| `deck_depth_m` | m | girder/cable/susp/arch | deck or edge-girder depth |
| `deck_edge_width_m` | m | cable/susp/arch/truss | edge girder width |
| `girder_count` | — | girder | number of longitudinal girder lines |
| `girder_width_m` | m | girder | equivalent girder width |
| `transverse_beam_width_m` / `_depth_m` | m | girder/cable/susp/arch/truss | transverse beam dimensions |
| `transverse_spacing_m` | m | girder/cable | transverse beam spacing |
| `pier_height_m` | m | girder/box/cable/susp/pier | pier/pylon base height below bearing seat |
| `pier_width_m` / `pier_depth_m` | m | girder/box/pier | pier column section |
| `pier_cap_depth_m` / `pier_cap_width_m` | m | girder/box | pier cap beam section |
| `bearing_height_m` | m | girder/box/cable/susp/arch | vertical offset between deck and pier top |
| `bearing_vertical_stiffness_N_per_m` | N/m | girder/box/cable/susp/arch | vertical spring stiffness |
| `elements_per_span` | — | all | number of elements per span (minimum depends on type) |
| `material_type` | — | all | `concrete` or `steel` |
| `material_name` | — | all | Abaqus material name |
| `E_Pa`, `nu`, `density_kg_m3`, `alpha_per_K`, `zero_temperature_K` | SI | all | structural material |
| `material_model` | — | girder/box | `elastic` or `cdp` (concrete only) |
| `fc_Pa`, `ft_Pa` | Pa | CDP | compression/tension strength for the starter CDP tables |
| `live_load_total_N` | N | girder/box/cable/susp/arch/truss | total live load patch at the longest-span midspan |

Box-girder fields:

| Field | Meaning |
|---|---|
| `bottom_width_m` | bottom slab width |
| `girder_depth_m` | box depth |
| `top_thickness_m`, `bottom_thickness_m`, `web_thickness_m` | wall thicknesses |
| `cantilever_thickness_m` | cantilever slab thickness |
| `diaphragm_thickness_m` | diaphragm shell thickness |

Cable-stayed fields:

| Field | Meaning |
|---|---|
| `pylon_height_above_deck_m` | pylon top above deck |
| `pylon_leg_offset_m` | offset of each pylon leg outside the deck edge |
| `pylon_width_m`, `pylon_depth_m` | pylon leg section |
| `cables_per_side_per_pylon` | number of cable anchors per side of each pylon |
| `cable_area_m2`, `cable_E_Pa`, `cable_density_kg_m3`, `cable_alpha_per_K` | stay cable properties |

Suspension fields:

| Field | Meaning |
|---|---|
| `tower_height_above_deck_m` | tower top above deck |
| `tower_leg_offset_m`, `tower_width_m`, `tower_depth_m` | tower geometry |
| `sag_ratio` | main-span cable sag / main span (default 0.10) |
| `anchor_z_m` | anchor elevation relative to deck (default −1.0 m) |
| `main_cable_area_m2`, `hanger_area_m2` | cable/hanger areas |
| `cable_E_Pa`, `cable_density_kg_m3`, `cable_alpha_per_K` | cable properties |

Arch fields:

| Field | Meaning |
|---|---|
| `arch_rise_m` | arch rise |
| `arch_clearance_m` | deck elevation above arch crown |
| `arch_type` | `deck` (spandrel columns) or `tied` (tension hangers) |
| `arch_rib_offset_m`, `arch_rib_width_m`, `arch_rib_depth_m` | rib geometry |
| `spandrel_column_width_m`, `spandrel_column_depth_m` | column section |
| `arch_brace_width_m`, `arch_brace_depth_m` | cross-brace section |
| `hanger_area_m2` | tied-arch hanger area |

Truss fields:

| Field | Meaning |
|---|---|
| `truss_depth_m` | truss depth |
| `panel_length_m` | target panel length; actual = span / round(span/panel) |
| `truss_member_area_m2`, `brace_area_m2` | member and bracing areas |
| `deck_depth_m`, `deck_edge_width_m` | deck beam section |
| `deck_E_Pa`, `deck_density_kg_m3` | concrete deck properties |

Pier/foundation fields:

| Field | Meaning |
|---|---|
| `pile_spacing_x_m`, `pile_spacing_y_m` | 2×2 pile spacing |
| `cap_beam_width_m`, `cap_beam_depth_m` | cap beam section |
| `pile_length_m`, `pile_diameter_m`, `pile_segments` | pile geometry |
| `soil_lateral_stiffness_N_per_m`, `soil_tip_stiffness_N_per_m` | Winkler spring stiffness |
| `soil_spring_offset_m` | spring node offset |
| `vertical_load_N`, `lateral_load_N` | service load at pier top |

### 3.3 Analysis block

```json
"analysis": {
  "types": ["static", "modal"],
  "modal_modes": 10,
  "moving_load": false
}
```

- `static` creates gravity and (if `live_load_total_N > 0`) live load steps.
- `modal` creates a frequency step; if it follows static, it uses `PERTURBATION` to include the preloaded state.
- `moving_load: true` creates a sequence of quasi-static steps with a moving nodal load across the longest span. This is an influence-line approximation, not dynamic vehicle–bridge interaction.

### 3.4 Unknowns

Do not fill unknown geometry with defaults just to make the generator run. Omit the key, let the generator use its documented default only if acceptable, and list the missing value in the model card. The generated model card has an "Unknowns" section from the archetype metadata; add project-specific unknowns manually.

## 4. Generators in detail

### 4.1 Girder grillage

`generate_girder` builds:

- longitudinal B31 girders at `y_j = -B/2 + (j+0.5)B/n`;
- transverse B31 beams at supports, midspans, and every `transverse_spacing_m`;
- abutment fixed nodes and interior pier caps/columns;
- vertical SPRINGA bearings at each girder line;
- lateral equations on DOF 2; longitudinal fix at the left abutment only;
- gravity on deck, transverse, pier cap, and pier column;
- live load patch at the longest-span midspan;
- optional quasi-static moving-load steps;
- modal extraction.

Example result (`girder_2x30`): 130 nodes, 168 elements (156 B31 + 12 SPRINGA), 4 sections, 12 bearing springs, total mass 940,087.5 kg, audit pass.

### 4.2 Box-girder shell

`generate_box_girder` builds six shell strips per station:

- top-left cantilever, top center slab, top-right cantilever;
- bottom slab;
- left and right webs.

Normals are oriented outward: top +Z, bottom −Z, left web −Y, right web +Y. Diaphragms are single shell plates at supports. Bearings are springs under the web lines; pier caps/columns below. CDP material tables are generated when `material_model: "cdp"`.

Example result (`box_girder_40`): 82 nodes, 78 elements (74 S4R + 4 SPRINGA), mass 617,500 kg, audit pass.

### 4.3 Cable-stayed

`generate_cable_stayed` builds:

- three-span deck grillage with two edge girders and transverse beams;
- two pylon frames outside the deck with cross beams at bearing and top levels;
- fan/semi-fan stay cables from pylon top cross beam to deck edge anchors;
- tension-only `*TRUSS SECTION, NO COMPRESSION`;
- vertical bearing springs at abutments and pylon cross beams;
- lateral equations; longitudinal fix at the left abutment;
- static `NLGEOM=YES`, live load, modal.

The default has no initial cable prestress. Gravity equilibrium tensions the cables. Service-state pretension, construction stages, and cable loss must be calibrated before design use.

Example result (`cable_stayed_100-300-100`): 154 nodes, 247 elements (199 B31 + 40 T3D2 + 8 SPRINGA), 40 stay cables, mass 10,082,738.6 kg, audit pass.

### 4.4 Suspension

`generate_suspension` builds:

- three-span deck grillage with edge girders and transverse beams;
- two towers outside the deck with cross beams;
- main cables as tension-only T3D2 with a parabolic main span and linear side spans;
- hangers where the cable is above the deck;
- fixed anchor nodes at the deck ends;
- bearing springs at towers and abutments;
- static `NLGEOM=YES`, live load, modal.

Example result (`suspension_200-800-200`): 172 nodes, 279 elements, mass 27,820,592.3 kg, audit pass.

### 4.5 Arch

`generate_arch` builds:

- parabolic arch ribs with cross bracing;
- deck grillage above the arch;
- spandrel columns (`arch_type: "deck"`) or tension-only hangers (`arch_type: "tied"`);
- fixed arch springings and deck-end bearing springs;
- static `NLGEOM=YES`, live load, modal.

Example result (`arch_120`): 72 nodes, 120 elements, mass 1,656,169.9 kg, audit pass.

### 4.6 Truss

`generate_truss` builds:

- two truss planes with top/bottom chords, verticals, diagonals;
- top and bottom lateral bracing;
- deck center beam and transverse beams;
- pin supports at the left bottom-chord nodes, rollers at the right;
- static gravity, live load, modal.

Example result (`truss_100`): 55 nodes, 176 elements (144 T3D2 + 32 B31), mass 534,791.8 kg, audit pass.

### 4.7 Pier and foundation

`generate_pier_foundation` builds:

- pier column, 2×2 cap beam grid, four piles;
- lateral x/y soil springs at every pile node and a vertical tip spring;
- fixed ground nodes;
- static gravity and service vertical/lateral load; modal.

Example result (`pier_foundation`): 82 nodes, 85 elements (33 B31 + 52 SPRINGA), 52 soil springs, mass 348,500 kg, audit pass.

## 5. Command reference

### 5.1 `search_corpus.py`

```bash
python scripts/search_corpus.py "<query>" [--mode sources|concepts|rules|all] \
  [--top 8] [--language en|zh] [--year-min 2000] [--json]
```

The search is BM25 over the selected index. `--mode all` merges sources, concepts, and rules by score. Chinese queries are tokenized by character; English by word.

### 5.2 `generate_model.py`

```bash
python scripts/generate_model.py spec.json --out-dir out --name model [--no-audit]
```

Writes `<name>.inp`, `<name>_model_card.md`, `<name>_spec_used.json`, `<name>_source_trace.json`, `<name>_validate.json`, `<name>_audit.json`. The default runs both checks.

### 5.3 `validate_inp.py`

```bash
python scripts/validate_inp.py model.inp [--json]
```

Exit 0 if no errors, 1 otherwise. Warnings do not fail the run. The JSON report contains `errors`, `warnings`, `info`, `stats`, `units`, `ok`.

### 5.4 `audit_realism.py`

```bash
python scripts/audit_realism.py model.inp spec.json [--json] [--out audit.json]
```

Exit 0 for `pass` or `warn`, 1 for `fail`. The report contains `status`, `errors`, `warnings`, `info`, `metrics`, `checks`.

### 5.5 Knowledge and documentation scripts

```bash
python scripts/collect_sources.py        # OpenAlex metadata
python scripts/enrich_sources.py         # manuals + GitHub
python scripts/normalize_sources.py      # IDs, dedupe, cleaning
python scripts/extract_evidence.py       # OA PDF excerpts (needs pypdf)
python scripts/build_knowledge_base.py   # concepts/rules/archetypes/graph
python scripts/render_reference_index.py # Markdown indexes
python scripts/render_diagrams.py        # docs/images/*.png
```

## 6. Validation and audit interpretation

![Validation pipeline](images/validation.png)

### 6.1 Linter codes

Common errors:

| Code | Meaning | Typical fix |
|---|---|---|
| `E_NODE_DATA` | malformed `*NODE` line | id, x, y, z |
| `E_DUP_NODE` / `E_DUP_ELEMENT` | duplicate ID | renumber |
| `E_CONNECTIVITY` | wrong node count for element type | check element type/connectivity |
| `E_SECTION_SET` / `E_SECTION_MAT` | missing set/material | define set/material or fix name |
| `E_BEAM_DIMS` / `E_BEAM_ORI` | beam dimensions/orientation invalid | positive dimensions, non-zero orientation |
| `E_NO_SECTION` | element has no section | assign section |
| `E_GRAV_DENSITY` | gravity on material without density | add `*DENSITY` |
| `E_ZERO_SPRING` | zero-length SPRINGA | offset nodes |
| `E_UNIT_E` | SI declared but E too small | check Pa vs MPa |
| `E_BOUNDARY_NODE` / `E_CLOAD_NODE` | missing node/set | fix reference |
| `E_EQUATION_NODE` / `E_EQUATION_DOF` | bad equation | check node, DOF 1–6 |

Common warnings:

- `W_ORPHAN_NODE` — node not used by element/boundary/load/equation;
- `W_DUP_COORD` — duplicate coordinates; check whether intentional;
- `W_FREE_COMPONENT` — component without boundary support;
- `W_EQUATION_DUP` — same node/DOF appears in multiple equation terms;
- `W_MULTI_SECTION` — element assigned more than one section;
- `W_UNKNOWN_KEYWORD` — keyword not in the linter's known set; verify manually.

### 6.2 Audit codes

| Code | Meaning |
|---|---|
| `A_MISSING_DENSITY` | element material has no density |
| `A_GRAVITY_OMIT` | section-assigned elements not in gravity sets |
| `A_GRAVITY_DIR` | gravity not downward |
| `A_LIVE_SUM` | live-load sum differs from spec |
| `A_BEARING_COUNT` | bearing spring count mismatch |
| `A_CABLE_COUNT` / `A_CABLE_COMPRESSION` | cable count or tension-only flag issue |
| `A_SHELL_NORMAL` | top/bottom shell normals inconsistent |
| `A_SPAN_DEPTH`, `A_GIRDER_SPACING`, `A_PYLON_RATIO`, `A_TOWER_RATIO`, `A_SAG_RATIO`, `A_ARCH_RISE`, `A_TRUSS_DEPTH` | proportion warning |
| `A_TRUSS_SUPPORT` | support count mismatch |
| `A_PILE_COUNT` / `A_NO_SOIL_SPRING` | pile/soil spring issue |

The audit is a screening tool. It uses simplified mass integration (rectangular beam area, shell area × thickness, hex/tet volume) and should not be treated as a quantity take-off.

## 7. 3D atlas

![3D atlas](images/atlas-en.png)

### 7.1 Start

```bash
# from the repository root
python scripts/serve_atlas.py --port 8000
```

Open `http://127.0.0.1:8000/` (or `/web/`). The server maps both paths to `web/` and serves `/docs/` and `/references/` from the package root. The page loads `data/graph.json` and `data/archetypes.json`; source abstracts are loaded on demand from `data/sources.json`.

### 7.2 Controls

| Control | Action |
|---|---|
| Drag | orbit |
| Wheel / pinch | zoom |
| Right-drag / two-finger drag | pan |
| Search | find sources, concepts, rules, archetypes |
| Layers | show/hide sources, concepts, rules, archetypes |
| Source subfilters | all / manuals / repositories / Chinese |
| All on | reset all layers and source filter |
| Reset view | restore camera |
| Rotate | toggle auto-rotation |
| Aa | toggle labels |
| Focus | zoom to selected node |
| Inspector / Library / About | details, source table, methodology |
| EN / 中文 | switch language |

### 7.3 URL state

The selected node and language are written to the hash:

```text
http://127.0.0.1:8000/#node=archetype_cable_stayed&lang=zh
```

Use this to link a specific concept, rule, archetype, or source.

### 7.4 Library

The Library tab lists all 1,265 sources with title, authors, year, venue, type, and language. It filters by text, language, and type and paginates 25 per page. Clicking a row selects the source and opens its inspector with the full abstract.

### 7.5 Hosting

The site is static. GitHub Actions in `.github/workflows/pages.yml` publishes the repository root; the root `index.html` redirects to `web/`. If you deploy only `web/`, update the documentation links in `web/index.html` and `web/assets/app.js` from `../docs` to the correct location.

## 8. Worked example: two-span girder bridge

Spec: `examples/specs/girder_2x30.json`.

```bash
python scripts/generate_model.py examples/specs/girder_2x30.json \
  --out-dir examples/outputs --name girder_2x30
```

Output summary:

- 130 nodes, 168 elements: 156 B31 + 12 SPRINGA;
- element sets: `DECK_LONG`, `DECK_TRANS`, `PIER_CAP`, `PIER_COL`, `BEARING_SPRINGS`;
- 4 sections: deck longitudinal, deck transverse, pier cap, pier column;
- 12 bearing springs at 3 supports × 4 girders;
- 16 equations: 12 transverse + 4 longitudinal at the left abutment;
- 3 steps: `GRAVITY`, `LIVE_LOAD`, `MODAL`;
- total mass 940,087.5 kg; expected weight 9,222,258.4 N;
- applied live load 500,000 N;
- audit `pass`, no errors or warnings.

The model card records the assumptions: grillage idealization, fixed left bearing, fixed pier bases, and nodal live-load patch. It states that the deck has not been solved in Abaqus.

## 9. Worked example: cable-stayed bridge

Spec: `examples/specs/cable_stayed_100-300-100.json`.

- 154 nodes, 247 elements: 199 B31 + 40 T3D2 + 8 SPRINGA;
- 40 stay cables: 2 pylons × 2 sides × 5 cables × 2 planes;
- `*TRUSS SECTION, ELSET=STAY_CABLES, MATERIAL=CABLE_STEEL, NO COMPRESSION`;
- static gravity with `NLGEOM=YES`;
- total mass 10,082,738.6 kg;
- audit `pass`; cable count and pylon height/main span ratio (0.20) checks pass.

The model card lists unknowns: cable initial pretension, actual pylon leg inclination, construction sequence. The deck is a two-edge-girder grillage; local deck buckling requires a shell submodel.

## 10. Extending the package

### 10.1 Add a source

1. Add a record with `id`, `title`, `authors`, `year`, `type`, `language`, `venue`, `doi`, `url`, `abstract`, `source_api`.
2. Add it to `data/sources.json` (or extend the collector).
3. Run `normalize_sources.py` if you need ID normalization.
4. Run `build_knowledge_base.py` to rebuild the graph and website data.
5. Run tests.

### 10.2 Add a concept or rule

- Concepts live in `scripts/kb_concepts_core.py`, `kb_concepts_materials.py`, `kb_concepts_mesh.py`.
- Rules live in `scripts/kb_rules.py`.
- Use bilingual `name_en`/`name_zh` and `desc_en`/`desc_zh`; cite source IDs; add `related` IDs that exist.
- Rebuild with `build_knowledge_base.py`; the validator in tests checks references.

### 10.3 Add an archetype

1. Add a playbook dict in `scripts/kb_archetypes.py` (bilingual name, idealization, checks, limitations, source IDs, related concepts, generator name or `None`).
2. Add Chinese renderings in `ARCHETYPE_ZH`.
3. If it has a generator, add a function and register it in `generate_model.py`.
4. Add an example spec and generate outputs.
5. Rebuild the graph and run tests.

### 10.4 Change graph layout

The layout is in `build_knowledge_base.py`. Bridge types sit on a ring; concept families cluster; rules sit near related concepts; sources form a halo. Positions are normalized to a 150-unit radius. Keep coordinates finite and within ±200 for the tests.

### 10.5 Refresh documentation images

1. Start the site locally.
2. Capture `atlas-en.png`, `atlas-zh.png`, `inspector-en.png`, `inspector-zh.png`, `library-en.png`, `about-zh.png` at 1440×900.
3. Run `python scripts/render_diagrams.py` for architecture, workflow, validation, and archetype diagrams.
4. Update counts in README/docs if the corpus changed.

## 11. Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `ModuleNotFoundError` for a script | running from wrong directory | run from repo root or add `scripts` to `PYTHONPATH` |
| `FileNotFoundError` for `data/graph.json` | site served from wrong folder | serve `web/`; graph is in `web/data/` |
| Site stuck on loading | JSON fetch blocked or missing | use HTTP server; check browser console/network |
| Linter says `E_UNIT_E` | SI declared but E in MPa | convert E to Pa or change unit comment/system |
| Linter says `E_NO_SECTION` | element set not assigned | add section/spring/connector for every element |
| Linter says `E_GRAV_DENSITY` | gravity set includes material without density | add `*DENSITY` or remove from gravity set |
| Audit says `A_GRAVITY_OMIT` | structural set not in gravity | add set to `*DLOAD, GRAV` |
| Audit says `A_CABLE_COMPRESSION` | cable truss section missing `NO COMPRESSION` | add parameter |
| Abaqus fails to converge | nonlinear material/contact/step | smaller increments, viscosity, regularization, check constraints |
| Cable force negative | slack/compression or insufficient pretension | tension-only section, prestress calibration, check load case |
| Modal zero modes | missing support or disconnected part | trace load path; do not add arbitrary fixes |

## 12. Limits

- The generators are starter-model tools, not design automation.
- The corpus is metadata + abstracts + 120 excerpts; not all full texts are available.
- Official Abaqus documentation is login-protected; verify keyword details in your release.
- The linter/auditor cannot prove convergence or code compliance.
- Nonlinear concrete, contact, blast, seismic, VBI, and cable pretension require calibration and solver verification.

For the full review checklist, see `references/14_model_review_checklist.md`.
