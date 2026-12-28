# 04 — Constraints, bearings, and load paths

## 1. Choose the constraint from the load path

| Interface | Intended transfer | Preferred mechanism | Avoid |
|---|---|---|---|
| Deck to pier at a bearing | vertical, lateral; no moment | `SPRINGA`/`CONN3D2` + `*EQUATION` | sharing deck and pier nodes |
| Deck to abutment | vertical, lateral, one longitudinal fix | spring + equation + fixed abutment node | fixing all six DOFs |
| Monolithic pier–deck joint | forces and moments | shared nodes, `*TIE`, or rigid link | accidentally adding a bearing |
| Shell-to-solid transition | compatible displacement | `*TIE` with correct master/slave | overconstraining with tie + coupling |
| Rebar/tendon in concrete | perfect bond (assumed) | `*EMBEDDED REGION` | embedded rebar in a very coarse host |
| Interface with slip/debonding | normal + tangential | `*CONTACT PAIR` or cohesive | tie when slip governs |
| Soil–pile | p-y, t-z, q-z | calibrated springs or continuum soil + contact | clamped pile head |
| Cable anchorage | concentrated cable force into deck/pylon | local solid/shell refinement + coupling/rigid plate | point load on a coarse shell node |
| Prestress | self-equilibrated initial state | initial stress or temperature contraction | external load removed after the step |

## 2. Tie constraints

`*TIE` ties a slave surface to a master surface. Use it for mesh transitions, embedded plates, and connections where no relative slip is intended.

Rules:

- choose the stiffer/coarser body as master; the finer/softer body is slave;
- check surface normals and adjustment;
- do not tie surfaces that should slip or separate;
- do not combine tie, coupling, equation, and shared nodes on the same DOFs;
- verify interface forces after solving.

A typical block:

```abaqus
*TIE, NAME=Tie-1, ADJUST=YES
SlaveSurface, MasterSurface
```

The surfaces must be defined with `*SURFACE` and the names must exist. The linter checks that referenced sets exist; it cannot judge whether the tie physically should transmit moment or slip.

## 3. Coupling and rigid body

`*COUPLING` connects a reference node to a surface or node set. Use kinematic coupling for a rigid load introduction (wheel patch, actuator pad) and distributing coupling for a flexible load path. Do not use kinematic coupling over a large flexible deck region; it artificially stiffens the surface.

`*RIGID BODY` makes a node/element set rigid and moves it with a reference node. Use for rigid bearing plates, loading pads, and rigid diaphragms. Apply loads and boundary conditions to the reference node, not to the slave nodes.

## 4. MPC, equations, and links

`*MPC` imposes a kinematically admissible relation (beam, pin, tie, user). `*EQUATION` imposes a linear relation between nodal DOFs. Equations are useful for bearing lateral restraint and simple rigid links.

A lateral bearing equation:

```abaqus
*EQUATION
2
DECK_NODE, 2, 1.0, PIER_NODE, 2, -1.0
```

This ties the transverse translation of the deck node to the pier node while leaving vertical spring stiffness and rotations free. For a fixed bearing, add the same equation for DOF 1 (longitudinal). For an expansion bearing, restrain DOF 2 only.

Rules:

- each equation lists the number of terms, then `node, dof, coefficient` lines;
- DOFs are 1–6; coefficients must be finite;
- do not constrain the same DOF with two independent equations unless the system is consistent;
- check for overconstraint and rigid-body modes.

## 5. Bearings

### Fixed bearing

A fixed bearing transfers vertical and lateral loads but not moment:

- vertical stiffness: `SPRINGA` between deck node and pier top node;
- lateral restraint: equations on DOF 1 and 2;
- rotations free;
- offset pier top by the bearing height so the spring has a physical length;
- do not share deck and pier nodes.

### Expansion bearing

An expansion bearing transfers vertical load and transverse restraint while allowing longitudinal movement:

- vertical spring/connector;
- transverse equation on DOF 2;
- longitudinal DOF 1 free;
- rotations free.

### One longitudinal fixed point

For a continuous bridge, provide longitudinal fixity at one support only (usually an abutment or a fixed pier). If every bearing restrains longitudinal movement, thermal expansion is suppressed and unrealistic forces develop.

### Elastomeric and isolation bearings

Use `CONN3D2` with connector behavior when the bearing has multi-directional stiffness, damping, yield, or isolation behavior. Define local axes and components. For large-deformation rubber, use hyperelastic/viscoelastic material with contact; calibrate against shear/compression tests.

### Bearing stiffness

Bearing stiffness must come from vendor data, code formulas, or tests. Record the source and units. A round spring constant without a source is not a model.

## 6. Pier–deck connection

- **Bearing-supported:** pier top offset by bearing height; spring + lateral equations; no shared nodes.
- **Monolithic rigid frame:** share nodes or use a tie/rigid link that transfers moments; check pier moment and base reaction.
- **Pier cap:** cap beam at bearing-seat level, column below; verify cap/column connection and load path.
- **Abutment:** fixed node(s) at bearing seat; spring + lateral equation; longitudinal fix at one end only.

## 7. Soil–structure interaction

For pile foundations:

- Winkler model: lateral p-y springs in x and y at depth intervals, vertical t-z/q-z springs at the tip or along the shaft;
- continuum soil: solid elements with contact at the pile surface, initial stress, and a sufficiently large domain;
- seismic: base boundary, far-field absorption (infinite elements or Lysmer–Kuhlemeyer boundary), and wave input;
- check pile head stiffness and ultimate capacity against site data or accepted methods.

A spring model is only as good as its curves. Record the source of each p-y/t-z/q-z curve and the units. Do not clamp the pile head and call it soil–structure interaction.

## 8. Arch springings, diaphragms, anchorages

- **Arch springing:** fixed, pinned, or elastic restraint according to the real abutment; check thrust and foundation spread.
- **Diaphragms/cross-frames:** model explicitly at supports and concentrated loads; connect to webs/slabs; do not omit them in box girders.
- **Cable anchorage:** local solid/shell refinement, steel anchor plate, and load introduction; check bearing/splitting stress. A cable force applied to a coarse shell node is not a realistic anchorage model.

## 9. Symmetry

Use symmetry only when geometry, material, supports, and loading are symmetric. Apply the correct symmetry/antisymmetry boundary conditions on the cut plane and verify the extracted mode or response. Do not use a half model for skew, unsymmetric live load, differential settlement, or non-symmetric supports without generalized symmetry conditions.

## 10. Prestress

Prestress is a self-equilibrated initial state in tendons, cables, or prestressed concrete. Options:

- initial stress via `*INITIAL CONDITIONS, TYPE=STRESS` for tendons/truss elements (verify the release's supported element types);
- temperature contraction with `*EXPANSION` and `*TEMPERATURE` on the tendon/cable material;
- staged tendon forces with `*STEP` and construction stages.

Verify the force after equilibrium, account for immediate and time-dependent losses, and ensure the prestress remains in the structure. Do not apply prestress as an external load that disappears after the step.

## 11. Common constraint errors

| Symptom | Likely cause | Fix |
|---|---|---|
| Rigid-body modes / singular stiffness | missing support or unrestrained bearing direction | check bearing releases and fixed base |
| Solver overconstraint warnings | tie + coupling + equation + shared nodes on same DOFs | keep one primary mechanism |
| Bearing moment transfer | deck and pier nodes shared | separate nodes + spring/equation |
| Zero-length spring error | deck and pier nodes coincident | offset pier top by bearing height |
| Unrealistic thermal forces | all bearings restrain longitudinal movement | one longitudinal fixed point |
| Local distortion at tie | wrong master/slave or poor mesh | coarser/stiffer master, refine slave |
| Cable compression | missing `NO COMPRESSION` or no pretension | tension-only section + check service state |
| Pile head too stiff | clamped pile head or uncalibrated springs | calibrated p-y/t-z/q-z or continuum soil |
