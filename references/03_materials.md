# 03 — Materials

## 1. Selection matrix

| Mechanism | Model | Abaqus options | Typical bridge use |
|---|---|---|---|
| Service-level elastic | isotropic linear elastic | `*ELASTIC`, `*DENSITY`, `*EXPANSION` | global girder/box/pylon models, modal, service deflection |
| Concrete cracking/crushing | concrete damaged plasticity (CDP) | `*CONCRETE DAMAGED PLASTICITY`, hardening/softening, damage tables | RC piers, deck slabs, anchorage, UHPC details |
| Steel yielding/ultimate | elastoplastic | `*ELASTIC`, `*PLASTIC`, `*DENSITY` | rebar, steel girders, dampers, ultimate capacity |
| Soil/rock/masonry | Mohr–Coulomb | `*MOHR COULOMB`, `*MOHR COULOMB HARDENING`, `*ELASTIC` | soil, rock, masonry arch |
| Pressure-dependent soil/concrete | Drucker–Prager | `*DRUCKER PRAGER`, hardening, `*ELASTIC` | soil/rock where Mohr–Coulomb corners converge poorly |
| Elastomeric bearing | hyperelastic + viscoelastic | `*HYPERELASTIC`, `*VISCOELASTIC` | rubber bearings, isolation pads |
| Long-term deflection | viscoelastic/creep | `*VISCOELASTIC`, `*CREEP` | concrete creep, asphalt, bearing creep |
| Thermal | conduction + expansion | `*CONDUCTIVITY`, `*SPECIFIC HEAT`, `*DENSITY`, `*EXPANSION` | temperature field, thermal stress |
| FRP/composite | lamina elasticity | `*ELASTIC, TYPE=LAMINA`, failure/damage options | CFRP strengthening, FRP decks |
| Research damage/corrosion | user material | `*USER MATERIAL`, `*DEPVAR`, UMAT/VUMAT | corrosion–fatigue, custom damage |

## 2. Elastic materials

```abaqus
*MATERIAL, NAME=C50
*ELASTIC, TYPE=ISOTROPIC
3.45E+10, 0.2
*DENSITY
2500.
*EXPANSION, ZERO=20.
1.0E-05
```

Check the units: `E` in Pa, density in kg/m³, expansion in 1/K for SI. In mm–t–s–N–MPa, `E` is in MPa, density in t/mm³ (concrete ≈ 2.5×10⁻⁹), gravity 9810 mm/s². A factor-of-1000 error in `E` or density is the most common silent modelling error.

Typical elastic values (verify against the project specification; do not use as design values):

| Material | E | ν | Density | α |
|---|---|---|---|---|
| C30 concrete | 30 GPa | 0.2 | 2500 kg/m³ | 1.0×10⁻⁵ /K |
| C50 concrete | 34.5 GPa | 0.2 | 2500 kg/m³ | 1.0×10⁻⁵ /K |
| C60 concrete | 36 GPa | 0.2 | 2500 kg/m³ | 1.0×10⁻⁵ /K |
| Q345 steel | 206–210 GPa | 0.3 | 7850 kg/m³ | 1.2×10⁻⁵ /K |
| Stay cable steel | 195 GPa | 0.3 | 7850 kg/m³ | 1.2×10⁻⁵ /K |
| UHPC | 42–48 GPa | 0.2 | 2500–2600 kg/m³ | 1.0×10⁻⁵ /K |

## 3. Concrete damaged plasticity (CDP)

CDP combines a Drucker–Prager-type yield surface, compressive hardening, tensile softening, and damage variables. It is the standard Abaqus model for reinforced concrete bridge members under monotonic or cyclic loading.

A calibrated C50 starter block:

```abaqus
*MATERIAL, NAME=C50_CDP
*ELASTIC, TYPE=ISOTROPIC
3.45E+10, 0.2
*DENSITY
2500.
*EXPANSION, ZERO=20.
1.0E-05
*CONCRETE DAMAGED PLASTICITY
30., 0.1, 1.16, 0.6667, 0.0005
*CONCRETE COMPRESSION HARDENING
4.0E+07, 0.
3.0E+07, 0.0015
2.0E+07, 0.0035
*CONCRETE TENSION STIFFENING, TYPE=STRAIN
2.6E+06, 0.
1.04E+06, 0.0002
2.08E+05, 0.001
*CONCRETE COMPRESSION DAMAGE
0., 0.
0.35, 0.0015
0.65, 0.0035
*CONCRETE TENSION DAMAGE
0., 0.
0.55, 0.0002
0.85, 0.001
```

**Parameters.**

- `dilation angle` (degrees), `eccentricity`, `fb0/fc0`, `K`, `viscosity`;
- compression hardening: stress vs inelastic strain;
- tension stiffening: stress vs cracking strain (`TYPE=STRAIN`) or displacement (`TYPE=DISPLACEMENT`);
- compression/tension damage: damage variable (0–1) vs inelastic/cracking strain;
- viscosity is a regularization aid, not a physical parameter; report it.

**Rules.**

- Stress tables must use the model stress unit; strains are dimensionless.
- Damage variables must stay in [0, 1] and increase monotonically with strain.
- Tension softening localizes with mesh refinement. Use fracture-energy-based softening, viscosity, or regularization; run a mesh-sensitivity study.
- CDP is not a crack-width model. `SDEG`, `DAMAGET`, and `DAMAGEC` are damage variables; relate them to crack width only through calibrated tests or models.
- For cyclic loading, calibrate the compression/tension damage and stiffness recovery; default recovery may not match confined concrete.
- For UHPC, replace ordinary concrete tension softening with fiber-bridging calibration; do not reuse C50 parameters.

**Element deletion.** Newer Abaqus releases support CDP element deletion for severe damage (e.g., blast/spalling). Check the target release and calibrate the damage threshold; deletion is not a substitute for mesh convergence.

## 4. Steel plasticity

```abaqus
*MATERIAL, NAME=Q345
*ELASTIC, TYPE=ISOTROPIC
2.10E+11, 0.3
*DENSITY
7850.
*PLASTIC
3.45E+08, 0.
3.45E+08, 0.02
4.50E+08, 0.10
```

`*PLASTIC` expects **true stress** and **plastic strain**, not engineering stress–strain. Convert:

\[
\sigma_t = \sigma_e(1+\varepsilon_e), \qquad
\varepsilon_p = \ln(1+\varepsilon_e) - \sigma_t/E
\]

Include `*DENSITY` and `*EXPANSION` where gravity, dynamics, or thermal steps are used. For rebar, use the same model with the bar area and bond/anchorage idealization.

## 5. Soil and rock

Mohr–Coulomb:

```abaqus
*MATERIAL, NAME=SOIL
*ELASTIC, TYPE=ISOTROPIC
5.0E+07, 0.3
*DENSITY
1900.
*MOHR COULOMB
30., 5.0E+03, 0.
*MOHR COULOMB HARDENING
5.0E+03, 0.
```

Drucker–Prager is an alternative with a smooth yield surface; do not transfer Mohr–Coulomb parameters directly without matching the yield-surface definition. For soil, record initial stress, drainage condition, and whether the analysis is drained or undrained. For seismic soil–structure interaction, use a sufficiently large domain, appropriate base boundary, and far-field absorption; `CIN3D8` infinite elements or Lysmer–Kuhlemeyer boundaries are common.

## 6. UHPC, FRP, and elastomers

- **UHPC:** high compressive strength, tensile toughness, fiber bridging. Use CDP or a calibrated damage model with tension hardening/softening; direct tensile and bond parameters should come from project tests or accepted guidance.
- **FRP:** anisotropic lamina; define fiber direction and layup. `*ELASTIC, TYPE=LAMINA` with failure/damage criteria. Debonding from concrete/steel requires cohesive elements or contact with a calibrated interface law; do not model CFRP as isotropic steel.
- **Elastomeric bearings:** hyperelastic strain-energy potential fitted to compression/shear tests, often with viscoelasticity and contact. A linear elastic modulus is not adequate for large-deformation rubber.

## 7. Thermal and time-dependent models

- Thermal conduction: `*CONDUCTIVITY`, `*SPECIFIC HEAT`, `*DENSITY`; boundary conditions `*FILM`, `*RADIATE`, `*DFLUX`, prescribed temperature.
- Thermal stress: `*EXPANSION, ZERO=...`; initial temperature must be consistent with the expansion zero.
- Creep/viscoelasticity: `*VISCOELASTIC` (Prony series) or `*CREEP`; calibrate compliance and time units. Long-term bridge deflection cannot be predicted with a constant elastic modulus.

## 8. User materials

A UMAT/VUMAT or user field subroutine is appropriate for corrosion–fatigue, custom concrete damage, coupled environmental effects, or research constitutive laws. Requirements:

- compile against the target Abaqus release and compiler;
- define state variables (`*DEPVAR`) and check them;
- verify with a patch test, a single-element test, and a closed-form or experimental benchmark;
- document units, Jacobian, and version;
- never deploy an unverified UMAT in a design model.

## 9. Material audit checklist

- [ ] Every structural material has `*ELASTIC` (or hyperelastic/user) and `*DENSITY` where mass matters.
- [ ] Units of `E`, stress tables, density, and gravity are consistent.
- [ ] CDP tables use the correct stress unit and dimensionless strain; damage in [0,1].
- [ ] Steel `*PLASTIC` uses true stress and plastic strain.
- [ ] Soil model matches drainage and initial stress.
- [ ] Thermal expansion zero matches initial temperature.
- [ ] Material orientation is defined for anisotropic/FRP/layered solids.
- [ ] UMAT has a verification record.
