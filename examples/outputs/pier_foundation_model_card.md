# Model Card: Pier and 2x2 pile foundation

- Generated: 2026-12-28T02:55:07Z
- Archetype: `pier_foundation`
- Generator: `generate_pier_foundation`
- Input deck: `pier_foundation.inp`
- Unit system: **SI (m, kg, s, N, Pa)**; gravity 9.81 m/s2; temperatures in K
- Target Abaqus release: not pinned; verify version-dependent keywords in your release

## Geometry and idealization

- `pier_height_m` = 10.0
- `pier_width_m` = 1.8
- `pier_depth_m` = 1.5
- `pile_spacing_x_m` = 3.0
- `pile_spacing_y_m` = 3.0
- `cap_beam_width_m` = 1.2
- `cap_beam_depth_m` = 1.5
- `pile_length_m` = 20.0
- `pile_diameter_m` = 1.0
- `pile_segments` = 5
- `soil_lateral_stiffness_N_per_m` = 50000000.0
- `soil_tip_stiffness_N_per_m` = 200000000.0
- `soil_spring_offset_m` = 0.5
- `vertical_load_N` = 5000000.0
- `lateral_load_N` = 500000.0
- `material_type` = concrete
- `material_name` = C50
- `E_Pa` = 34500000000.0
- `nu` = 0.2
- `density_kg_m3` = 2500.0
- `alpha_per_K` = 1e-05
- `zero_temperature_K` = 20.0

## Materials and sections

- Structural material: `C50`, E = 34500000000.0 Pa, nu = 0.2, density = 2500.0 kg/m3, alpha = 1e-05 1/K
- Material model: `elastic`
- Section strategy: pier_foundation sections; see the input deck for exact thickness/depth/width values.

## Analysis steps

- Requested types: ['static', 'modal']
- Modal modes: 8
- Moving load / influence-line steps: False

## Assumptions

- Pier, cap and piles are beam elements; soil is represented by Winkler springs along each pile.
- Pile section is an equivalent square of side pile_diameter_m; replace with a circular section for design.
- Lateral springs act in global x and y at every pile node; a vertical spring acts at each pile tip.
- Soil spring stiffness values are placeholders and must be calibrated to site-specific p-y/t-z/q-z curves.

## Unknowns that must be resolved before design use

- site soil profile
- p-y/t-z/q-z curves
- pile group interaction
- scour depth

## Knowledge provenance

- Concepts: `archetype_pier_foundation`, `el_b31`, `el_springa`, `con_soil_structure`, `mat_mohr_coulomb`, `an_soils`
- Sources: `M0014`, `M0015`, `M0047`, `S0832`, `S0462`, `S1128`

## Verification status

- **The deck has not been solved in Abaqus by this generator.**
- Run `python scripts/validate_inp.py <deck.inp>` for static checks.
- Run `python scripts/audit_realism.py <deck.inp> <spec.json>` for physical checks.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape with independent estimates.
- Nonlinear concrete, contact, cable slack, and version-dependent options require solver verification.

## Deck statistics

- nodes: 82
- elements: 85
- element_sets: 6
- materials: 1
- sections: 3
- equations: 0
- steps: 3

## What this model can and cannot answer

- It can answer global load path, bearing reactions, first-order member forces, and modal trends for the chosen idealization.
- It cannot answer local plate/slab stress, bond slip, local buckling, fatigue crack growth, or code compliance without a refined submodel and calibrated material data.
