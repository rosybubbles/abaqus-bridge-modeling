# 09 — Case patterns from the source corpus

Each pattern is a modelling sequence distilled from a real study in the corpus. The source IDs resolve in `data/sources.json`; the evidence excerpts are in `data/evidence/snippets.jsonl`. These are patterns to adapt, not templates to copy without calibration.

## 1. Thermal–mechanical sequential coupling of a hybrid girder cable-stayed bridge

**Source:** `S0444` — *Analysis of Vertical Temperature Gradients and Their Effects on Hybrid Girder Cable-Stayed Bridges* (2023).

**What the study modelled.** A whole-bridge finite element model of a hybrid girder cable-stayed bridge using ABAQUS thermal–mechanical sequential coupling to obtain structural response under a 24-hour temperature field. The study notes the large difference in thermal conductivity between steel and concrete and the vertical temperature gradient between steel girder and concrete slab.

**Modelling sequence.**

1. Build a heat-transfer model with the real steel/concrete geometry and thermal properties (`*CONDUCTIVITY`, `*SPECIFIC HEAT`, `*DENSITY`).
2. Apply ambient/solar boundary conditions (film/convection/radiation or measured temperature history).
3. Extract the temperature field at time steps.
4. Map the field into a static structural model (`*TEMPERATURE`), with `*EXPANSION` for steel and concrete.
5. Check deck deflection, cable forces, and girder/slab stresses; compare with measured trends.

**Transferable rule.** For composite or hybrid girders, do not assume a uniform temperature. Use separate thermal properties and a sequential thermal–mechanical analysis; verify the temperature field before computing stress.

## 2. Sunshine temperature field of a concrete box girder

**Source:** `S0375` — *Simulation Study on Sunshine Temperature Field of a Concrete Box Girder of the Cable-Stayed Bridge* (2023).

**What the study modelled.** A refined box-girder heat-transfer model with thermodynamic boundary conditions implemented through ABAQUS `FILM` and `DFLUX` subroutines. A sensitivity analysis found the solar radiation absorption coefficient to be significant.

**Modelling sequence.**

1. Build a shell or solid box-girder thermal model with real wall thickness.
2. Implement solar radiation, convection, and radiation via `DFLUX`/`FILM` or equivalent boundary conditions.
3. Run transient heat transfer for a daily cycle.
4. Inspect the through-thickness temperature difference.
5. Transfer the field to a structural step for thermal stress.

**Transferable rule.** A prescribed code gradient is a design simplification. When the actual field matters, model the thermal boundary conditions and calibrate the absorption coefficient.

## 3. Vehicle–bridge interaction with a user element

**Source:** `S0446` — *A Vehicle–Bridge Interaction Element: Implementation in ABAQUS and Verification* (2023).

**What the study modelled.** A toolbox implemented through an ABAQUS user-defined element (UEL) that incorporates vehicle–bridge interaction (VBI) element theory. A case study used a three-dimensional finite element model of a high-speed railway bridge based on a design sketch, with ballastless slab track.

**Modelling sequence.**

1. Build the bridge with beam/shell elements and the track with beam/shell + fastener/ballast springs.
2. Represent the vehicle with mass, suspension, and wheel elements or a UEL.
3. Couple wheel–rail interaction at the moving contact points.
4. Use a time step that resolves the vehicle speed and highest mode of interest.
5. Verify against a benchmark or measured response.

**Transferable rule.** A static midspan load cannot predict VBI. Use a moving load, a vehicle model, or a UEL, and record speed, axle spacing, track stiffness, and time step.

## 4. Segmental CFST pier with external replaceable energy dissipator

**Source:** `S0503` — *Cyclic Testing on Seismic Behavior of Segmental Assembled CFST Bridge Pier with External Replaceable Energy Dissipator* (2022).

**What the study modelled.** An ABAQUS finite element model of a concrete-filled steel tube (CFST) pier to analyze the force in an external replaceable energy dissipator and verify its feasibility. The test included two groups of segmentally assembled CFST piers under reciprocating loading; the analysis examined hysteresis, prestress loss, and opening of the indirect joint.

**Modelling sequence.**

1. Model the CFST pier with shell/solid elements and a concrete core; use appropriate steel plasticity and concrete model.
2. Model segment joints and post-tensioned prestressed reinforcement.
3. Model the external energy dissipator with connector/spring/plastic elements.
4. Apply cyclic displacement loading.
5. Check hysteresis, prestress loss, joint opening, and dissipator force.

**Transferable rule.** For segmental piers, the joint and prestress are the model. A monolithic pier model cannot predict joint opening or prestress loss.

## 5. UHPC wet joint of a precast bridge deck

**Source:** `S0335` — *Experimental Study on Flexural Resistance of UHPC Wet Joint Precast Reinforced Concrete Bridge Deck Slabs with Variable Cross-Section* (2024).

**What the study modelled.** Flexural tests and ABAQUS/CAE (2020) numerical simulations of precast bridge deck panels with UHPC wet joints. The numerical model matched load–displacement curves and identified damage locations; different wet-joint forms were compared.

**Modelling sequence.**

1. Build the deck panel and wet joint with solid/shell elements and explicit joint geometry.
2. Model reinforcement and interface; use a calibrated concrete/UHPC damage model.
3. Apply flexural loading and supports matching the test.
4. Compare load–displacement and damage location.
5. Run a parametric study of joint geometry/reinforcement.

**Transferable rule.** UHPC tension/bond parameters must be calibrated; ordinary concrete softening is not transferable. Mesh refinement in the joint is required.

## 6. Orthotropic steel deck fatigue

**Source:** `S0416` — *Fatigue Life Evaluation of Orthotropic Steel Deck of Steel Bridges Using Experimental and Numerical Methods* (2023).

**What the study modelled.** A full-scale segment of an orthotropic steel deck (OSD) from an urban rail cable-stayed bridge, with static and fatigue tests, ABAQUS and Franc3D analysis, and a parametric study of U-rib thickness, roof thickness, and diaphragm thickness using linear elastic fracture mechanics and Paris' law.

**Modelling sequence.**

1. Build a full-scale OSD segment with shell/solid elements and realistic weld geometry.
2. Apply fatigue load spectrum and boundary conditions matching the test.
3. Use submodelling or fracture mechanics for the weld detail.
4. Study stress intensity factor range and crack growth.
5. Validate against test fatigue life.

**Transferable rule.** Global shell models cannot predict weld fatigue; a refined submodel with fracture mechanics is required. Thickness sensitivity must be evaluated at the detail level.

## 7. Prestressed bridge deck under blast loading

**Source:** `S0534` — *Prestressed Bridge Deck Responses to Blast Loads* (2021).

**What the study modelled.** Simply supported prestressed concrete girder spans of the Sheikh Saad Bridge, Iraq, modelled in Abaqus/Explicit. Concrete and steel properties were modified for high strain rates; the built-in CDP model with element deletion (available since Abaqus 2019) was used for concrete damage and spalling. Various charge sizes and locations above/below the deck were studied.

**Modelling sequence.**

1. Build the deck/girder with solid elements and explicit reinforcement/prestress.
2. Use strain-rate-dependent concrete/steel properties.
3. Use CDP with calibrated damage and element deletion.
4. Apply blast loading (incident wave/CONWEP) in Abaqus/Explicit.
5. Check damage, spalling, energy balance, and mesh sensitivity.

**Transferable rule.** Blast models are explicit, strain-rate-dependent, and mesh-sensitive. Element deletion and CDP parameters must be calibrated and reported.

## 8. Tunnel–soil–bridge pile interaction

**Source:** `S0462` — *Shaking Table Test and Numerical Simulation Study on Tunnel-Soil-Bridge Pile Structure Interaction System* (2022).

**What the study modelled.** A shaking table test and numerical model of a surface structure–soil–underground structure interaction system. A Kelvin constitutive model subroutine was introduced, and an equivalent linear method was used for sand nonlinearity.

**Modelling sequence.**

1. Build a soil domain with the tunnel and bridge pile group.
2. Use a calibrated soil constitutive model (Kelvin/viscoelastic or equivalent linear).
3. Apply seismic base motion and far-field boundaries.
4. Compare pile/tunnel/soil dynamic responses with the shaking table.
5. Study the influence of the tunnel and pile group on site response.

**Transferable rule.** Soil–structure interaction is a system problem; pile-only or tunnel-only models miss the coupling. Boundary conditions and soil constitutive calibration dominate.

## 9. Suspension bridge pile foundation in a fault zone

**Source:** `S0280` — *Ultimate Load-Bearing Capacity and Sustainable Performance of Pile Foundations of Yanji Suspension Bridge in Fault Zone Based on Refined Geological Model* (2024).

**What the study modelled.** Triaxial tests on mylonite from the Yanji suspension bridge site near a fault zone; a refined geological model; ABAQUS analysis of pile foundation deformation, stress, failure modes, and ultimate capacity under different bridge load levels. The mylonite was represented by the Mohr–Coulomb criterion.

**Modelling sequence.**

1. Build a refined geological/soil domain with the pile group.
2. Calibrate Mohr–Coulomb parameters from triaxial tests.
3. Apply bridge load levels; use a pushover or load-increase analysis.
4. Check deformation, failure mode, and ultimate capacity.
5. Compare with site/geological data.

**Transferable rule.** For fault-zone foundations, a refined geological model and calibrated strength parameters are more important than mesh refinement alone.

## 10. Composite steel–concrete joint of a hybrid girder

**Source:** `S0402` — *Modeling and Testing of a Composite Steel–Concrete Joint for Hybrid Girder Bridges* (2023).

**What the study modelled.** A steel–concrete composite joint for hybrid girder bridges, tested and modeled in ABAQUS; parametric studies examined shear connectors and prestressing. The concrete filling prevented extensive steel flange buckling and improved load capacity.

**Modelling sequence.**

1. Build the steel–concrete joint with shell/solid elements and explicit connectors/prestress.
2. Use steel plasticity and a calibrated concrete model.
3. Apply the test load/boundary conditions.
4. Compare load–displacement and failure mode.
5. Parametrize connector and prestress details.

**Transferable rule.** A composite joint model needs explicit steel–concrete interface and prestress; a merged homogeneous section cannot predict connector demand or local buckling.

## 11. Corroded steel wire fatigue in a cable system

**Source:** `S0638` — *Research on the Damage Evolution Process of Steel Wire with Pre-Corroded Defects in Cable-Stayed Bridges* (2019).

**What the study modelled.** A continuum damage mechanics fatigue model for pre-corroded steel wire, implemented as a UMAT in ABAQUS. Pitting defects were modeled from AutoCAD/Rhino/ABAQUS; the life-and-death element method simulated damage evolution and fatigue life. Irregular pit shape controlled stress concentration and life.

**Transferable rule.** Corrosion–fatigue needs a verified UMAT, realistic pit geometry, and state-variable checks. A smooth wire model cannot predict pit-induced failure.

## 12. CFRP repair of metallic bridge plates

**Source:** `S0537` — *Numerical Investigation on the Fatigue Life of Non-Cracked Metallic Plates Repaired with Bonded CFRP* (2021).

**What the study modelled.** A numerical study of non-cracked metallic plates strengthened with bonded CFRP to extend fatigue life. The paper frames CFRP as a stiffness/strength intervention without welding or drilling; the bond and fatigue behavior govern.

**Transferable rule.** CFRP strengthening models need anisotropic lamina properties, adhesive/cohesive interface, and a fatigue calibration. Treating CFRP as isotropic steel overestimates the benefit.
