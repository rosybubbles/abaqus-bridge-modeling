# 01 — Bridge archetypes and modelling recipes

Each recipe is a playbook for choosing the structural system, elements, sections, materials, constraints, mesh, analysis steps, and checks. The first seven have deterministic generators in `scripts/`; the remaining four are modelling playbooks without a parametric generator.

## Quick selection table

| Archetype | 中文 | Span range | Default idealization | Primary elements | Generator |
|---|---|---|---|---|---|
| Girder bridge | 梁桥 | 10–80 m | beam grillage | B31, SPRINGA | `girder` |
| Box-girder bridge | 箱梁桥 | 25–300 m | shell mid-surface | S4R, B31, SPRINGA | `box_girder` |
| Cable-stayed bridge | 斜拉桥 | 150–1100 m | edge-girder grillage + pylon + cables | B31, T3D2, SPRINGA | `cable_stayed` |
| Suspension bridge | 悬索桥 | 300–2000 m | grillage + towers + main cables | B31, T3D2, SPRINGA | `suspension` |
| Arch bridge | 拱桥 | 50–550 m | beam ribs + deck | B31, T3D2 or B31, SPRINGA | `arch` |
| Truss bridge | 桁架桥 | 40–250 m | pin-jointed 3D truss + deck | T3D2, B31 | `truss` |
| Pier and foundation | 桥墩与基础 | substructure | beam + Winkler springs | B31, SPRINGA | `pier_foundation` |
| Rigid-frame bridge | 刚构桥 | 30–250 m | beam grillage/spine | B31 | playbook |
| Composite bridge | 组合桥梁 | 20–200 m | shell/solid assembly | S4R, C3D8R, COH3D8 | playbook |
| Railway bridge | 铁路桥梁 | 10–500 m | bridge + track + vehicle | B31, S4R, SPRINGA | playbook |
| Pedestrian bridge | 人行桥 | 15–200 m | beam/shell + mass | B31, S4R, T3D2 | playbook |

## 1. Girder bridge — beam grillage (`girder`)

**When to use.** Global load path, bearing reactions, longitudinal and transverse distribution, influence lines, preliminary design, modal trends for slab-on-girder or precast girder bridges.

**Geometry.**

- longitudinal girder lines at the real spacing;
- transverse beams at supports, midspan, and load points;
- pier top offset below the deck by the bearing height;
- bearing nodes vertically aligned with pier nodes.

**Sections.**

- deck longitudinal and transverse members: `*BEAM SECTION, SECTION=RECT`, with depth along the section orientation direction;
- pier columns: `RECT`, orientation along global X;
- equivalent stiffness must be derived from the true girder/slab section, not guessed.

**Constraints.**

- vertical bearing springs (`SPRINGA`) between deck and pier/abutment;
- transverse restraint by `*EQUATION` on DOF 2;
- longitudinal fixity at one support only;
- pier base fixed; do not share deck and pier nodes.

**Mesh.** 8–12 beam elements per span; nodes at supports and concentrated loads.

**Analysis.** Static gravity; static live load; `*FREQUENCY`; optional quasi-static moving-load steps. For true vehicle–bridge interaction use a moving-load subroutine or vehicle model, not a static midspan load.

**Checks.** Bearing reactions; zero-length springs; section orientation; first vertical frequency; total mass; no accidental frame action at bearings.

**Limits.** Local slab stress, cracking, local buckling, and bearing stress require a shell/solid submodel.

**Example.** `examples/specs/girder_2x30.json`.

## 2. Box-girder bridge — shell model (`box_girder`)

**When to use.** Torsion, distortion, transverse load distribution, web shear, diaphragm behavior, and global shell response of single-cell or multi-cell box girders.

**Geometry.**

- true top slab width, bottom slab width, web depth, cantilever overhangs;
- separate top slab, bottom slab, webs, cantilevers, and diaphragms;
- diaphragms at supports and at concentrated load points.

**Sections.**

- separate `*SHELL SECTION` for top slab, bottom slab, webs, cantilevers, and diaphragms;
- true wall/slab thickness; consistent shell normals (top +Z, bottom −Z, left web −Y, right web +Y);
- shell mid-surface geometry, not node spacing, defines the section reference surface.

**Constraints.**

- bearings as vertical springs at the web lines;
- lateral restraint by equations;
- diaphragms connected to webs and slabs;
- pier cap and column below the bearing seat;
- no shared deck/pier nodes.

**Mesh.** 4–6 elements across web depth; at least 3 across slab width; refine at bearings, diaphragms, and load points.

**Analysis.** Static gravity; live load patch; frequency; buckling; thermal gradient. For cracking/damage, use CDP with calibrated tension softening and mesh objectivity.

**Checks.** Shell normals; diaphragm connectivity; bearing reactions; web shear; torsional distortion; mesh convergence; CDP mesh sensitivity.

**Limits.** Bond slip, rebar anchorage, local bearing stress, and crack width require rebar/cohesive/solid submodels.

**Example.** `examples/specs/box_girder_40.json`.

## 3. Cable-stayed bridge (`cable_stayed`)

**When to use.** Global deck–pylon–cable interaction, cable tension, pylon base reactions, modal properties, moving-load or seismic response of a three-span cable-stayed bridge.

**Geometry.**

- three spans: side, main, side; two pylons at the main-span ends;
- deck as two edge girders with transverse beams;
- pylon legs outside the deck, cross beams at bearing and top levels;
- cable anchors on the deck at fractions of the adjacent spans; top anchors at the pylon cross beam.

**Elements and sections.**

- deck and pylon: B31 with `RECT` or equivalent box sections;
- stay cables: T3D2 with `*TRUSS SECTION, NO COMPRESSION`;
- bearings: SPRINGA plus lateral equations.

**Material.** Elastic concrete/steel for service; cable steel with E, density, area; CDP/plasticity only for ultimate or seismic studies.

**Prestress.** The generator has no initial cable prestress; gravity equilibrium tensions the cables. Service-state pretension, construction stages, and cable loss must be calibrated before design use. A temperature-contraction or initial-stress prestress step can be added after verifying the target release's syntax and equilibrium.

**Mesh.** 10–20 deck elements per main span; cable anchors at real spacing; pylon elements at cross-beam levels.

**Analysis.** Static with `NLGEOM=YES`; frequency; moving load; seismic; buckling. For long spans, geometric nonlinearity is mandatory.

**Checks.** All cables in tension; pylon base reactions; deck bearing reactions; tower/deck clearance; prestress equilibrium; first modes; cable slack under load cases.

**Limits.** Grillage cannot resolve deck local buckling; cable sag needs multiple truss elements or NLGEOM; wind stability requires an aeroelastic model.

**Example.** `examples/specs/cable_stayed_100-300-100.json`.

## 4. Suspension bridge (`suspension`)

**When to use.** Global load path, main-cable/hanger tension, tower and anchor reactions, modal trends, and moving-load response of a three-span suspension bridge.

**Geometry.**

- two towers at the main-span ends; side spans to ground anchors;
- main cable parabolic in the main span and linear in side spans;
- hangers at deck stations where the cable is above the deck;
- deck as edge-girder grillage with transverse beams;
- tower legs outside the deck with cross beams at bearing and top levels.

**Elements and sections.**

- deck/tower: B31 `RECT`;
- main cables and hangers: T3D2, `NO COMPRESSION`;
- anchors: fixed nodes at the cable ends;
- bearings: SPRINGA + lateral equations.

**Analysis.** Static with `NLGEOM=YES`; frequency; moving load; seismic; wind. Cable sag and unstressed length must be calibrated; the generator uses a parabolic profile with `sag_ratio`.

**Checks.** Main cable and hanger tension positive; sag ratio; anchor reactions; tower base reactions; NLGEOM enabled; tower saddle alignment; hanger omission near anchors where the cable is below deck.

**Limits.** Grillage cannot resolve deck local stress; wind flutter requires aeroelastic analysis; cable loss and construction sequence are not modeled by the generator.

**Example.** `examples/specs/suspension_200-800-200.json`.

## 5. Arch bridge (`arch`)

**When to use.** Deck arch or tied/through arch global response, arch thrust, hanger/column forces, buckling, and modal trends.

**Geometry.**

- parabolic arch ribs with rise `arch_rise_m`;
- deck above the arch by `arch_clearance_m`;
- rib spacing and cross bracing;
- spandrel columns for a deck arch or tension-only hangers for a tied arch.

**Elements and sections.**

- arch ribs and deck: B31 `RECT`;
- spandrel columns: B31 `RECT`;
- tied-arch hangers: T3D2 `NO COMPRESSION`;
- arch springings fixed; deck ends on bearing springs.

**Analysis.** Static with `NLGEOM=YES`; frequency; buckling; seismic; thermal.

**Checks.** Arch thrust at springings; hanger/column force sign; out-of-plane stability; buckling factor; deck support reactions; rise/span ratio.

**Limits.** Beam arch cannot resolve local plate buckling; masonry arch requires contact/backfill; hanger slack needs tension-only behavior.

**Example.** `examples/specs/arch_120.json`.

## 6. Truss bridge (`truss`)

**When to use.** Pin-jointed global truss behavior, member axial forces, support reactions, buckling of compression members, and modal trends.

**Geometry.**

- two truss planes at the deck edges; top/bottom chords, verticals, diagonals;
- panel length from the requested value; panel count rounded, actual panel = L / n;
- top and bottom lateral bracing;
- deck grillage connected to bottom chord nodes.

**Elements and sections.**

- truss members and bracing: T3D2 with `*TRUSS SECTION` (no `NO COMPRESSION`; truss members carry compression);
- deck beams: B31 `RECT` with concrete material;
- left bottom-chord nodes pinned in x, y, z; right nodes rollers restraining y and z.

**Analysis.** Static gravity; live load; frequency; buckling; moving load.

**Checks.** Support releases; zero-force members; compression member buckling; deck-to-chord connection; lateral stability; member force signs.

**Limits.** Pin-jointed model ignores gusset stiffness and secondary bending; local gusset stress needs a shell/solid submodel.

**Example.** `examples/specs/truss_100.json`.

## 7. Pier and pile foundation (`pier_foundation`)

**When to use.** Pier stiffness, pile head stiffness, pile group response, and soil–structure interaction for a substructure.

**Geometry.**

- pier column, cap beam grid, 2×2 pile group, pile length;
- soil springs along each pile and at the tip.

**Elements and sections.**

- pier, cap, piles: B31 `RECT` (pile section is an equivalent square of side `pile_diameter_m`; replace with a circular section for design);
- soil: SPRINGA in x, y, and at the tip;
- pile head shares cap corner nodes; cap beam grid at z = 0.

**Analysis.** Static gravity; service vertical/lateral load; frequency; seismic pushover or response history with calibrated soil springs.

**Checks.** Pile head stiffness; soil spring calibration; pile group efficiency; base boundary distance; plastic hinge location; spring units.

**Limits.** Winkler springs cannot capture 3D pile–soil–pile interaction; continuum soil needs careful boundary and initial stress.

**Example.** `examples/specs/pier_foundation.json`.

## 8. Rigid-frame bridge (playbook)

**When to use.** Continuous rigid-frame bridges where deck and piers are monolithic and frame moments dominate.

**Recipe.**

- deck and piers as B31; model haunches with variable depth or multiple sections;
- monolithic pier–deck joint: share nodes or use a rigid body/tie that transfers moments;
- pier base fixed or elastic foundation springs;
- abutments on bearings;
- thermal restraint is critical: a rigid frame resists expansion and develops temperature moments;
- check pier moments, base reactions, thermal effects, and foundation stiffness sensitivity.

**Limits.** Beam joint cannot resolve local anchorage or plastic hinge; use a shell/solid submodel for the joint.

## 9. Composite bridge (playbook)

**When to use.** Steel girders/trusses acting compositely with a concrete deck through shear connectors; interface slip or connector demand is important.

**Recipe.**

- steel web/flange: S4R or B31; concrete deck: C3D8R/S4R; connectors: tie/embedded or cohesive/contact;
- model concrete and steel separately; do not merge into one homogeneous shell when slip or connector demand is requested;
- include different thermal expansion of steel and concrete;
- construction stage: concrete deck may be cast on non-composite girders; model staged activation;
- check connector demand, interface slip, thermal differential, and mesh convergence.

**Limits.** Smeared connectors cannot predict local connector failure; cohesive parameters need tests.

## 10. Railway bridge (playbook)

**When to use.** High-speed or heavy-haul railway bridges, track–bridge interaction, resonance, running safety.

**Recipe.**

- bridge: beam/shell model; track: beam/shell with fastener and ballast springs;
- vehicle: moving axle loads, mass-spring-damper system, or full vehicle–bridge interaction;
- time step must resolve the highest mode and wheel-passing frequency;
- check resonance speed, track–bridge relative displacement, wheel unloading, running safety indices, ballast stress.

**Limits.** A simple moving load cannot predict vehicle–bridge interaction; track irregularity needs a measured or code spectrum.

## 11. Pedestrian bridge (playbook)

**When to use.** Light, slender bridges governed by vibration serviceability and human-induced loading.

**Recipe.**

- deck and cables/arches as beam/shell/truss;
- include non-structural mass (railings, deck wearing surface);
- modal analysis with real support releases;
- walking/running harmonic loads; check vertical and lateral frequencies, damping, comfort threshold, and lock-in risk.

**Limits.** Comfort limits vary by code; fixed loads do not capture human–structure interaction.
