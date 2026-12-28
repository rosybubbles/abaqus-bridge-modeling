# 00 — Workflow and model contract

This file is the operating procedure for the `abaqus-bridge-modeling` skill. It is written for an agent or engineer who must turn a drawing, sketch, or paragraph into a defensible Abaqus model.

## 1. Non-negotiable rules

1. **No invented keywords.** Every keyword, parameter, and data-line order must come from the Abaqus documentation entries in `data/sources.json` (`M0001`–`M0047`), a validated template in `examples/outputs/`, or the target release's own documentation.
2. **No silent unit mixing.** Declare one coherent unit system in the model card and use it for geometry, modulus, density, gravity, loads, sections, and spring stiffness.
3. **No invented geometry.** Missing spans, widths, depths, thicknesses, material grades, bearing types, and support conditions are listed as unknowns. A labelled assumption is allowed; an unlabelled guess is not.
4. **No black-box realism claim.** A clean syntax check is not proof of a correct model. The deck must be solved in the target Abaqus release and checked against equilibrium, frequencies, and independent estimates.
5. **No hidden idealization.** State what the model cannot answer. A grillage cannot report local slab stress; an elastic model cannot report cracking; a beam model cannot report local buckling.
6. **No fabricated citations.** Use source IDs from `data/sources.json`. If a claim has no source, mark it as engineering judgement and explain it.
7. **No compression in cables.** Stay cables, hangers, and main cables use tension-only truss sections (`NO COMPRESSION`) and are checked for positive tension.
8. **No shared deck–pier nodes at bearings.** A bearing releases rotation and often longitudinal movement. Sharing nodes turns it into a monolithic joint.
9. **No zero-length springs.** `SPRINGA` acts along the line between its nodes; offset the pier top by the bearing height.
10. **Disclose unverified items.** The generated deck is a starter model, not a signed design. List the items that require solver verification and engineering review.

## 2. Workflow

### Step 1 — Read the brief

Extract the following into a structured brief:

- bridge family and structural system (simply supported, continuous, cable-stayed, suspension, arch, truss, rigid frame, composite, railway, pedestrian);
- span layout, deck width, girder/box geometry, pier height, foundation type;
- material grades and section schedule;
- bearing types and fixity at each support;
- design loads and analysis objective;
- drawing source, revision, and unit system.

Record missing values as `unknowns`. Do not fill them with "typical" numbers unless the user accepts the assumption explicitly.

### Step 2 — Select the archetype and idealization level

Use the closest playbook in `references/01_bridge_archetypes.md`. Choose the lowest idealization level that answers the question:

| Level | Typical use | Cannot answer |
|---|---|---|
| Spine beam | global bending, influence lines, preliminary design | transverse distribution, slab stress, distortion |
| Beam grillage | global load path, bearing reactions, girder distribution, modal trends | local plate/slab stress, local buckling |
| Shell | box-girder webs/flanges, deck, diaphragms, torsion/distortion | bond slip, local bearing stress, detailed cracking |
| Solid | anchorage, bearing, pier cap, joint, local stress | whole-bridge efficiency |
| Hybrid | shell/solid submodel tied to a global model | anything outside the submodel boundary |

### Step 3 — Fix units and coordinates

Recommended systems:

- **SI (m, kg, s, N, Pa):** geometry in m, E in Pa, density in kg/m³, gravity 9.81 m/s². This is the default in the generators.
- **mm–t–s–N–MPa:** geometry in mm, E in MPa, density in t/mm³, gravity 9810 mm/s².

Use a right-handed global system: X along the bridge, Y transverse, Z upward. Generate deck, bearing, pier, and diaphragm coordinates from one station table.

### Step 4 — Build the load path before the mesh

Write the load path explicitly:

```text
deck → bearings → pier cap → pier → foundation/ground
```

For each interface, decide which translations and rotations are transferred. Then choose the corresponding constraint:

- bearing vertical stiffness → `SPRINGA` or `CONN3D2`;
- lateral restraint → `*EQUATION` or connector;
- no moment transfer → leave rotations free;
- monolithic frame joint → shared nodes or `*TIE` with moment transfer;
- soil → calibrated springs or continuum soil with contact.

### Step 5 — Define sections and materials

Derive section properties from the true geometry. For grillage models, record area, bending inertias, torsion constant, and mass. For shell models, use the true wall/slab thickness. For solid models, verify the material orientation and section assignment.

Select the material model by mechanism, not by habit:

- service-level global response → elastic;
- concrete cracking/crushing → CDP;
- steel yielding/ultimate → `*PLASTIC`;
- soil/rock → Mohr-Coulomb or Drucker-Prager;
- elastomeric bearing → hyperelastic + viscoelastic;
- thermal → conductivity, specific heat, expansion;
- research damage/corrosion → UMAT/VUMAT with verification.

### Step 6 — Mesh for the gradient

Choose element size from the gradient being resolved:

- at least 3–4 solid elements through a bending depth;
- at least 4–6 shell elements across a web depth;
- 8–12 beam elements per span for global grillage;
- finer mesh at bearings, diaphragms, anchorages, and load points;
- run at least three mesh densities for the target response.

### Step 7 — Sequence steps and loads

Typical sequence:

1. initial conditions and boundary conditions;
2. gravity equilibrium;
3. prestress or tendon/cable tensioning;
4. service live load;
5. modal extraction or dynamic excitation;
6. nonlinear pushover, blast, impact, or fatigue, if requested.

Do not combine gravity, prestress, and dynamic excitation in one initial increment.

### Step 8 — Verify and document

Run:

```bash
python scripts/validate_inp.py model.inp
python scripts/audit_realism.py model.inp spec.json
```

Then check in Abaqus:

- sum of reactions equals applied load;
- no rigid-body or spurious zero modes;
- first frequencies are physically plausible;
- deformed shape follows the intended load path;
- cable/hanger forces are positive;
- energy balance is acceptable for explicit runs;
- mesh sensitivity is reported.

Deliver the deck with a model card, source trace, validation report, and explicit unknowns.

## 3. Input contract

The generators accept a JSON brief. See `templates/bridge_spec.schema.json` for the full schema. A minimal example:

```json
{
  "project": {"name": "Two-span girder bridge"},
  "bridge": {
    "type": "girder",
    "spans_m": [30, 30],
    "deck_width_m": 12.0,
    "deck_depth_m": 1.5,
    "girder_count": 4,
    "pier_height_m": 8.0,
    "elements_per_span": 10,
    "live_load_total_N": 500000
  },
  "analysis": {"types": ["static", "modal"], "modal_modes": 10}
}
```

Supported `bridge.type` values:

| Value | Generator | Output idealization |
|---|---|---|
| `girder` | `generate_girder` | 3D beam grillage with piers, bearings, modal |
| `box_girder` | `generate_box_girder` | shell box girder with diaphragms and piers |
| `cable_stayed` | `generate_cable_stayed` | edge-girder deck, pylons, tension-only stay cables |
| `suspension` | `generate_suspension` | edge-girder deck, towers, main cables, hangers, anchors |
| `arch` | `generate_arch` | arch ribs, deck, spandrel columns or hangers |
| `truss` | `generate_truss` | pin-jointed 3D truss with deck grillage |
| `pier_foundation` | `generate_pier_foundation` | pier, cap, piles, Winkler soil springs |

Unsupported families (composite, railway, pedestrian, movable, segmental) use the playbooks in `references/01_bridge_archetypes.md` and the keyword cookbook in `references/10_abaqus_keyword_cookbook.md`; do not pretend a generator exists.

## 4. Output contract

Every generated model produces:

```text
<name>.inp
<name>_model_card.md
<name>_spec_used.json
<name>_source_trace.json
<name>_validate.json
<name>_audit.json
```

The model card records geometry, materials, sections, steps, assumptions, unknowns, source IDs, and verification status. The validation JSON is a static syntax/reference check. The audit JSON is a physical-realism check. Neither is a solver result.

## 5. Retrieval and grounding

Search the corpus before making a non-trivial modelling decision:

```bash
python scripts/search_corpus.py "cable-stayed modal cable tension" --top 8
python scripts/search_corpus.py "斜拉桥 车桥耦合" --top 8 --mode all
python scripts/search_corpus.py "concrete damaged plasticity" --mode concepts --top 6
python scripts/search_corpus.py "bearing spring zero length" --mode rules --top 6
```

Then read the relevant reference file and cite the source IDs in the model card. Do not cite a source you did not retrieve or verify.

## 6. When to stop and ask

Stop and ask for clarification when:

- the bridge family or structural system is ambiguous (e.g., "bridge" with no span or support description);
- the drawing lacks units or has conflicting dimensions;
- the bearing/support conditions are unknown and govern the response;
- the requested analysis is nonlinear or dynamic but the material/load data are missing;
- the requested output requires a local detail the chosen idealization cannot resolve;
- the target Abaqus release is unknown and the model depends on version-specific options.

A short list of unknowns is better than a confident wrong model.
