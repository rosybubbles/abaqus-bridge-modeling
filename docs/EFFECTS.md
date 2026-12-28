# Usage effects

This document shows what the package produces and where it changes the modelling workflow. The focus is on observable artifacts, not claims of design automation.

![3D atlas](images/atlas-en.png)

## 1. Before and after

A typical prompt: *"Model a two-span 30 m concrete girder bridge, 12 m wide, four girders, 8 m piers, for gravity and modal analysis."*

| Step | Generic LLM response without this package | With this package |
|---|---|---|
| Units | Often mixes m geometry with MPa modulus or kg/m³ density | Declares SI and checks E/density/gravity magnitudes |
| Geometry | Invents girder depth/section or omits pier height | Uses the brief; records defaults and unknowns in the model card |
| Bearings | Shares deck and pier nodes, or fixes all DOFs | Separates nodes, adds vertical SPRINGA, lateral equations, one longitudinal fixed point |
| Sections | Generic rectangular section with no orientation check | `*BEAM SECTION, SECTION=RECT` with explicit orientation and separate deck/transverse/cap/column sets |
| Materials | Elastic concrete without density, or no material model | Elastic or CDP with density, expansion, and unit-consistent tables |
| Loads | Static load only, no gravity or modal step | Gravity, live load patch, and `*FREQUENCY` with `PERTURBATION` |
| Verification | No checks; claims the deck is ready | Linter + auditor + model card + explicit "not solved in Abaqus" status |
| Traceability | No source trail | 168 concepts, 70 rules, 1,265 sources; model card cites concept/source IDs |

## 2. Generated artifacts

For `examples/specs/girder_2x30.json`:

```bash
python scripts/generate_model.py examples/specs/girder_2x30.json \
  --out-dir examples/outputs --name girder_2x30
```

Produces:

```text
girder_2x30.inp
girder_2x30_model_card.md
girder_2x30_spec_used.json
girder_2x30_source_trace.json
girder_2x30_validate.json
girder_2x30_audit.json
```

Key statistics:

| Artifact | Result |
|---|---|
| Nodes | 130 |
| Elements | 168 (156 B31 + 12 SPRINGA) |
| Element sets | 5 (`DECK_LONG`, `DECK_TRANS`, `PIER_CAP`, `PIER_COL`, `BEARING_SPRINGS`) |
| Sections | 4 |
| Equations | 16 (12 transverse + 4 longitudinal at the left abutment) |
| Steps | 3 (`GRAVITY`, `LIVE_LOAD`, `MODAL`) |
| Total mass | 940,087.5 kg |
| Expected weight | 9,222,258.4 N |
| Applied live load | 500,000 N |
| Linter | 0 errors, 0 warnings |
| Audit | `pass`, 0 errors, 0 warnings |

### 2.1 Input deck excerpts

Bearings are springs, not shared nodes:

```abaqus
*ELEMENT, TYPE=SPRINGA
...
*SPRING, ELSET=BEARING_SPRINGS
2.0E+09
```

Lateral restraint is an equation:

```abaqus
*EQUATION
2
1, 2, 1., 117, 2, -1.
```

The section orientation is explicit:

```abaqus
*BEAM SECTION, ELSET=DECK_LONG, MATERIAL=C50, SECTION=RECT
1.5, 0.8
0., 0., 1.
```

The modal step is a perturbation around the static state:

```abaqus
*STEP, NAME=MODAL, PERTURBATION
*FREQUENCY, EIGENSOLVER=LANCZOS
10,
*OUTPUT, FIELD, VARIABLE=PRESELECT
*END STEP
```

### 2.2 Model card

The model card records geometry, units, materials, assumptions, unknowns, source IDs, and verification status. Example:

```text
## Assumptions
- Deck is represented by a 3D beam grillage with equivalent rectangular sections.
- Longitudinal fixed bearing is at the left abutment; all other bearings restrain transverse translation only.
- Piers are fixed at the base; pier caps are beam elements at bearing-seat level.
- Live load is a nodal patch at the centre of the longest span.

## Verification status
- The deck has not been solved in Abaqus by this generator.
- Run validate_inp.py and audit_realism.py.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape.
```

### 2.3 Audit JSON

```json
{
  "status": "pass",
  "errors": [],
  "warnings": [],
  "metrics": {
    "total_mass_kg": 940087.5,
    "total_weight_N": 9222258.375,
    "applied_cload_sum_N": -500000.0,
    "span_depth_ratio": 20.0,
    "girder_spacing_m": 3.0,
    "validator_errors": 0,
    "validator_warnings": 0,
    "fixed_nodes": 9,
    "spring_elements": 12
  }
}
```

The audit is a screening report. It does not replace the Abaqus reaction check.

## 3. Failure detection

The test suite deliberately introduces two common errors and verifies that the linter catches them:

| Injected error | Linter result |
|---|---|
| Replace `E = 3.45E+10` Pa with `3.45E+04` while declaring SI | `E_UNIT_E`: SI declared but E is too small |
| Coincident nodes on a `SPRINGA` | `E_ZERO_SPRING`: zero-length spring |

Other checks include missing sections, missing density for gravity, element/section family mismatch, duplicate equation DOFs, orphan nodes, free components, and shell normals for box girders.

## 4. Seven archetypes, one command shape

```bash
python scripts/generate_model.py examples/specs/<name>.json --out-dir examples/outputs --name <name>
```

| Example | Nodes | Elements | Mass (kg) | Audit |
|---|---:|---:|---:|---|
| `girder_2x30` | 130 | 168 | 940,087.5 | pass |
| `box_girder_40` | 82 | 78 | 617,500.0 | pass |
| `cable_stayed_100-300-100` | 154 | 247 | 10,082,738.6 | pass |
| `suspension_200-800-200` | 172 | 279 | 27,820,592.3 | pass |
| `arch_120` | 72 | 120 | 1,656,169.9 | pass |
| `truss_100` | 55 | 176 | 534,791.8 | pass |
| `pier_foundation` | 82 | 85 | 348,500.0 | pass |

The models differ in idealization, elements, sections, constraints, and checks; the output contract is the same.

## 5. Grounded retrieval

Search is local, fast, and bilingual:

```bash
python scripts/search_corpus.py "cable-stayed bridge modal cable tension" --top 5
```

Example top hit:

```text
[22.02] S0381 (2023) Research on the Damage Diagnosis Model Algorithm of Cable-Stayed Bridges Based on Data Mining
         Sustainability | en | https://doi.org/10.3390/su15032347
```

Chinese query:

```bash
python scripts/search_corpus.py "斜拉桥 车桥耦合" --top 5 --mode all
```

Example top hit:

```text
[37.23] S0148 (2025) 移动荷载作用下曲线斜拉桥支座动态响应分析
         河北工程大学学报（自然科学版） | zh | ...
```

Concept and rule search:

```bash
python scripts/search_corpus.py "concrete damaged plasticity" --mode concepts --top 6
python scripts/search_corpus.py "bearing spring zero length" --mode rules --top 6
```

The model card can cite the returned source IDs; the 3D atlas exposes the same links visually.

## 6. 3D bilingual atlas

![Chinese atlas](images/atlas-zh.png)

What the site shows:

- **1,514 nodes, 7,599 edges** — 1,265 sources, 168 concepts, 70 rules, 11 archetypes.
- **Bridge-type ring** with 11 archetypes, concept clusters, rule nodes, and a source halo.
- **Search** across all node types with source IDs and metadata.
- **Inspector** with Abaqus keywords, best/avoid notes, checks, related concepts, and source links.
- **Source library** with 1,265 records, language/type filters, and full abstracts on demand.
- **Bilingual toggle** that translates the UI, concepts, rules, and archetype playbooks.

### 6.1 Cable-stayed inspector

![Cable-stayed inspector](images/inspector-en.png)

### 6.2 Chinese inspector

![斜拉桥详情](images/inspector-zh.png)

### 6.3 Source library

![Source library](images/library-en.png)

## 7. What still requires Abaqus

The package is explicit about the boundary:

- **Equilibrium:** sum of reactions vs applied loads, moment balance.
- **Modal:** first frequencies, mode shapes, mass participation, no spurious rigid modes.
- **Cable tension:** positive stay/hanger forces under service load.
- **Nonlinear concrete:** convergence, mesh sensitivity, damage vs test.
- **Contact/impact/blast:** energy balance, contact forces, element deletion calibration.
- **Explicit dynamics:** stable time step, mass scaling, hourglass/artificial energy.
- **Code compliance:** design checks against the governing code.
- **Version-specific keywords:** verify in the target Abaqus release.

A clean linter/audit is a starting point, not a result.

## 8. Reproducibility

Every generated model has:

- the exact merged spec (`*_spec_used.json`);
- the source trace (`*_source_trace.json`);
- the static validation JSON;
- the audit JSON;
- a model card with assumptions and unknowns.

The corpus build is scripted, the graph layout is deterministic, and the test suite runs with the Python standard library. Re-running the build on the same source metadata produces the same graph structure and counts.
