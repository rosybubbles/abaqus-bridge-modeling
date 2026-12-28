# 06 — Analysis procedures and loads

## 1. Procedure selection

| Question | Procedure | Abaqus keyword | Notes |
|---|---|---|---|
| Static equilibrium, linear/nonlinear | static general | `*STATIC` | gravity, service load, prestress, thermal stress; set `NLGEOM=YES` for large displacement |
| Collapse/post-peak | Riks arc-length | `*STATIC, RIKS` | reference load, load factor, imperfections |
| Seismic, vehicle–bridge, moderate dynamics | implicit dynamic | `*DYNAMIC` | mass, damping, time step, base motion |
| Blast, impact, collapse, contact-dominated | explicit dynamic | `*DYNAMIC, EXPLICIT` | stable time increment, mass scaling, energy balance |
| Natural frequencies/modes | frequency | `*FREQUENCY` | density and real supports required |
| Linear dynamic superposition | modal dynamic | `*MODAL DYNAMIC` | mass participation, damping, base motion |
| Harmonic response | steady-state dynamic | `*STEADY STATE DYNAMICS` | frequency range, modal/direct, damping |
| Linear buckling | buckle | `*BUCKLE` | reference load, eigenvalue as load factor |
| Temperature field | heat transfer | `*HEAT TRANSFER` | conductivity, specific heat, density, film/radiation |
| Thermal stress | coupled/sequential | `*COUPLED TEMPERATURE-DISPLACEMENT` | sequential usually enough for bridge gradients |
| Consolidation/settlement | soils | `*SOILS, CONSOLIDATION` | permeability, drainage, initial stress |
| Acoustic/noise | acoustic | `*ACOUSTIC` | mesh ≤ wavelength/6, coupling surface |
| Low-cycle fatigue | direct cyclic | `*DIRECT CYCLIC` | stabilized cycle, hysteresis |
| Large deformation/fluid/debris | CEL/SPH | `*DYNAMIC, EXPLICIT` | Eulerian domain, initial void, material interfaces |
| Staged construction | restart/multiple steps | `*RESTART`, `*STEP` | element birth/death, support changes |
| Model reduction | substructure | `*SUBSTRUCTURE` | retain modes for frequency range |

## 2. Static and Riks

```abaqus
*STEP, NAME=GRAVITY, NLGEOM=NO, INC=200
*STATIC
0.1, 1.0, 1.0E-06, 0.1
*BOUNDARY
FIXED_BASE, ENCASTRE
*DLOAD
DECK_LONG, GRAV, 9.81, 0., 0., -1.
*OUTPUT, FIELD, VARIABLE=PRESELECT
*OUTPUT, HISTORY, VARIABLE=PRESELECT
*END STEP
```

- `*STATIC` data: initial increment, total time, minimum increment, maximum increment.
- `NLGEOM=YES` for large displacements, cable sag, long-span bridges, and large-deflection buckling.
- Riks: `*STATIC, RIKS`; define a reference load and monitor the load factor; include imperfections for real capacity.
- Do not use a single large increment for a nonlinear contact/cracking model without stabilization.

## 3. Dynamic procedures

### Implicit dynamic

```abaqus
*STEP, NAME=SEISMIC, NLGEOM=YES, INC=400
*DYNAMIC, ALPHA=-0.05
0.01, 2.0, 1.0E-06, 0.02
*END STEP
```

Use for seismic response, vehicle–bridge interaction, and moderate-duration dynamics. Define mass, damping, time step, and base motion. Apply the base motion at the support nodes with an acceleration/displacement boundary condition and an amplitude; check the exact data-line form in the target release. Check energy balance and convergence.

### Explicit dynamic

```abaqus
*STEP, NAME=BLAST, NLGEOM=YES, INC=1000000
*DYNAMIC, EXPLICIT
*END STEP
```

The `*DYNAMIC, EXPLICIT` data line defines the time period and related controls; verify its exact form in the target release. Use explicit dynamics for short-duration, contact-dominated, or highly nonlinear events. Control the stable time increment, mass scaling, and energy balance. Excessive artificial strain energy, hourglass energy, or mass scaling invalidates the result.

## 4. Modal and buckling

```abaqus
*STEP, NAME=MODAL, PERTURBATION
*FREQUENCY, EIGENSOLVER=LANCZOS
10,
*END STEP
```

- `*FREQUENCY` data line: number of eigenvalues (additional min/max fields are optional; use the target release's syntax).
- Modal analysis uses the same supports as the physical structure; do not add artificial constraints to suppress rigid-body modes.
- Check mode shapes, mass participation, and local modes.
- `*BUCKLE` eigenvalues are elastic load factors under a reference load; real capacity requires imperfections, nonlinearity, and material behavior.

## 5. Thermal and coupled analyses

- `*HEAT TRANSFER` for steady/transient conduction; boundary conditions `*FILM`, `*RADIATE`, `*DFLUX`, prescribed temperature.
- `*COUPLED TEMPERATURE-DISPLACEMENT` for strong coupling (fire, thermal shock, contact conduction); routine bridge temperature gradients usually use sequential analysis.
- `*EXPANSION, ZERO=...` must match the initial temperature.
- Solar radiation and convection often require user subroutines (`FILM`, `DFLUX`); validate them against measurements.

## 6. Loads

| Load | Keyword | Notes |
|---|---|---|
| Gravity | `*DLOAD, GRAV` | requires `*DENSITY` on all mass-contributing materials; direction `(0,0,-1)` |
| Pressure | `*DLOAD, P` | acts along shell normal; check normals and sign |
| Concentrated force/moment | `*CLOAD` | nodal; distribute over a patch for local stress |
| Prescribed displacement | `*BOUNDARY` | support settlement, bearing movement, actuator; request `RF` |
| Temperature | `*TEMPERATURE` | predefined field; initial temperature and expansion zero must match |
| Prestress | `*INITIAL CONDITIONS, TYPE=STRESS` or temperature | self-equilibrated; verify force and losses |
| Moving load | `*CLOAD`/`*DLOAD` + `*AMPLITUDE`, `VDLOAD`, UEL | true VBI needs moving load/vehicle model; static midspan load is not enough |
| Seismic | base acceleration/displacement via `*BOUNDARY, TYPE=ACCELERATION` + `*AMPLITUDE` | excitation enters through supports, not uniform body acceleration |
| Wind | time-varying pressure field | from wind tunnel/CFD/code coefficients; aeroelastic coupling for flutter |
| Blast/impact | `*DYNAMIC, EXPLICIT`, incident wave/CONWEP, strain-rate material | energy balance, mesh sensitivity, element deletion calibration |
| Vehicle | moving axle loads, mass-spring-damper, multibody/contact | match representation to question |
| Construction stage | `*MODEL CHANGE`, staged `*STEP`, `*RESTART` | final dead-load state depends on sequence |

## 7. Step sequencing patterns

### Girder/box bridge

1. `GRAVITY` — static, supports active.
2. `LIVE_LOAD` — static, live load patch.
3. `MODAL` — perturbation frequency after static (or standalone frequency).
4. Optional `MOVE_xx` — quasi-static influence line steps, or a dynamic VBI model.

### Cable-stayed/suspension bridge

1. `GRAVITY` — static with `NLGEOM=YES`; cables tension under deck weight.
2. `LIVE_LOAD` — static with `NLGEOM=YES`.
3. `MODAL` — perturbation frequency.
4. For service-state pretension, add a prestress/tensioning step before live load and verify cable forces.

### Arch/truss

1. `GRAVITY` — static; arch with `NLGEOM=YES`.
2. `LIVE_LOAD` — static.
3. `MODAL` — frequency.
4. Optional buckling step with a reference load.

### Pier/foundation

1. `GRAVITY` — static.
2. `SERVICE_LOAD` — vertical/lateral load.
3. `MODAL` — frequency; optional pushover/seismic with calibrated soil springs.

## 8. Convergence troubleshooting

| Symptom | Check | Remedy |
|---|---|---|
| Divergence in nonlinear static | increment size, material softening, contact | smaller increments, viscosity/regularization, stabilize contact, check constraints |
| Negative eigenvalues / singular stiffness | supports, disconnected parts, zero-length springs | fix load path, remove overconstraint, check bearing releases |
| CDP convergence failure | tension softening, damage, mesh size | fracture-energy softening, viscosity, mesh refinement, load stepping |
| Explicit energy blow-up | mass scaling, hourglass, contact | reduce scaling, refine mesh, check contact stiffness/energy |
| Cable slack / negative force | `NO COMPRESSION`, initial pretension | tension-only section, prestress, check load case |
| Modal zero modes | supports, unconnected parts | find disconnected/ unrestrained component; do not just add fixes |

## 9. What the generator does and does not do

The generators produce static gravity, optional live load, optional quasi-static moving-load steps, and modal extraction. They do **not** generate calibrated prestress stages, contact, blast, seismic time histories, or VBI user elements. Use the playbooks and keyword cookbook to extend the deck, then re-run the linter and auditor.
