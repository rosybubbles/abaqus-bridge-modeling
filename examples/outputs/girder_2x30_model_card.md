# Model Card: Two-span 2x30 m concrete girder bridge

- Generated: 2026-12-28T02:55:07Z
- Archetype: `girder_grillage`
- Generator: `generate_girder`
- Input deck: `girder_2x30.inp`
- Unit system: **SI (m, kg, s, N, Pa)**; gravity 9.81 m/s2; temperatures in K
- Target Abaqus release: not pinned; verify version-dependent keywords in your release

## Geometry and idealization

- `spans_m` = [30, 30]
- `deck_width_m` = 12.0
- `deck_depth_m` = 1.5
- `girder_count` = 4
- `girder_width_m` = 0.8
- `transverse_beam_width_m` = 0.35
- `transverse_beam_depth_m` = 1.3
- `transverse_spacing_m` = 5.0
- `pier_height_m` = 8.0
- `pier_width_m` = 1.6
- `pier_depth_m` = 1.2
- `pier_cap_depth_m` = 1.2
- `pier_cap_width_m` = 1.8
- `bearing_height_m` = 0.2
- `bearing_vertical_stiffness_N_per_m` = 2000000000.0
- `elements_per_span` = 10
- `material_type` = concrete
- `material_name` = C50
- `E_Pa` = 34500000000.0
- `nu` = 0.2
- `density_kg_m3` = 2500.0
- `alpha_per_K` = 1e-05
- `zero_temperature_K` = 20.0
- `live_load_total_N` = 500000.0
- `material_model` = elastic

## Materials and sections

- Structural material: `C50`, E = 34500000000.0 Pa, nu = 0.2, density = 2500.0 kg/m3, alpha = 1e-05 1/K
- Material model: `elastic`
- Section strategy: girder_grillage sections; see the input deck for exact thickness/depth/width values.

## Analysis steps

- Requested types: ['static', 'modal']
- Modal modes: 10
- Moving load / influence-line steps: False

## Assumptions

- Deck is represented by a 3D beam grillage with equivalent rectangular sections.
- Longitudinal fixed bearing is at the left abutment; all other bearings restrain transverse translation only.
- Piers are fixed at the base; pier caps are beam elements at bearing-seat level.
- Live load is a nodal patch at the centre of the longest span.

## Knowledge provenance

- Concepts: `archetype_girder`, `el_b31`, `el_springa`, `sec_beam_rect`, `con_bearing_fixed`, `con_bearing_expansion`, `load_gravity`, `an_static`
- Sources: `M0042`, `M0014`, `M0047`, `S1004`, `S0781`

## Verification status

- **The deck has not been solved in Abaqus by this generator.**
- Run `python scripts/validate_inp.py <deck.inp>` for static checks.
- Run `python scripts/audit_realism.py <deck.inp> <spec.json>` for physical checks.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape with independent estimates.
- Nonlinear concrete, contact, cable slack, and version-dependent options require solver verification.

## Deck statistics

- nodes: 130
- elements: 168
- element_sets: 5
- materials: 1
- sections: 4
- equations: 16
- steps: 3

## What this model can and cannot answer

- It can answer global load path, bearing reactions, first-order member forces, and modal trends for the chosen idealization.
- It cannot answer local plate/slab stress, bond slip, local buckling, fatigue crack growth, or code compliance without a refined submodel and calibrated material data.
