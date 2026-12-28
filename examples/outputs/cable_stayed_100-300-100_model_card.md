# Model Card: 300 m main span cable-stayed bridge

- Generated: 2026-12-28T02:55:07Z
- Archetype: `cable_stayed`
- Generator: `generate_cable_stayed`
- Input deck: `cable_stayed_100-300-100.inp`
- Unit system: **SI (m, kg, s, N, Pa)**; gravity 9.81 m/s2; temperatures in K
- Target Abaqus release: not pinned; verify version-dependent keywords in your release

## Geometry and idealization

- `spans_m` = [100, 300, 100]
- `deck_width_m` = 30.0
- `deck_depth_m` = 3.0
- `deck_edge_width_m` = 0.8
- `transverse_beam_width_m` = 0.35
- `transverse_beam_depth_m` = 1.2
- `transverse_spacing_m` = 10.0
- `elements_per_span` = 10
- `pylon_height_above_deck_m` = 60.0
- `pylon_leg_offset_m` = 1.0
- `pylon_width_m` = 1.6
- `pylon_depth_m` = 1.6
- `cables_per_side_per_pylon` = 5
- `cable_area_m2` = 0.006
- `cable_E_Pa` = 195000000000.0
- `cable_density_kg_m3` = 7850.0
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
- `live_load_total_N` = 500000.0

## Materials and sections

- Structural material: `C50`, E = 34500000000.0 Pa, nu = 0.2, density = 2500.0 kg/m3, alpha = 1e-05 1/K
- Material model: `elastic`
- Section strategy: cable_stayed sections; see the input deck for exact thickness/depth/width values.

## Analysis steps

- Requested types: ['static', 'modal']
- Modal modes: 10
- Moving load / influence-line steps: False

## Assumptions

- Three-span fan/semi-fan cable-stayed layout with two pylons; deck is a two-edge-girder grillage.
- Stay cables are tension-only T3D2 elements with no initial prestress; gravity equilibrium tensions them.
- Pylon legs are vertical and outside the deck; cross beams at bearing and top levels transfer cable and bearing forces.
- A longitudinal fixed bearing is provided at the left abutment; all other bearings restrain transverse translation.
- Service-state cable pretension and construction stages must be calibrated before design use.

## Unknowns that must be resolved before design use

- cable initial pretension
- actual pylon leg inclination
- construction sequence

## Knowledge provenance

- Concepts: `archetype_cable_stayed`, `el_t3d2`, `sec_truss`, `el_b31`, `con_cable_prestress`, `con_bearing_fixed`, `an_static`, `an_frequency`
- Sources: `M0008`, `M0013`, `M0042`, `S0444`, `S0459`, `S0416`

## Verification status

- **The deck has not been solved in Abaqus by this generator.**
- Run `python scripts/validate_inp.py <deck.inp>` for static checks.
- Run `python scripts/audit_realism.py <deck.inp> <spec.json>` for physical checks.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape with independent estimates.
- Nonlinear concrete, contact, cable slack, and version-dependent options require solver verification.

## Deck statistics

- nodes: 154
- elements: 247
- element_sets: 6
- materials: 2
- sections: 5
- equations: 10
- steps: 3

## What this model can and cannot answer

- It can answer global load path, bearing reactions, first-order member forces, and modal trends for the chosen idealization.
- It cannot answer local plate/slab stress, bond slip, local buckling, fatigue crack growth, or code compliance without a refined submodel and calibrated material data.
