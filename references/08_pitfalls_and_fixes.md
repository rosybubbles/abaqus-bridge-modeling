# 08 — Pitfalls and fixes

The table lists failure modes that repeatedly appear in ABAQUS bridge models. The linter/auditor catches some of them; the rest require inspection or a solver run.

| ID | Pitfall | Symptom | Cause | Fix |
|---|---|---|---|---|
| P01 | Mixed units | model runs but deflection/stress off by powers of 10 | m geometry + MPa modulus, kg/m³ + N/mm² | write unit manifest; check E/density/gravity exponents |
| P02 | Beam orientation error | plausible but wrong deflection; depth/width swapped | section orientation line or dimension order wrong | check local axis mapping for horizontal and vertical members |
| P03 | Shell normals inconsistent | pressure/contact acts backwards or on wrong side | element connectivity order inconsistent | orient normals; check pressure sign |
| P04 | Zero-length spring | singular stiffness / error | deck and pier nodes coincident | offset pier top by bearing height |
| P05 | Missing supports | rigid-body modes, singular stiffness | bearing release unrestrained or component disconnected | trace load path; check reactions |
| P06 | Overconstraint | solver warnings, distorted reactions | tie + coupling + equation + shared nodes | keep one primary mechanism |
| P07 | Missing density | bridge too light; wrong frequencies | material has no `*DENSITY` | add density to every mass-contributing material |
| P08 | Gravity sign/magnitude | self-weight reversed or scaled | direction vector or g value wrong | check `(0,0,-1)` and unit-consistent g |
| P09 | Mass vs weight | density off by 9.81 | unit weight entered as density | use mass/volume |
| P10 | CDP units | meaningless damage | MPa stress table with Pa modulus | use model stress unit; strains dimensionless |
| P11 | CDP softening mesh dependence | damage localizes to one element row | no fracture-energy regularization | use mesh-objective softening/viscosity; convergence study |
| P12 | CDP damage interpreted as crack width | wrong crack-width claim | SDEG is not crack width | calibrate to tests or use crack model |
| P13 | Unassigned section | element has no stiffness | missing `*ELSET`/section | check every element assigned |
| P14 | Wrong section type | beam assigned shell section or vice versa | element/section mismatch | check family compatibility |
| P15 | Shell thickness error | wrong mass/stiffness | thickness is section property, not node spacing | use true wall/slab thickness |
| P16 | Section offset error | unintended moments/neutral axis shift | offset not representing real eccentricity | document and check section properties |
| P17 | Hourglassing | checkerboard deformation; energy issue | reduced integration, coarse mesh | enhanced hourglass control; refine; change formulation |
| P18 | C3D4 in bending | too stiff | linear tetrahedron | use C3D8I/C3D20R/shell/beam |
| P19 | One solid layer through bending depth | wrong curvature/cracking | through-thickness resolution too low | 3–4+ layers |
| P20 | Cable compression | negative cable force; structure too stiff | no `NO COMPRESSION` | tension-only truss section; check prestress |
| P21 | Cable slack | convergence issues/negative force | insufficient pretension or wrong geometry | calibrate pretension; check load case |
| P22 | Missing NLGEOM | wrong cable sag/large-displacement response | linear geometry | `NLGEOM=YES` for long-span/cable/buckling |
| P23 | Prestress sign/loss | tendon compression or wrong service force | sign, temperature reference, or losses wrong | verify equilibrium; include losses |
| P24 | Thermal reference mismatch | spurious thermal prestress | initial temperature ≠ expansion zero | align initial temperature and `ZERO` |
| P25 | Static vehicle approximation | misses resonance/ride safety | single midspan load | moving load/vehicle model |
| P26 | Seismic body acceleration | wrong base shear | uniform acceleration on whole model | apply base motion at supports |
| P27 | Coarse time step/amplitude | smeared load, wrong impulse | time step too large or amplitude too coarse | resolve load variation; check impulse |
| P28 | Contact instability | chatter/convergence failure | initial gap, master/slave, friction, stabilization | adjust gap; check contact forces/energy |
| P29 | Initial overclosure | large initial forces | overlapping contact surfaces | small initial gap; fix geometry |
| P30 | Wrong tie master/slave | local distortion/poor load transfer | fine/stiff side chosen as master | coarser/stiffer master; check normals |
| P31 | Embedded rebar outside host | rebar ignored/misrepresented | wrong host set or coarse mesh | check embedment and end anchorage |
| P32 | Modal artificial constraints | wrong frequencies/modes | fixing nodes to suppress zero modes | use real supports; find free component |
| P33 | Single-mesh confidence | wrong stress/damage | no convergence study | 3 mesh densities; report sensitivity |
| P34 | Missing output | ODB lacks needed variable | no `*OUTPUT`/wrong set | request before running |
| P35 | Solver version drift | deck works in one release, fails in another | version-dependent keywords/defaults | pin target release; test; record |
| P36 | Unconnected nodes/parts | free modes/orphan nodes | duplicate nodes at interface | merge/share; check connectivity |
| P37 | Broken load path | supports carry no load | bearing/diaphragm/pier cap not connected | trace deck→ground; check reactions |
| P38 | Excessive mass scaling | wrong dynamics | added mass too large | keep added mass small; check energy |
| P39 | Uncalibrated spring stiffness | wrong reactions/periods | guessed bearing/soil stiffness | vendor/code/test calibration |
| P40 | Wrong thermal boundary | wrong temperature field | prescribed gradient treated as measured field | use heat transfer with solar/convection/radiation |
| P41 | Rebar smeared vs discrete misuse | wrong bond/crack claim | smeared layer used for local anchorage | discrete rebar + embedded/cohesive |
| P42 | Rigid link over flexible region | artificially stiff | rigid body/coupling over large region | limit rigid region; use distributing coupling |
| P43 | Symmetry misuse | wrong skew/live-load response | half model with unsymmetric conditions | full model or generalized symmetry |
| P44 | Truss members tension-only | compression members vanish | `NO COMPRESSION` on truss chord | only cables/hangers use it |
| P45 | Uncalibrated cohesive law | wrong debonding | arbitrary stiffness/fracture energy | calibrate fracture energy; mesh-size check |
| P46 | Shell-solid tie overconstraint | local distortion/warnings | tie + shared nodes + coupling | one mechanism; check interface forces |
| P47 | Wrong element set in gravity | missing self-weight | `*DLOAD` set excludes parts | gravity coverage check |
| P48 | Wrong section assignment set | wrong thickness/stiffness | duplicate/overlapping sections | verify element set coverage |
| P49 | Units in spring stiffness | period/reaction off by 1000 | N/mm entered in m–N model | convert stiffness to model units |
| P50 | Abaqus job not run | false confidence | static checks only | solve in target release; verify reactions/modes |

## Detailed top failures

### P01 — Units

Abaqus performs no unit checking. A model with metre geometry and MPa modulus runs and produces a deflection 1000 times too small. Write the unit system in the model card and check one known dimension, one load, and one stiffness. The linter emits `E_UNIT_E` or `E_UNIT_RHO` when the `** UNITS` comment contradicts the magnitude of `E` or density.

### P02 — Beam orientation

For a beam along X with orientation `(0,0,1)`, the section's first dimension is vertical. For a vertical pier along Z with orientation `(1,0,0)`, the first dimension is along global X. A 90° error swaps depth and width. Check the first vertical frequency and deflection against a simple beam estimate.

### P04 — Zero-length spring

`SPRINGA` acts along the line between its two nodes. If the deck and pier nodes are coincident, the spring has zero length and the stiffness is singular. Offset the pier top by the bearing height. The linter emits `E_ZERO_SPRING`.

### P10/P11 — CDP calibration

CDP stress tables must use the model stress unit. Tension softening localizes with mesh refinement; use fracture-energy-based softening and viscosity, and report the mesh sensitivity. Do not treat `SDEG` as crack width.

### P20/P21 — Cables

Cables and hangers cannot carry compression. Use `*TRUSS SECTION, NO COMPRESSION`. Check that all cable forces are positive under service loads. If the generator has no initial prestress, gravity equilibrium tensions the cables; service-state pretension and losses must be calibrated before design use.

### P26 — Seismic input

Seismic excitation enters through the supports. Apply base acceleration/displacement time history at support nodes, or use a response-spectrum/modal procedure. Do not apply a uniform body acceleration to the whole model.

### P37 — Broken load path

A model can look connected and still have a broken load path if bearings, diaphragms, or pier caps are not connected to the deck. Trace the path from deck to ground and check the reaction at each support. A reaction sum mismatch is a modelling error, not a numerical tolerance issue.

### P50 — Not solved

The generator and linter do not run Abaqus. A deck that passes static checks can still fail to converge, have wrong material behavior, or violate a code. Solve it in the target release, check equilibrium and modal properties, and document the result.
