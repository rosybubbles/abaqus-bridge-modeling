# Model Card: 40 m single-cell box girder

- Generated: 2026-12-28T02:55:07Z
- Archetype: `box_girder_shell`
- Generator: `generate_box_girder`
- Input deck: `box_girder_40.inp`
- Unit system: **SI (m, kg, s, N, Pa)**; gravity 9.81 m/s2; temperatures in K
- Target Abaqus release: not pinned; verify version-dependent keywords in your release

## Geometry and idealization

- `spans_m` = [40]
- `deck_width_m` = 12.0
- `bottom_width_m` = 6.0
- `girder_depth_m` = 2.5
- `top_thickness_m` = 0.25
- `bottom_thickness_m` = 0.25
- `web_thickness_m` = 0.35
- `cantilever_thickness_m` = 0.2
- `diaphragm_thickness_m` = 0.3
- `elements_per_span` = 12
- `pier_height_m` = 8.0
- `pier_width_m` = 1.8
- `pier_depth_m` = 1.4
- `bearing_height_m` = 0.2
- `bearing_vertical_stiffness_N_per_m` = 2000000000.0
- `material_type` = concrete
- `material_name` = C50
- `E_Pa` = 34500000000.0
- `nu` = 0.2
- `density_kg_m3` = 2500.0
- `alpha_per_K` = 1e-05
- `zero_temperature_K` = 20.0
- `live_load_total_N` = 300000.0
- `material_model` = elastic

## Materials and sections

- Structural material: `C50`, E = 34500000000.0 Pa, nu = 0.2, density = 2500.0 kg/m3, alpha = 1e-05 1/K
- Material model: `elastic`
- Section strategy: box_girder_shell sections; see the input deck for exact thickness/depth/width values.

## Analysis steps

- Requested types: ['static', 'modal']
- Modal modes: 8
- Moving load / influence-line steps: False

## Assumptions

- Box girder is a single-cell shell model with true top/bottom/web thicknesses.
- Cantilevers are separate shell strips; diaphragms are single shell plates at supports.
- Bearings are vertical springs at the web lines; longitudinal fixed bearing is at the left abutment.
- Live load is a nodal patch on top-slab nodes at midspan; use a load patch or solid submodel for local deck stress.

## Knowledge provenance

- Concepts: `archetype_box_girder`, `el_s4r`, `sec_shell`, `con_diaphragm`, `con_bearing_fixed`, `con_bearing_expansion`, `mat_cdp`, `an_static`
- Sources: `M0016`, `M0037`, `M0047`, `S1004`, `S0690`, `S0996`

## Verification status

- **The deck has not been solved in Abaqus by this generator.**
- Run `python scripts/validate_inp.py <deck.inp>` for static checks.
- Run `python scripts/audit_realism.py <deck.inp> <spec.json>` for physical checks.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape with independent estimates.
- Nonlinear concrete, contact, cable slack, and version-dependent options require solver verification.

## Deck statistics

- nodes: 82
- elements: 78
- element_sets: 6
- materials: 1
- sections: 5
- equations: 6
- steps: 3

## What this model can and cannot answer

- It can answer global load path, bearing reactions, first-order member forces, and modal trends for the chosen idealization.
- It cannot answer local plate/slab stress, bond slip, local buckling, fatigue crack growth, or code compliance without a refined submodel and calibrated material data.
