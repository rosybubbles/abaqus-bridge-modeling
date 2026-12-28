# 10 — ABAQUS keyword cookbook

These are the input-file patterns used by the generators and validated by `scripts/validate_inp.py`. They are not a complete keyword reference. For parameters not shown here, use the official entries in `data/sources.json` (`M0007` and the specific keyword records) or the target release's documentation.

Abaqus input is line-oriented: a keyword line starts with `*`, comments start with `**`, and data lines follow the keyword until the next keyword. Parameter names and data-line order matter. Never guess a parameter; verify it.

## 1. Model data

### Nodes and elements

```abaqus
*NODE
1, 0., 0., 0.
2, 3., 0., 0.
*ELEMENT, TYPE=B31
1, 1, 2
*ELEMENT, TYPE=SPRINGA
2, 1, 3
```

`*ELEMENT` data: element ID followed by node IDs. Connectivity count depends on element type: B31/T3D2/SPRINGA = 2; S4R = 4; C3D8R = 8; C3D20R = 20.

### Sets

```abaqus
*NSET, NSET=FIXED_BASE
1, 3
*ELSET, ELSET=DECK_LONG
1, 2, 3
```

A set can list IDs across continuation lines. `GENERATE` can define a range; check the syntax in the keyword guide.

## 2. Materials

### Elastic material

```abaqus
*MATERIAL, NAME=C50
*ELASTIC, TYPE=ISOTROPIC
3.45E+10, 0.2
*DENSITY
2500.
*EXPANSION, ZERO=20.
1.0E-05
```

### Steel plasticity

```abaqus
*MATERIAL, NAME=Q345
*ELASTIC, TYPE=ISOTROPIC
2.10E+11, 0.3
*DENSITY
7850.
*PLASTIC
3.45E+08, 0.
4.50E+08, 0.10
```

`*PLASTIC` uses true stress and plastic strain.

### Concrete damaged plasticity

```abaqus
*MATERIAL, NAME=C50_CDP
*ELASTIC, TYPE=ISOTROPIC
3.45E+10, 0.2
*DENSITY
2500.
*CONCRETE DAMAGED PLASTICITY
30., 0.1, 1.16, 0.6667, 0.0005
*CONCRETE COMPRESSION HARDENING
4.0E+07, 0.
3.0E+07, 0.0015
*CONCRETE TENSION STIFFENING, TYPE=STRAIN
2.6E+06, 0.
1.0E+06, 0.0002
*CONCRETE COMPRESSION DAMAGE
0., 0.
0.35, 0.0015
*CONCRETE TENSION DAMAGE
0., 0.
0.55, 0.0002
```

CDP stress tables use the model stress unit; strains are dimensionless; damage variables are in [0,1].

## 3. Sections

### Rectangular beam

```abaqus
*BEAM SECTION, ELSET=DECK_LONG, MATERIAL=C50, SECTION=RECT
1.5, 0.8
0., 0., 1.
```

First data line: two section dimensions. Second line: section orientation. Check the local axis mapping for the member direction. For a beam along X with orientation `(0,0,1)`, the first dimension is vertical.

### Shell

```abaqus
*SHELL SECTION, ELSET=WEB, MATERIAL=C50
0.35, 5
```

Thickness, integration points. Use separate sections for webs, slabs, cantilevers, and diaphragms.

### Solid

```abaqus
*SOLID SECTION, ELSET=PIER_CAP, MATERIAL=C50
```

### Truss and cables

```abaqus
*TRUSS SECTION, ELSET=STAY_CABLES, MATERIAL=CABLE_STEEL, NO COMPRESSION
0.006
```

Use `NO COMPRESSION` for cables and hangers. Do not use it for truss members that carry compression.

### Spring

```abaqus
*SPRING, ELSET=BEARING_SPRINGS
2.0E+09
```

Stiffness units must match the model. Zero-length SPRINGA elements are invalid.

## 4. Constraints

### Linear equation

```abaqus
*EQUATION
2
DECK_NODE, 2, 1.0, PIER_NODE, 2, -1.0
```

First data line: number of terms. Each term: node, DOF, coefficient. Use for lateral bearing restraint, rigid links, or simple symmetry.

### Tie, coupling, rigid body, MPC, embedded region, contact

These keywords are documented in `M0009` (`*TIE`), `M0033` (`*COUPLING`), `M0017` (`*RIGID BODY`), `M0021` (`*MPC`), `M0026` (`*EMBEDDED REGION`), and `M0034` (`*CONTACT PAIR`). Their data-line requirements depend on the surfaces, sets, and behavior definitions; do not copy a block without defining the referenced surfaces/sets and checking the target release.

## 5. Steps and procedures

### Static step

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

`*STATIC` data: initial increment, total time, minimum increment, maximum increment.

### Frequency step

```abaqus
*STEP, NAME=MODAL, PERTURBATION
*FREQUENCY, EIGENSOLVER=LANCZOS
10,
*OUTPUT, FIELD, VARIABLE=PRESELECT
*END STEP
```

When `*FREQUENCY` follows a static step, `PERTURBATION` requests a linear perturbation around the preloaded state. If frequency is the first step, omit `PERTURBATION` and include the boundary conditions in that step.

## 6. Loads and boundary conditions

```abaqus
*BOUNDARY
FIXED_BASE, ENCASTRE
*CLOAD
29, 3, -125000.
*DLOAD
DECK_LONG, GRAV, 9.81, 0., 0., -1.
```

- `ENCASTRE` fixes all six DOFs on the set. For a pin or roller, specify DOF ranges and values.
- `*CLOAD` data: node/set, DOF, magnitude.
- `*DLOAD` gravity data: element set, `GRAV`, magnitude, direction components.
- Loads persist across steps unless `OP=NEW` is used. `*CLOAD, OP=NEW` replaces previous concentrated loads.

### Amplitude

```abaqus
*AMPLITUDE, NAME=QUAKE, TIME=STEP TIME
0., 0., 0.02, 0.4, 0.05, -0.3
```

Data pairs are time and amplitude. The time step must resolve the amplitude variation.

## 7. Output

```abaqus
*OUTPUT, FIELD, VARIABLE=PRESELECT
*OUTPUT, HISTORY, VARIABLE=PRESELECT
*ELEMENT OUTPUT
SDEG, DAMAGET, DAMAGEC
```

For production, request explicit variables and sets. `VARIABLE=PRESELECT` is convenient for starter decks but can omit variables you need.

## 8. Patterns that are easy to get wrong

| Pattern | Correct | Wrong |
|---|---|---|
| Beam section orientation | verify local axes for X/Y/Z members | copy a section block between horizontal and vertical members |
| Shell pressure sign | check shell normals | assume positive pressure is downward |
| Truss cable | `NO COMPRESSION` | omit and allow negative cable force |
| Bearing | separate deck/pier nodes + spring + equation | share nodes and call it a bearing |
| Gravity | `GRAV` on all mass-contributing sets | omit pavement/barrier/diaphragm sets |
| Units | one coherent system | m geometry + MPa modulus |
| Spring length | offset by bearing height | coincident nodes |
| CDP | stress in model unit, strain dimensionless | paste a table without unit check |
| Modal | real supports, density present | fix nodes to suppress zero modes |
| Step order | gravity equilibrium before live/dynamic | apply live load first |

## 9. Version check

Keywords and defaults change across Abaqus releases. Record the target release in the model card. Check version-dependent features (CDP element deletion, connector behavior, output variables, solver defaults) against that release's documentation before production use.
