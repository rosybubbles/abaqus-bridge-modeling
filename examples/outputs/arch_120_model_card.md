# Model Card: 120 m deck arch bridge

- Generated: 2026-12-28T02:55:07Z
- Archetype: `arch`
- Generator: `generate_arch`
- Input deck: `arch_120.inp`
- Unit system: **SI (m, kg, s, N, Pa)**; gravity 9.81 m/s2; temperatures in K
- Target Abaqus release: not pinned; verify version-dependent keywords in your release

## Geometry and idealization

- `spans_m` = [120]
- `deck_width_m` = 12.0
- `deck_depth_m` = 1.2
- `deck_edge_width_m` = 0.8
- `transverse_beam_width_m` = 0.35
- `transverse_beam_depth_m` = 1.0
- `arch_rise_m` = 24.0
- `arch_clearance_m` = 1.5
- `arch_type` = deck
- `arch_rib_offset_m` = 0.5
- `arch_rib_width_m` = 0.8
- `arch_rib_depth_m` = 1.2
- `spandrel_column_width_m` = 0.6
- `spandrel_column_depth_m` = 0.6
- `arch_brace_width_m` = 0.4
- `arch_brace_depth_m` = 0.6
- `elements_per_span` = 16
- `pier_height_m` = 8.0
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

## Materials and sections

- Structural material: `C50`, E = 34500000000.0 Pa, nu = 0.2, density = 2500.0 kg/m3, alpha = 1e-05 1/K
- Material model: `elastic`
- Section strategy: arch sections; see the input deck for exact thickness/depth/width values.

## Analysis steps

- Requested types: ['static', 'modal']
- Modal modes: 8
- Moving load / influence-line steps: False

## Assumptions

- Single-span deck arch with parabolic ribs; deck is a two-edge-girder grillage at z = rise + clearance.
- Arch springings are fixed; deck ends are supported on vertical bearing springs with transverse restraint and one longitudinal fixed end.
- Deck arch uses spandrel columns; tied arch uses tension-only hangers. Both retain deck end supports for model stability.
- Rib cross braces are provided every fourth station; local plate buckling and masonry backfill are not modeled.

## Unknowns that must be resolved before design use

- actual arch axis
- rib section variation
- abutment stiffness
- backfill interaction

## Knowledge provenance

- Concepts: `archetype_arch`, `el_b31`, `el_t3d2`, `sec_beam_rect`, `con_arch_springing`, `an_buckle`, `an_static`
- Sources: `M0042`, `M0008`, `M0040`, `S0772`, `S0386`, `S0626`

## Verification status

- **The deck has not been solved in Abaqus by this generator.**
- Run `python scripts/validate_inp.py <deck.inp>` for static checks.
- Run `python scripts/audit_realism.py <deck.inp> <spec.json>` for physical checks.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape with independent estimates.
- Nonlinear concrete, contact, cable slack, and version-dependent options require solver verification.

## Deck statistics

- nodes: 72
- elements: 120
- element_sets: 6
- materials: 1
- sections: 5
- equations: 6
- steps: 3

## What this model can and cannot answer

- It can answer global load path, bearing reactions, first-order member forces, and modal trends for the chosen idealization.
- It cannot answer local plate/slab stress, bond slip, local buckling, fatigue crack growth, or code compliance without a refined submodel and calibrated material data.
