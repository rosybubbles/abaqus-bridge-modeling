# 17 — Archetype index

Auto-generated from `data/archetypes.json`.

| ID | English | 中文 | Span | Generator | Related concepts |
|---|---|---|---|---|---|
| `girder_grillage` | Girder bridge - beam grillage | 梁桥 - 梁格模型 | 10-80 m | `girder_grillage` | `archetype_girder`, `el_b31`, `sec_beam_rect`, `con_bearing_fixed`, `mesh_beam` |
| `box_girder_shell` | Box girder - shell model | 箱梁 - 壳模型 | 25-300 m | `box_girder_shell` | `archetype_box_girder`, `el_s4r`, `sec_shell`, `mat_cdp`, `con_diaphragm` |
| `cable_stayed` | Cable-stayed bridge | 斜拉桥 | 150-1100 m | `cable_stayed` | `archetype_cable_stayed`, `el_t3d2`, `sec_truss`, `con_cable_prestress`, `an_dynamic_implicit` |
| `suspension` | Suspension bridge | 悬索桥 | 300-2000 m | `suspension` | `archetype_suspension`, `el_t3d2`, `con_anchor`, `an_static`, `pit_nonlinear_geometry` |
| `arch` | Arch bridge | 拱桥 | 50-550 m | `arch` | `archetype_arch`, `el_b31`, `con_arch_springing`, `an_buckle` |
| `truss` | Truss bridge | 桁架桥 | 40-250 m | `truss` | `archetype_truss`, `el_t3d2`, `con_bearing_expansion`, `an_buckle` |
| `rigid_frame` | Rigid-frame bridge | 刚构桥 | 30-250 m | `girder_grillage` | `archetype_rigid_frame`, `con_pier_deck`, `load_temperature` |
| `pier_foundation` | Pier and pile foundation | 桥墩与桩基础 | substructure | `pier_foundation` | `archetype_pier_foundation`, `con_soil_structure`, `el_springa`, `mat_mohr_coulomb` |
| `composite` | Composite bridge | 组合桥梁 | 20-200 m | `-` | `archetype_composite`, `con_tie`, `con_embedded`, `el_coh3d8` |
| `railway` | Railway bridge | 铁路桥梁 | 10-500 m | `-` | `archetype_railway`, `load_vehicle`, `con_vehicle_link`, `an_dynamic_implicit` |
| `pedestrian` | Pedestrian bridge | 人行桥 | 15-200 m | `-` | `archetype_pedestrian`, `an_frequency`, `load_moving` |
