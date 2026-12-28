# 11 — Units, coordinates, and notation

## 1. Recommended unit systems

Abaqus is unitless. Use one coherent system for geometry, mass, time, force, stress, modulus, density, gravity, and spring stiffness.

| Quantity | SI (m–kg–s–N–Pa) | Bridge mm–t–s–N–MPa |
|---|---|---|
| Length | m | mm |
| Mass | kg | t (1000 kg) |
| Time | s | s |
| Force | N | N |
| Moment | N·m | N·mm |
| Stress, E | Pa | MPa = N/mm² |
| Density | kg/m³ | t/mm³ |
| Gravity | 9.81 m/s² | 9810 mm/s² |
| Acceleration | m/s² | mm/s² |
| Spring stiffness | N/m | N/mm |
| Thermal expansion | 1/K | 1/K |
| Temperature | K | K |

The generators use **SI (m, kg, s, N, Pa)**. If your drawing is in mm, convert geometry to m and keep E in Pa, density in kg/m³, and gravity 9.81 m/s²; or convert E to MPa, density to t/mm³, and gravity to 9810 mm/s² and stay in mm.

Do not use mixed systems such as mm geometry with kg/m³ density and Pa modulus.

## 2. Conversion table

| From | To | Multiply by |
|---|---|---|
| mm | m | 1×10⁻³ |
| m | mm | 1×10³ |
| MPa | Pa | 1×10⁶ |
| GPa | Pa | 1×10⁹ |
| kg/m³ | t/mm³ | 1×10⁻¹² |
| t/mm³ | kg/m³ | 1×10¹² |
| N/mm | N/m | 1×10³ |
| N/m | N/mm | 1×10⁻³ |
| kN | N | 1×10³ |
| kN·m | N·m | 1×10³ |
| g (standard) | m/s² | 9.80665 |
| g (standard) | mm/s² | 9806.65 |

## 3. Coordinate convention

Use a right-handed global system:

- **X** along the bridge axis (positive toward increasing station);
- **Y** transverse (positive to the right when looking along +X);
- **Z** vertical upward.

Define a station table with a fixed origin. Generate deck, bearing, pier, diaphragm, and anchor coordinates from the same table. Check that bearing nodes are vertically aligned with pier nodes and that the pier top is offset below the deck by the bearing height.

## 4. Local axes and signs

### Beam sections

The beam section orientation line defines the cross-section axis. For a beam along global X with orientation `(0,0,1)`, the first section dimension is vertical; for a vertical pier along Z with orientation `(1,0,0)`, the first dimension is along global X. Check the mapping for every member direction. A 90° error swaps depth and width.

### Shell normals

Shell pressure and contact act along the shell normal. For a box girder, use consistent outward normals: top slab +Z, bottom slab −Z, left web −Y, right web +Y. Check before applying pressure or defining contact.

### Cables and trusses

Tension is positive axial force. `NO COMPRESSION` removes compressive stiffness. Check that cable/hanger forces remain positive in service; negative force indicates slack or compression.

### Stress and strain

Stress `S` is reported at integration points; shell stresses can be requested at section points. `LE` is logarithmic strain; `PE`/`PEEQ` are plastic strain measures. Do not compare an unaveraged integration-point stress directly with a code allowable.

### Gravity

Gravity acts downward: direction `(0, 0, -1)` in a Z-up system. The magnitude is an acceleration: 9.81 m/s² in SI, 9810 mm/s² in mm–t–s.

## 5. Common unit traps

| Trap | Example | Consequence |
|---|---|---|
| m geometry + MPa modulus | E = 34,500 MPa in an m model | deflection 1000× too small |
| kg/m³ density in mm–t model | 2500 instead of 2.5×10⁻⁹ | mass 10¹² too large |
| unit weight as density | 25 kN/m³ instead of 2500 kg/m³ | gravity off by g |
| N/mm spring in m model | 2×10⁹ N/mm instead of N/m | stiffness 1000× too high |
| gravity 9.81 in mm model | 9.81 mm/s² instead of 9810 | self-weight 1000× too small |
| MPa stress table with Pa E | CDP table in MPa, E in Pa | damage at wrong strain |

## 6. Unit audit in the tools

`validate_inp.py` reads the `** UNITS:` comment and checks the magnitude of `E` and density:

- SI declared: expects `E > 10⁷` and density `> 1`;
- mm–t–s inferred: `E < 10⁶` and density `< 10⁻³`;
- otherwise emits an ambiguous-unit warning.

The audit is heuristic. It catches gross errors, not a factor of 2 or a wrong material grade. Always verify one known dimension, one load, and one stiffness by hand.
