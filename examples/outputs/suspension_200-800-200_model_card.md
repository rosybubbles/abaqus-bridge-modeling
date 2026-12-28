# Model Card: 800 m main span suspension bridge

- Generated: 2026-12-28T02:55:07Z
- Archetype: `suspension`
- Generator: `generate_suspension`
- Input deck: `suspension_200-800-200.inp`
- Unit system: **SI (m, kg, s, N, Pa)**; gravity 9.81 m/s2; temperatures in K
- Target Abaqus release: not pinned; verify version-dependent keywords in your release

## Geometry and idealization

- `spans_m` = [200, 800, 200]
- `deck_width_m` = 28.0
- `deck_depth_m` = 3.0
- `deck_edge_width_m` = 0.8
- `transverse_beam_width_m` = 0.35
- `transverse_beam_depth_m` = 1.2
- `elements_per_span` = 12
- `tower_height_above_deck_m` = 100.0
- `tower_leg_offset_m` = 1.5
- `tower_width_m` = 2.0
- `tower_depth_m` = 2.0
- `sag_ratio` = 0.1
- `anchor_z_m` = -1.0
- `main_cable_area_m2` = 0.35
- `hanger_area_m2` = 0.008
- `cable_E_Pa` = 195000000000.0
- `cable_density_kg_m3` = 7850.0
- `pier_height_m` = 10.0
- `bearing_height_m` = 0.2
- `bearing_vertical_stiffness_N_per_m` = 2000000000.0
- `material_type` = concrete
- `material_name` = C50
- `E_Pa` = 34500000000.0
- `nu` = 0.2
- `density_kg_m3` = 2500.0
- `alpha_per_K` = 1e-05
- `zero_temperature_K` = 20.0
- `live_load_total_N` = 500000.0

## Materials and sections

- Structural material: `C50`, E = 34500000000.0 Pa, nu = 0.2, density = 2500.0 kg/m3, alpha = 1e-05 1/K
- Material model: `elastic`
- Section strategy: suspension sections; see the input deck for exact thickness/depth/width values.

## Analysis steps

- Requested types: ['static', 'modal']
- Modal modes: 10
- Moving load / influence-line steps: False

## Assumptions

- Three-span suspension bridge with two towers and ground anchorages at the deck ends.
- Main cable and hangers are tension-only T3D2 elements; main cable profile is parabolic in the main span and linear in side spans.
- Hangers below deck level near the anchorages are omitted because they would be slack/physically below the deck.
- Deck is a two-edge-girder grillage; towers are vertical beam legs with cross beams.
- Cable sag, anchor position and tower height must be calibrated against the real bridge; NLGEOM is enabled.

## Unknowns that must be resolved before design use

- main cable unstressed length
- actual sag
- anchor elevation
- tower saddle details

## Knowledge provenance

- Concepts: `archetype_suspension`, `el_t3d2`, `sec_truss`, `el_b31`, `con_anchor`, `an_static`, `pit_nonlinear_geometry`
- Sources: `M0008`, `M0013`, `M0047`, `S1066`, `S0849`, `S0744`

## Verification status

- **The deck has not been solved in Abaqus by this generator.**
- Run `python scripts/validate_inp.py <deck.inp>` for static checks.
- Run `python scripts/audit_realism.py <deck.inp> <spec.json>` for physical checks.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape with independent estimates.
- Nonlinear concrete, contact, cable slack, and version-dependent options require solver verification.

## Deck statistics

- nodes: 172
- elements: 279
- element_sets: 7
- materials: 2
- sections: 6
- equations: 10
- steps: 3

## What this model can and cannot answer

- It can answer global load path, bearing reactions, first-order member forces, and modal trends for the chosen idealization.
- It cannot answer local plate/slab stress, bond slip, local buckling, fatigue crack growth, or code compliance without a refined submodel and calibrated material data.
