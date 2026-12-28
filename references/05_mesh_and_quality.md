# 05 — Mesh and quality

## 1. Mesh density by response

| Response | Minimum resolution | Refine at |
|---|---|---|
| Global beam bending | 8–12 beam elements per span | supports, concentrated loads, section changes |
| Shell box-girder web | 4–6 elements across web depth | bearings, diaphragms, haunches, load points |
| Shell deck/slab | 4–6 elements across the load patch; 3–4 through thickness if solid | wheel patches, openings, supports |
| Solid bending | 3–4 elements through the bending depth | anchorage, bearing, joint, crack path |
| Solid local stress | 5–8 elements through the gradient; convergence study | fillets, holes, contact, cracks |
| Crack/damage | mesh size consistent with fracture energy/process zone | expected crack path |
| Soil domain | graded mesh, fine near piles, coarse at far field | pile/soil interface, wave source |
| Explicit impact/blast | element size resolves the pulse; check stable time step | contact, crater, element deletion |

## 2. Mesh strategy

### Hexahedral meshes

Structured or swept hex meshes give the best accuracy per DOF. Partition geometry so that sweeping and structured meshing can succeed:

- box-girder cross-section → sweep along the bridge axis;
- pier, pile, cap → sweep along the member axis;
- soil block → structured mesh with grading toward piles.

Avoid badly skewed hex elements; quality matters more than element type.

### Tetrahedral meshes

Free tetrahedral meshing fills complex geometry quickly but is less accurate in bending and stress concentration. Use C3D10 where possible, refine critical regions, and verify convergence against a hex or analytical benchmark. Do not use a coarse C3D4 mesh for final stress or damage predictions.

### Shell meshes

- consistent normals before pressure, contact, or composite layup;
- at least 4–6 elements across a web depth;
- refine at bearings, diaphragms, openings, and load points;
- avoid a single row of shell elements across a deep web;
- check aspect ratio and warping.

### Beam meshes

- 8–12 elements per span for global grillage;
- nodes at bearings, supports, concentrated loads, and section changes;
- avoid very short elements adjacent to long elements without reason;
- one B31 element per span is inadequate for dynamics or buckling.

### Reinforcement and tendons

Embedded rebar/tendons must lie inside host elements with adequate mesh. Bars outside the host, crossing element boundaries poorly, or using wrong host sets are ignored or misrepresented. Check embedment, cover, and end anchorage. Use discrete rebar + embedded region for bond/anchorage; smeared rebar layers for distributed deck reinforcement.

## 3. Hourglass and locking

Reduced-integration elements (C3D8R, S4R) can develop zero-energy hourglass modes. Use enhanced hourglass control through section controls:

```abaqus
*SECTION CONTROLS, NAME=HG, HOURGLASS=ENHANCED
```

Assign the control to the section if needed, and monitor hourglass energy. If hourglass energy is a significant fraction of internal energy, refine the mesh, change element formulation, or adjust controls.

For bending-dominated solid regions, C3D8I or C3D20R avoids reduced-integration hourglass and improves bending. For thin shells, S4R is usually preferred over fully integrated S4 to avoid shear locking; S8R is accurate but expensive.

## 4. Non-conforming interfaces

When a fine mesh meets a coarse mesh, use `*TIE` or a transition mesh:

- master surface: stiffer/coarser side;
- slave surface: finer/softer side;
- check surface normals and adjustment;
- avoid tie + coupling + equation on the same DOFs;
- verify interface forces.

Do not tie a flexible deck to a rigid pier over a large area if rotation should be released.

## 5. Mesh convergence

Run at least three mesh densities for the target response. Report:

| Mesh | Element size | Target response | Relative change |
|---|---|---|---|
| Coarse | e.g. 2.0 m | deflection/frequency/stress | — |
| Medium | 1.0 m | ... | ... |
| Fine | 0.5 m | ... | ... |

Select a mesh that balances accuracy and cost. Do not claim convergence from one mesh or a contour plot. For local stress, refine the submodel; for damage, use a mesh-objective regularization and report the sensitivity.

## 6. Element quality checks

- aspect ratio, skew, Jacobian, warping;
- negative or zero Jacobian;
- duplicate/orphan nodes;
- zero-length springs;
- disconnected components;
- element type/section compatibility;
- consistent shell normals;
- beam orientation;
- through-thickness count.

The linter checks topology, references, zero-length springs, element type/section compatibility, duplicate coordinates, orphan nodes, and connected components. It does not run a commercial mesh-quality metric; check quality in Abaqus/CAE or your mesher before solving.

## 7. Explicit dynamics mesh

For blast/impact:

- resolve the pulse and contact region;
- check stable time increment and mass scaling;
- monitor kinetic, internal, plastic, artificial, and hourglass energy;
- refine the crater/contact zone and run a sensitivity study;
- element deletion must be calibrated and reported.
