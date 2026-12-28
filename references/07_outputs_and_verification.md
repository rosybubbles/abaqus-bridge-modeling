# 07 — Outputs and verification

## 1. Output variables

| Variable | Where | Meaning | Use |
|---|---|---|---|
| `U` | node | displacement/rotation | deflection, drift, mode shape, support movement |
| `RF` | node | reaction force | equilibrium check, bearing reactions |
| `RM` | node | reaction moment | moment equilibrium, fixed supports |
| `S` | element/section point | stress | stress checks, yielding, shell surface stress |
| `SF`, `SM` | beam/shell | section force/moment | beam and shell internal forces |
| `LE` | element | logarithmic strain | finite-strain/NLGEOM response |
| `PE`, `PEEQ` | element | plastic strain, equivalent plastic strain | steel yielding, ductility |
| `SDEG` | element | CDP stiffness degradation | concrete damage (not crack width) |
| `DAMAGET`, `DAMAGEC` | element | CDP tensile/compressive damage | damage location |
| `ENER` | whole model | energy | explicit stability/energy balance |
| `ALLIE`, `ALLKE`, `ALLSE`, `ALLPD`, `ALLAE` | history | internal, kinetic, strain, plastic, artificial energy | explicit verification |
| `HFL`, `NT`, `TEMP` | node/element | heat flux, nodal temperature, temperature | thermal analysis |

## 2. Field and history output

```abaqus
*OUTPUT, FIELD, VARIABLE=PRESELECT
*OUTPUT, HISTORY, VARIABLE=PRESELECT
```

`VARIABLE=PRESELECT` is convenient for starter models. For production, request explicit variables and sets to control ODB size and ensure the needed quantities are present. For CDP, add:

```abaqus
*ELEMENT OUTPUT
SDEG, DAMAGET, DAMAGEC
```

Request output before running; a long job should not be repeated because `RF` or `SDEG` was omitted.

## 3. Reaction equilibrium check

1. Sum `RF` over all support nodes.
2. Compare with the sum of applied loads (gravity + live + prestress + thermal, as applicable).
3. Check moment equilibrium about two axes.
4. A mismatch indicates missing constraints, disconnected parts, wrong load direction, wrong units, or a load applied to an unconnected set.

The generator's auditor computes the expected weight from mass and checks the gravity coverage and live-load sum, but **it cannot compute reactions without a solver**. The equilibrium check must be performed in Abaqus.

## 4. Modal checks

- first vertical bending frequency;
- first lateral and torsional frequencies;
- mode shape symmetry and node locations;
- mass participation;
- absence of zero-frequency rigid-body modes;
- sensitivity to bearing stiffness and boundary conditions.

Compare with simple estimates (e.g., simply supported beam \(f_1 = \pi/(2L^2)\sqrt{EI/m}\)) or measured data. A frequency difference of ~10% and MAC > 0.8 can still be a useful model; report the difference.

## 5. Damage and nonlinear checks

- `SDEG`/`DAMAGET`/`DAMAGEC` are damage variables, not crack widths.
- Damage should localize where the load path and reinforcement details imply.
- Check mesh sensitivity: refine the damage zone and compare load–displacement response.
- Check convergence of the load–displacement curve, not only the final contour.
- For cyclic loading, check hysteresis, stiffness degradation, and energy dissipation.
- For explicit dynamics, check energy balance: artificial strain energy and hourglass energy should be small relative to internal energy.

## 6. ODB extraction

Use `odbAccess` in Abaqus Python or CAE:

```python
from odbAccess import openOdb
odb = openOdb(path='Job-1.odb')
step = odb.steps['LIVE_LOAD']
frame = step.frames[-1]
u = frame.fieldOutputs['U']
s = frame.fieldOutputs['S']
```

Record for every extracted number:

- ODB path and Abaqus version;
- step name, frame/time;
- set/region, section point, integration point;
- averaging rule (e.g., 75%);
- units.

Do not compare an unaveraged integration-point stress directly with a code allowable.

## 7. Verification report template

```text
Model:
Deck:
Target Abaqus release:
Unit system:

1. Geometry source and assumptions
2. Idealization and limitations
3. Sections and material parameters
4. Constraints, bearings, load path
5. Mesh and convergence
6. Steps and loads
7. Static check: reaction sum vs applied load (table)
8. Modal check: frequencies vs estimate/measurement (table)
9. Nonlinear/dynamic checks: convergence, energy, damage
10. Unresolved issues and items requiring engineer review
11. Source IDs and model card
```

## 8. What the linter and auditor cover

`validate_inp.py` checks:

- keyword recognition, node/element references, connectivity counts;
- duplicate node/element IDs;
- element set and section references, element type/section compatibility;
- material completeness (elastic/density/CDP tables);
- equation node/DOF/coefficient validity and duplicate DOF warnings;
- boundary/load references and DOF ranges;
- gravity direction and density coverage;
- zero-length springs, orphan nodes, duplicate coordinates, free components;
- unit-system heuristics.

`audit_realism.py` checks:

- structural mass and expected weight from sections/densities;
- gravity coverage and direction;
- live-load sum vs spec;
- bearing count, pier count, cable count, pile count;
- span/depth, rise/span, sag ratio, pylon/tower height ratios;
- shell normals for box girders;
- tension-only cable sections;
- truss support count.

Neither tool checks solver convergence, nonlinear material calibration, contact behavior, or code compliance. Those require Abaqus and engineering review.
