# 02 — Elements and sections

## 1. Selection by mechanism

| Mechanism | Preferred family | Typical bridge use | Avoid |
|---|---|---|---|
| Global bending, shear, axial | beam (B31/B32) | grillage, pylons, piers, truss chords | using beam for local slab stress |
| Plate/shell bending, membrane, shear | shell (S4R/S8R) | box-girder webs/flanges, deck slabs, steel plates | one shell through a thick nonlinear concrete section |
| 3D stress, bearing, anchorage, soil | solid (C3D8R/C3D8I/C3D20R) | pier caps, anchorage, pile caps, soil | one C3D8R layer through a bending depth |
| Axial-only cable/hanger | truss (T3D2) | stay cables, hangers, pin-jointed truss | using truss for a continuous bending member |
| Support stiffness | spring (SPRINGA) or connector (CONN3D2) | bearings, soil springs, dampers | zero-length spring; multi-DOF bearing without lateral restraint |
| Rigid plate/pad | R3D4 + `*RIGID BODY` | bearing plate, loading pad | rigidifying a region whose flexibility matters |
| Interface debonding | cohesive (COH3D8) | FRP/concrete, steel/concrete, joints | cohesive without calibrated fracture energy |

## 2. Element cards

### Solid elements

- **C3D8R** — 8-node linear brick, reduced integration, hourglass control. Efficient for large concrete, soil, and pile models. Use at least 3–4 elements through a bending depth; monitor hourglass energy.
- **C3D8I** — 8-node brick with incompatible modes. Better bending behavior, no reduced-integration hourglass. Good for pier caps, anchorage zones, and bending-dominated solid details.
- **C3D20R** — 20-node quadratic brick, reduced integration. Accurate for local stress and concrete damage; expensive; use for submodels, not whole bridges.
- **C3D4** — linear tetrahedron. Overly stiff in bending and stress; use only for non-critical filler.
- **C3D10** — quadratic tetrahedron. Better bending accuracy for complex geometry; still more expensive than hex and can overstiffen if coarse.
- **CIN3D8** — 8-node infinite element for far-field soil/rock; orientation must point away from the domain.

### Shell elements

- **S4R** — 4-node doubly curved shell, reduced integration, hourglass control. Standard for box-girder webs, flanges, deck slabs, and steel plates. Thickness and integration points come from `*SHELL SECTION`.
- **S8R** — 8-node doubly curved thick shell, reduced integration. Accurate for buckling, modal, and global shell verification; higher cost.
- **S4** — 4-node fully integrated shell. Less hourglass but prone to shear locking in thin bending; generally prefer S4R.
- **SC8R** — 8-node continuum shell with 3D geometry. Useful for thick composite or steel–concrete panels where through-thickness stress and contact matter. Check section and orientation conventions for your release; do not treat it as a midsurface shell.

### Beam elements

- **B31** — 2-node linear shear-flexible beam, 6 DOF/node. Standard for bridge grillage, pylons, piers, and truss chords.
- **B32** — 3-node quadratic beam. Better for curved/tapered members and smooth moment gradients; requires mid-side nodes.

**Beam orientation is part of the stiffness.** The orientation line in `*BEAM SECTION` defines the cross-section axis; the section dimensions and orientation must be checked together. For a beam along global X with orientation `(0, 0, 1)`, the section's local 1 direction is vertical, so the first section dimension is the vertical depth. For a vertical pier along Z with orientation `(1, 0, 0)`, the first dimension is along global X. A 90° orientation error swaps depth and width and gives plausible but wrong deflections.

### Truss elements

- **T3D2** — 2-node linear 3D truss, 3 DOF/node, axial resistance only. Use for cables, hangers, and pin-jointed truss members.
- `*TRUSS SECTION, NO COMPRESSION` makes a cable tension-only. A cable in compression is physically invalid. Truss members that carry compression (truss chords/diagonals) must **not** use `NO COMPRESSION`.

### Springs and connectors

- **SPRINGA** — 2-node axial spring acting along the line between nodes. Convenient for vertical bearings and soil springs. Stiffness is defined by `*SPRING`; zero-length springs are invalid.
- **CONN3D2** — 2-node connector with Cartesian/cardan/cylindrical behavior. Use for multi-DOF bearings, dampers, expansion joints, and isolation devices. Define behavior, local axes, and constrained components explicitly.

### Rigid, mass, cohesive

- **R3D4** — 4-node rigid quadrilateral used with `*RIGID BODY`; good for rigid bearing plates and loading pads.
- **MASS** — point mass for vehicle wheels, equipment, or lumped non-structural mass; contributes inertia but no stiffness.
- **COH3D8** — 8-node cohesive element for interface debonding; requires traction–separation law and damage evolution calibrated to fracture energy.

## 3. Section definitions

### Beam sections

Rectangular section:

```abaqus
*BEAM SECTION, ELSET=DECK_LONG, MATERIAL=C50, SECTION=RECT
1.5, 0.8
0., 0., 1.
```

The first data line gives the two section dimensions; the second line gives the section orientation. Check the local axis mapping against the member direction. For an I-section, use `SECTION=I` and verify the flange/web data order in the keyword guide. For non-standard or calibrated sections, use `*BEAM GENERAL SECTION` and record how area, inertias, torsion constant, and shear center were derived.

### Shell sections

```abaqus
*SHELL SECTION, ELSET=WEB, MATERIAL=C50
0.35, 5
```

The first value is thickness; the second is the number of integration points through the thickness for Gauss integration. Use separate sections for top slab, bottom slab, webs, cantilevers, and diaphragms. Shell normals must be consistent before pressure, contact, or composite layup.

### Solid sections

```abaqus
*SOLID SECTION, ELSET=PIER_CAP, MATERIAL=C50
```

No thickness is given; geometry defines the volume. Add a material orientation for anisotropic or layered solids.

### Truss sections

```abaqus
*TRUSS SECTION, ELSET=STAY_CABLES, MATERIAL=CABLE_STEEL, NO COMPRESSION
0.006
```

Area must match the cable schedule. For truss bridge members that carry compression, omit `NO COMPRESSION`.

### Springs

```abaqus
*SPRING, ELSET=BEARING_SPRINGS
2.0E+09
```

Stiffness units must match the model: N/m in SI, N/mm in mm–N–MPa. A stiffness in N/mm entered in an m–N model is off by 1000.

### Rebar and cohesive sections

- `*REBAR LAYER` defines smeared reinforcement in shell/membrane sections. Use for distributed deck reinforcement; use discrete rebar with `*EMBEDDED REGION` for bond/anchorage studies.
- `*COHESIVE SECTION` defines traction–separation and initial thickness; pair with `*ELASTIC, TYPE=TRACTION` and a calibrated damage initiation/evolution model.

## 4. Equivalent section derivation for grillage models

For a true cross-section, compute and record:

- area \(A\);
- second moments \(I_{yy}\), \(I_{zz}\);
- torsion constant \(J\);
- mass per unit length \(\rho A\);
- shear center and centroid offsets.

For a closed thin-walled box, the Bredt torsion constant is

\[
J \approx \frac{4 A_m^2}{\sum_i s_i / t_i}
\]

where \(A_m\) is the area enclosed by the mean wall line, \(s_i\) the wall segment length, and \(t_i\) its thickness. For an open thin-walled section, \(J \approx \frac{1}{3}\sum s_i t_i^3\).

For a grillage, distribute the slab and girder stiffness among longitudinal and transverse beam lines. The sum of longitudinal bending stiffness should reproduce the whole-section \(EI\); the transverse members should reproduce slab and diaphragm load distribution. Do not assign arbitrary rectangular sections without this derivation. Record the derivation in the model card.

For a composite section, transform the concrete slab to an equivalent steel area using the modular ratio \(n = E_s/E_c\), then compute \(A\), \(I\), and \(J\) for the transformed section.

## 5. Section assignment checks

- Every element belongs to exactly one section/spring/connector definition.
- Every section references an existing material and element set.
- Element type matches section family (beam/shell/solid/truss/spring/connector/cohesive).
- Beam orientation vector is non-zero and maps depth/width correctly.
- Shell thickness is positive and equals the real wall/slab thickness.
- Truss area is positive; cables have `NO COMPRESSION`.
- Spring stiffness is positive; spring length is non-zero.
- Section offsets are documented and represent real eccentricity.

The linter in `scripts/validate_inp.py` checks references, element type compatibility, positive dimensions, orientation vectors, and zero-length springs. It cannot check whether the derived stiffness is physically correct; that remains an engineering review.
