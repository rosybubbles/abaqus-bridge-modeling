# 14 — Model review checklist

Use this checklist before calling a bridge model complete. Items marked **[auto]** are checked by `validate_inp.py` or `audit_realism.py`; the rest require engineering review or an Abaqus run.

## A. Brief and provenance

- [ ] Drawing/text source, revision, and date recorded.
- [ ] Bridge family and structural system named.
- [ ] Span layout, deck width, depth, pier height, foundation type recorded.
- [ ] Material grades and section schedule recorded.
- [ ] Bearing types and fixities at each support recorded.
- [ ] Analysis objective and required outputs stated.
- [ ] Missing values listed as unknowns, not guessed.
- [ ] Source IDs cited in the model card.

## B. Units and coordinates

- [ ] One unit system declared at the top of the deck.
- [ ] **[auto]** E, density, and gravity exponents consistent.
- [ ] **[auto]** Gravity direction downward.
- [ ] Station table used for deck, bearing, pier, and diaphragm coordinates.
- [ ] Right-handed global system: X along bridge, Y transverse, Z up.
- [ ] Bearing nodes vertically aligned with pier nodes.

## C. Elements and sections

- [ ] Element family matches the mechanism (beam/shell/solid/truss/spring).
- [ ] **[auto]** Every element has exactly one section/spring/connector assignment.
- [ ] **[auto]** Section element-set and material references exist.
- [ ] **[auto]** Element type matches section family.
- [ ] **[auto]** Beam section has a non-zero orientation vector.
- [ ] Beam orientation maps depth/width correctly for horizontal and vertical members.
- [ ] **[auto]** Shell thickness positive.
- [ ] Shell normals consistent; pressure/contact side checked.
- [ ] **[auto]** Truss area positive; cables have `NO COMPRESSION`.
- [ ] Equivalent grillage/spine section properties derived from true geometry.
- [ ] Section offsets documented and checked.

## D. Materials

- [ ] **[auto]** Every structural material has an elastic/hyperelastic/user stiffness definition.
- [ ] **[auto]** Density present for gravity/dynamic/modal materials.
- [ ] CDP stress tables use model stress unit; damage in [0,1].
- [ ] CDP tension softening mesh-objective; viscosity reported.
- [ ] Steel `*PLASTIC` uses true stress and plastic strain.
- [ ] Soil model matches drainage/initial stress.
- [ ] Thermal expansion zero matches initial temperature.
- [ ] FRP/UHPC parameters calibrated, not copied from ordinary concrete/steel.
- [ ] UMAT verified with a patch test and benchmark.

## E. Constraints and load path

- [ ] **[auto]** Spring elements have non-zero length.
- [ ] **[auto]** Equations reference existing nodes/DOFs; no duplicate DOF warnings.
- [ ] **[auto]** No free component without boundary support.
- [ ] Deck and pier nodes are not shared at bearings.
- [ ] Fixed/expansion bearing releases match the design.
- [ ] One longitudinal fixed point only (unless the design says otherwise).
- [ ] Pier top offset by bearing height.
- [ ] Monolithic rigid-frame joints transfer moment; bearing-supported joints do not.
- [ ] Tie/coupling/rigid/MPC/equation not stacked on the same DOFs.
- [ ] Tie master is the stiffer/coarser surface.
- [ ] Embedded rebar/tendons lie inside host elements; end anchorage checked.
- [ ] Soil springs calibrated; pile head not artificially clamped.
- [ ] Cable/tendon prestress is self-equilibrated and checked for losses.
- [ ] Symmetry valid for geometry, material, supports, and loading.

## F. Mesh

- [ ] At least 3–4 solid elements through bending depth.
- [ ] At least 4–6 shell elements across web depth.
- [ ] 8–12 beam elements per span for global grillage.
- [ ] Refinement at bearings, diaphragms, anchorages, load points, cracks.
- [ ] **[auto]** No zero-length spring, orphan node, or duplicate-coordinate warning unresolved.
- [ ] **[auto]** No multiple section assignment warning unresolved.
- [ ] Element quality checked in Abaqus/CAE or mesher.
- [ ] Mesh convergence study with at least three densities.
- [ ] Hourglass energy checked for C3D8R/S4R.
- [ ] Explicit mesh resolves pulse/contact; stable time step and mass scaling checked.

## G. Steps and loads

- [ ] Gravity equilibrium before live/dynamic loads.
- [ ] Prestress/tendon force applied in the correct stage.
- [ ] Live load representation matches the objective.
- [ ] Moving load/vehicle model used when dynamics/resonance matter.
- [ ] Seismic excitation applied at supports, not as uniform body acceleration.
- [ ] Temperature field/gradient applied with consistent reference temperature.
- [ ] Blast/impact uses explicit dynamics, strain-rate material, calibrated damage/deletion.
- [ ] Construction stages modeled when sequence changes internal forces.
- [ ] `NLGEOM=YES` for long-span/cable/large-displacement models.
- [ ] Dynamic time step resolves load variation and modes of interest.
- [ ] Explicit energy balance acceptable (artificial/hourglass energy small).

## H. Outputs and verification

- [ ] **[auto]** Output requests present.
- [ ] `U`, `RF`, `S` (and `SDEG`/`DAMAGET` for CDP) requested.
- [ ] Reaction sum equals applied load and moments balance.
- [ ] No spurious rigid-body modes.
- [ ] First frequencies and mode shapes physically plausible.
- [ ] Cable/hanger forces positive in service.
- [ ] Deformed shape follows the intended load path.
- [ ] Damage/plasticity locations consistent with detailing and load path.
- [ ] ODB extraction records step, frame, set, section point, averaging, version.
- [ ] Results compared with a simple estimate, benchmark, or measurement.

## I. Delivery

- [ ] Deck runs in the target Abaqus release.
- [ ] Model card complete: geometry, units, idealization, materials, sections, constraints, mesh, steps, assumptions, unknowns, sources.
- [ ] Linter and auditor reports attached.
- [ ] Unverified items and limitations disclosed.
- [ ] No claim of code compliance without the actual code check.
