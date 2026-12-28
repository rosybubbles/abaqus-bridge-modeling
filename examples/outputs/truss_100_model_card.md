# Model Card: 100 m through truss bridge

- Generated: 2026-12-28T02:55:07Z
- Archetype: `truss`
- Generator: `generate_truss`
- Input deck: `truss_100.inp`
- Unit system: **SI (m, kg, s, N, Pa)**; gravity 9.81 m/s2; temperatures in K
- Target Abaqus release: not pinned; verify version-dependent keywords in your release

## Geometry and idealization

- `spans_m` = [100]
- `deck_width_m` = 12.0
- `truss_depth_m` = 10.0
- `panel_length_m` = 10.0
- `truss_member_area_m2` = 0.03
- `brace_area_m2` = 0.01
- `deck_edge_width_m` = 0.8
- `deck_depth_m` = 0.8
- `transverse_beam_width_m` = 0.35
- `transverse_beam_depth_m` = 0.8
- `material_type` = steel
- `material_name` = Q345
- `E_Pa` = 210000000000.0
- `nu` = 0.3
- `density_kg_m3` = 7850.0
- `alpha_per_K` = 1.2e-05
- `zero_temperature_K` = 20.0
- `deck_E_Pa` = 34500000000.0
- `deck_density_kg_m3` = 2500.0
- `live_load_total_N` = 300000.0

## Materials and sections

- Structural material: `Q345`, E = 210000000000.0 Pa, nu = 0.3, density = 7850.0 kg/m3, alpha = 1.2e-05 1/K
- Material model: `elastic`
- Section strategy: truss sections; see the input deck for exact thickness/depth/width values.

## Analysis steps

- Requested types: ['static', 'modal']
- Modal modes: 8
- Moving load / influence-line steps: False

## Assumptions

- Pin-jointed 3D truss with T3D2 members; deck is a separate beam grillage connected to the bottom chord nodes.
- Left bottom-chord nodes are pinned in x, y, z; right nodes are rollers restraining y and z.
- Panel count is rounded from the requested panel length; actual panel length is L / n_panels.
- Gusset stiffness, secondary bending and local buckling require a shell/solid submodel.

## Unknowns that must be resolved before design use

- member section schedule
- gusset detail
- lateral bracing layout

## Knowledge provenance

- Concepts: `archetype_truss`, `el_t3d2`, `sec_truss`, `con_bearing_expansion`, `an_buckle`, `an_static`
- Sources: `M0008`, `M0042`, `M0047`, `S1140`

## Verification status

- **The deck has not been solved in Abaqus by this generator.**
- Run `python scripts/validate_inp.py <deck.inp>` for static checks.
- Run `python scripts/audit_realism.py <deck.inp> <spec.json>` for physical checks.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape with independent estimates.
- Nonlinear concrete, contact, cable slack, and version-dependent options require solver verification.

## Deck statistics

- nodes: 55
- elements: 176
- element_sets: 4
- materials: 2
- sections: 4
- equations: 0
- steps: 3

## What this model can and cannot answer

- It can answer global load path, bearing reactions, first-order member forces, and modal trends for the chosen idealization.
- It cannot answer local plate/slab stress, bond slip, local buckling, fatigue crack growth, or code compliance without a refined submodel and calibrated material data.
