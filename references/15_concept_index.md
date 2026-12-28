# 15 — Concept index

Auto-generated from `data/concepts.json`. Use the ID in model cards and source traces.

## analysis (16)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `an_acoustic` | Acoustic and vibro-acoustic | 声学与振动噪声 | `*ACOUSTIC`, `*ACOUSTIC SECTION` | M0047 |
| `an_buckle` | Linear buckling | 线性屈曲 | `*BUCKLE`, `*IMPERFECTION` | M0040, M0047, S0772, S1140 |
| `an_cel_sph` | CEL and SPH | CEL 与 SPH | `*DYNAMIC, EXPLICIT` | M0047, S0386 |
| `an_coupled_temp_disp` | Coupled temperature-displacement | 温度-位移耦合 | `*COUPLED TEMPERATURE-DISPLACEMENT` | M0047, S0375 |
| `an_direct_cyclic` | Direct cyclic | 直接循环 | `*DIRECT CYCLIC` | M0047, S0615 |
| `an_dynamic_explicit` | Explicit dynamic | 显式动力 | `*DYNAMIC, EXPLICIT` | M0030, M0047, S0534, S0498 |
| `an_dynamic_implicit` | Implicit dynamic | 隐式动力 | `*DYNAMIC`, `*STEP` | M0030, M0012, M0047, S0606 |
| `an_frequency` | Natural frequency extraction | 自振频率提取 | `*FREQUENCY`, `*STEP` | M0024, M0012, M0047, S1066 |
| `an_heat_transfer` | Heat transfer | 热传导 | `*HEAT TRANSFER`, `*FILM`, `*RADIATE`, `*DFLUX` | M0047, S0444, S0375, S1128 |
| `an_modal_dynamic` | Modal dynamic | 模态动力 | `*MODAL DYNAMIC`, `*AMPLITUDE` | M0024, M0030, M0047, S1066 |
| `an_restart` | Restart and staged construction | 重启与分期施工 | `*RESTART, WRITE`, `*RESTART, READ`, `*STEP` | M0012, M0047 |
| `an_soils` | Soils and consolidation | 土体与固结 | `*SOILS, CONSOLIDATION`, `*PERMEABILITY` | M0047, S0832 |
| `an_static` | Static general | 通用静力 | `*STATIC`, `*STEP` | M0013, M0012, M0047 |
| `an_static_riks` | Riks arc-length static | Riks 弧长法静力 | `*STATIC, RIKS` | M0013, M0047, S0772 |
| `an_steady_state_dynamic` | Steady-state dynamic | 稳态动力 | `*STEADY STATE DYNAMICS` | M0047, S0726 |
| `an_substructure` | Substructuring | 子结构 | `*SUBSTRUCTURE` | M0047 |

## bridge_type (11)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `archetype_arch` | Arch bridge | 拱桥 | `*BEAM SECTION`, `*TRUSS SECTION`, `*BOUNDARY` | M0042, M0008, S0772, S0386 |
| `archetype_box_girder` | Box-girder bridge | 箱梁桥 | `*SHELL SECTION`, `*BEAM SECTION`, `*SOLID SECTION` | M0016, S1004, S0690, S0996 |
| `archetype_cable_stayed` | Cable-stayed bridge | 斜拉桥 | `*TRUSS SECTION, NO COMPRESSION`, `*BEAM SECTION`, `*INITIAL CONDITIONS` | M0008, S0444, S0459, S0416 |
| `archetype_composite` | Composite bridge | 组合桥梁 | `*SHELL SECTION`, `*SOLID SECTION`, `*TIE`, `*EMBEDDED REGION` | M0016, M0015, M0009, M0026 |
| `archetype_girder` | Girder bridge | 梁桥 | `*BEAM SECTION`, `*SHELL SECTION` | M0042, M0016, S1004, S0781 |
| `archetype_pedestrian` | Pedestrian bridge | 人行桥 | `*FREQUENCY`, `*MODAL DYNAMIC`, `*DLOAD` | M0024, M0030, S0290 |
| `archetype_pier_foundation` | Pier and foundation | 桥墩与基础 | `*BEAM SECTION`, `*SOLID SECTION`, `*SPRING` | M0014, M0015, S0832, S0462 |
| `archetype_railway` | Railway bridge | 铁路桥梁 | `*BEAM SECTION`, `*SPRING`, `*DYNAMIC` | M0030, S0726, S0612, S0689 |
| `archetype_rigid_frame` | Rigid-frame bridge | 刚构桥 | `*BEAM SECTION`, `*TIE`, `*BOUNDARY` | M0042, S1004, S0690 |
| `archetype_suspension` | Suspension bridge | 悬索桥 | `*TRUSS SECTION, NO COMPRESSION`, `*STATIC, NLGEOM=YES`, `*FREQUENCY` | M0008, M0013, S1066, S0849 |
| `archetype_truss` | Truss bridge | 桁架桥 | `*TRUSS SECTION`, `*BEAM SECTION`, `*BOUNDARY` | M0008, M0042, S1140 |

## constraint (21)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `con_anchor` | Cable anchorage | 拉索锚固 | `*COUPLING`, `*RIGID BODY`, `*SOLID SECTION` | M0033, M0017, S0459, S0444 |
| `con_arch_springing` | Arch springing | 拱脚约束 | `*BOUNDARY`, `*SPRING`, `*TIE` | M0041, M0014, S0772, S0386 |
| `con_bearing_expansion` | Expansion bearing idealization | 活动支座理想化 | `*SPRING`, `*EQUATION` | M0014, M0025, M0047 |
| `con_bearing_fixed` | Fixed bearing idealization | 固定支座理想化 | `*SPRING`, `*EQUATION`, `*BOUNDARY` | M0014, M0025, M0047 |
| `con_cable_prestress` | Cable and tendon prestress | 索与预应力筋张拉 | `*INITIAL CONDITIONS, TYPE=STRESS`, `*TEMPERATURE`, `*EXPANSION` | M0023, M0010, M0047, S0444 |
| `con_connector` | Connector behavior | 连接器行为 | `*CONNECTOR BEHAVIOR`, `*CONNECTOR ELASTICITY`, `*CONNECTOR DAMPING` | M0035, M0047 |
| `con_contact` | Contact interaction | 接触相互作用 | `*CONTACT PAIR`, `*SURFACE INTERACTION`, `*FRICTION` | M0034, M0047 |
| `con_coupling` | Coupling constraint | 耦合约束 | `*COUPLING`, `*KINEMATIC`, `*DISTRIBUTING` | M0033, M0047 |
| `con_diaphragm` | Diaphragm and cross-frame | 横隔板与横撑 | `*SHELL SECTION`, `*BEAM SECTION`, `*TIE` | M0016, M0042, S1004, S1140 |
| `con_embedded` | Embedded region | 嵌入区域 | `*EMBEDDED REGION` | M0026, M0047, S1004 |
| `con_equation` | Linear equation constraint | 线性方程约束 | `*EQUATION` | M0025, M0047 |
| `con_modal_support` | Modal boundary conditions | 模态边界条件 | `*BOUNDARY`, `*FREQUENCY` | M0041, M0024, M0047 |
| `con_mpc` | Multi-point constraint | 多点约束 | `*MPC` | M0021, M0047 |
| `con_pier_deck` | Pier-deck connection | 墩梁连接 | `*SPRING`, `*EQUATION`, `*TIE`, `*RIGID BODY` | M0009, M0025, M0014, S1004 |
| `con_rigid_body` | Rigid body | 刚体约束 | `*RIGID BODY`, `*BOUNDARY` | M0017, M0047 |
| `con_rigid_link` | Rigid link | 刚性连杆 | `*RIGID BODY`, `*MPC`, `*EQUATION` | M0017, M0021, M0025 |
| `con_soil_structure` | Soil-structure interaction | 土-结构相互作用 | `*SPRING`, `*CONTACT PAIR`, `*SOLID SECTION` | M0014, M0034, M0047, S0832 |
| `con_spring` | Spring support | 弹簧支承 | `*SPRING`, `*ELEMENT, TYPE=SPRINGA` | M0014, M0047 |
| `con_symmetry` | Symmetry and anti-symmetry | 对称与反对称 | `*BOUNDARY, SYMMETRY`, `*BOUNDARY, ANTISYMMETRY` | M0041, M0047 |
| `con_tie` | Tie constraint | 绑定约束 | `*TIE`, `*SURFACE` | M0009, M0011, M0047 |
| `con_vehicle_link` | Vehicle-bridge coupling | 车桥耦合连接 | `*CONTACT PAIR`, `*CLOAD`, `*AMPLITUDE`, `*USER ELEMENT` | M0034, M0044, M0047, S0606 |

## element (18)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `el_b31` | B31 2-node beam | B31 两节点梁 | `*ELEMENT, TYPE=B31`, `*BEAM SECTION` | M0028, M0042, M0047 |
| `el_b32` | B32 3-node beam | B32 三节点梁 | `*ELEMENT, TYPE=B32`, `*BEAM SECTION` | M0028, M0042 |
| `el_c3d10` | C3D10 quadratic tetrahedron | C3D10 二次四面体 | `*ELEMENT, TYPE=C3D10`, `*SOLID SECTION` | M0028, M0015 |
| `el_c3d20r` | C3D20R 20-node brick | C3D20R 二十节点六面体 | `*ELEMENT, TYPE=C3D20R`, `*SOLID SECTION` | M0028, M0015, M0047 |
| `el_c3d4` | C3D4 linear tetrahedron | C3D4 线性四面体 | `*ELEMENT, TYPE=C3D4`, `*SOLID SECTION` | M0028, M0015 |
| `el_c3d8i` | C3D8I incompatible-mode brick | C3D8I 非协调模式六面体 | `*ELEMENT, TYPE=C3D8I`, `*SOLID SECTION` | M0028, M0015, M0047 |
| `el_c3d8r` | C3D8R 8-node brick | C3D8R 八节点六面体 | `*ELEMENT, TYPE=C3D8R`, `*SOLID SECTION` | M0028, M0015, M0047 |
| `el_cin3d8` | CIN3D8 infinite element | CIN3D8 无限元 | `*ELEMENT, TYPE=CIN3D8`, `*SOLID SECTION` | M0028, M0047 |
| `el_coh3d8` | COH3D8 cohesive element | COH3D8 内聚力单元 | `*ELEMENT, TYPE=COH3D8`, `*COHESIVE SECTION`, `*DAMAGE INITIATION` | M0028, M0047, S0537 |
| `el_conn3d2` | CONN3D2 connector | CONN3D2 连接器 | `*ELEMENT, TYPE=CONN3D2`, `*CONNECTOR SECTION`, `*CONNECTOR BEHAVIOR` | M0028, M0035, M0047 |
| `el_mass` | MASS point mass | MASS 集中质量 | `*ELEMENT, TYPE=MASS`, `*MASS` | M0028, M0047 |
| `el_r3d4` | R3D4 rigid quadrilateral | R3D4 刚性四边形 | `*ELEMENT, TYPE=R3D4`, `*RIGID BODY` | M0028, M0017 |
| `el_s4` | S4 4-node fully integrated shell | S4 四节点完全积分壳 | `*ELEMENT, TYPE=S4`, `*SHELL SECTION` | M0028, M0016 |
| `el_s4r` | S4R 4-node shell | S4R 四节点壳 | `*ELEMENT, TYPE=S4R`, `*SHELL SECTION` | M0028, M0016, M0047 |
| `el_s8r` | S8R 8-node shell | S8R 八节点壳 | `*ELEMENT, TYPE=S8R`, `*SHELL SECTION` | M0028, M0016, M0047 |
| `el_sc8r` | SC8R continuum shell | SC8R 连续壳 | `*ELEMENT, TYPE=SC8R`, `*SOLID SECTION` | M0028, M0015, M0047 |
| `el_springa` | SPRINGA 2-node axial spring | SPRINGA 两节点轴向弹簧 | `*ELEMENT, TYPE=SPRINGA`, `*SPRING` | M0028, M0014, M0047 |
| `el_t3d2` | T3D2 2-node truss | T3D2 两节点桁架 | `*ELEMENT, TYPE=T3D2`, `*TRUSS SECTION, NO COMPRESSION` | M0028, M0008, M0047 |

## load (13)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `load_blast` | Blast and impact | 爆炸与冲击 | `*DYNAMIC, EXPLICIT`, `*INCIDENT WAVE INTERACTION`, `*INCIDENT WAVE PROPERTY` | M0030, M0047, S0534, S0498 |
| `load_concentrated` | Concentrated load | 集中荷载 | `*CLOAD` | M0039, M0047 |
| `load_construction` | Construction stage load | 施工阶段荷载 | `*MODEL CHANGE`, `*STEP`, `*RESTART` | M0012, M0047, S1004, S0690 |
| `load_displacement` | Prescribed displacement | 强迫位移 | `*BOUNDARY`, `*AMPLITUDE` | M0041, M0044, M0047 |
| `load_gravity` | Gravity load | 重力荷载 | `*DLOAD, GRAV`, `*DENSITY` | M0031, M0032, M0047 |
| `load_moving` | Moving load | 移动荷载 | `*CLOAD`, `*AMPLITUDE`, `*DLOAD`, `VDLOAD` | M0044, M0031, M0047, S0606 |
| `load_pressure` | Pressure load | 压力荷载 | `*DLOAD, P` | M0031, M0047 |
| `load_prestress` | Prestress | 预应力 | `*INITIAL CONDITIONS, TYPE=STRESS`, `*TEMPERATURE`, `*EXPANSION` | M0023, M0010, M0047, S1004 |
| `load_seismic` | Seismic base motion | 地震基底运动 | `*BOUNDARY, TYPE=ACCELERATION`, `*AMPLITUDE`, `*MODAL DYNAMIC` | M0030, M0041, M0044, M0047 |
| `load_temperature` | Temperature and thermal gradient | 温度与温度梯度 | `*TEMPERATURE`, `*EXPANSION`, `*INITIAL CONDITIONS, TYPE=TEMPERATURE` | M0010, M0023, M0047, S0444 |
| `load_thermal_gradient` | Thermal gradient | 温度梯度 | `*TEMPERATURE`, `*EXPANSION`, `*FIELD` | M0010, M0047, S0444, S1128 |
| `load_vehicle` | Vehicle load | 车辆荷载 | `*CLOAD`, `*MASS`, `*CONTACT PAIR`, `VDLOAD` | M0039, M0028, M0047, S0606 |
| `load_wind` | Wind load | 风荷载 | `*DLOAD, P`, `*AMPLITUDE` | M0031, M0044, M0047 |

## material (12)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `mat_cdp` | Concrete damaged plasticity | 混凝土损伤塑性 | `*CONCRETE DAMAGED PLASTICITY`, `*CONCRETE COMPRESSION HARDENING`, `*CONCRETE TENSION STIFFENING`, `*CONCRETE COMPRESSION DAMAGE` | M0037, M0038, M0036, M0047 |
| `mat_damage_umat` | User material and damage | 用户材料与损伤 | `*USER MATERIAL`, `*DEPVAR`, `*USER SUBROUTINES` | M0004, M0047, S0615, S0638 |
| `mat_drucker_prager` | Drucker-Prager | Drucker-Prager 模型 | `*DRUCKER PRAGER`, `*DRUCKER PRAGER HARDENING`, `*ELASTIC` | M0047, S0386, S0462 |
| `mat_elastic_concrete` | Elastic concrete | 弹性混凝土 | `*ELASTIC`, `*DENSITY`, `*EXPANSION` | M0029, M0032, S1004 |
| `mat_elastic_steel` | Elastic steel | 弹性钢材 | `*ELASTIC`, `*DENSITY`, `*EXPANSION` | M0029, M0032, M0022, S1140 |
| `mat_frp` | FRP composite | FRP 复合材料 | `*ELASTIC, TYPE=LAMINA`, `*FAIL STRESS`, `*DAMAGE INITIATION` | M0047, S0537, S0663, S0447 |
| `mat_hyperelastic` | Hyperelastic elastomer | 超弹性弹性体 | `*HYPERELASTIC`, `*VISCOELASTIC` | M0047, S1099, S0750 |
| `mat_mohr_coulomb` | Mohr-Coulomb | Mohr-Coulomb 模型 | `*MOHR COULOMB`, `*MOHR COULOMB HARDENING`, `*ELASTIC` | M0047, S0832, S0462, S0386 |
| `mat_steel_plastic` | Elastoplastic steel | 弹塑性钢材 | `*ELASTIC`, `*PLASTIC`, `*DENSITY` | M0029, M0022, M0047, S1047 |
| `mat_thermal` | Thermal properties | 热工参数 | `*CONDUCTIVITY`, `*SPECIFIC HEAT`, `*DENSITY`, `*EXPANSION` | M0047, S0444, S1128, S0375 |
| `mat_uhpc` | UHPC | 超高性能混凝土 | `*CONCRETE DAMAGED PLASTICITY`, `*CONCRETE TENSION STIFFENING`, `*ELASTIC` | M0037, M0036, S0670, S0432 |
| `mat_viscoelastic` | Viscoelastic and creep | 粘弹性与徐变 | `*VISCOELASTIC`, `*CREEP` | M0047, S1004, S0996, S0690 |

## mesh (9)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `mesh_beam` | Beam mesh density | 梁网格密度 | `*ELEMENT, TYPE=B31` | M0042, M0047 |
| `mesh_convergence` | Mesh convergence study | 网格收敛性研究 | `*ELEMENT`, `*OUTPUT` | M0047, M0003, S0606 |
| `mesh_free_tet` | Free tetrahedral mesh | 自由四面体网格 | `*ELEMENT, TYPE=C3D10` | M0002, M0047 |
| `mesh_hex` | Structured hex mesh | 结构化六面体网格 | `*ELEMENT, TYPE=C3D8R`, `*ELEMENT, TYPE=C3D20R` | M0002, M0047 |
| `mesh_hourglass` | Hourglass control | 沙漏控制 | `*SECTION CONTROLS, HOURGLASS=ENHANCED` | M0047, M0003 |
| `mesh_shell` | Shell mesh density | 壳网格密度 | `*ELEMENT, TYPE=S4R`, `*SHELL SECTION` | M0016, M0047, S1004 |
| `mesh_solid_thickness` | Through-thickness resolution | 厚度方向网格 | `*ELEMENT`, `*SECTION CONTROLS` | M0047, M0003, S1047 |
| `mesh_sweep` | Swept and mapped meshing | 扫掠与映射网格 | `*ELEMENT`, `*SOLID SECTION` | M0002, M0047 |
| `mesh_tie` | Non-conforming mesh tie | 非协调网格绑定 | `*TIE`, `*SURFACE` | M0009, M0011, M0047 |

## output (10)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `out_energy` | Energy output | 能量输出 | `*ENERGY OUTPUT`, `ALLIE`, `ALLKE`, `ALLAE` | M0018, M0047, M0030 |
| `out_history` | History output | 历程输出 | `*OUTPUT, HISTORY`, `*NODE OUTPUT`, `*ELEMENT OUTPUT` | M0018, M0047 |
| `out_le` | Logarithmic strain LE | 对数应变 LE | `*ELEMENT OUTPUT`, `LE` | M0018, M0047 |
| `out_modal` | Modal results | 模态结果 | `*FREQUENCY`, `*NODE OUTPUT`, `U` | M0024, M0018, M0047, S1066 |
| `out_odb` | ODB extraction | ODB 结果提取 | `odbAccess`, `openOdb`, `fieldOutputs`, `historyRegions` | M0006, M0002, M0047 |
| `out_peeq` | Equivalent plastic strain PEEQ | 等效塑性应变 PEEQ | `*ELEMENT OUTPUT`, `PEEQ`, `PE`, `LE` | M0018, M0047, S1047 |
| `out_rf` | Reaction force RF | 支反力 RF | `*NODE OUTPUT`, `RF`, `RM` | M0018, M0047 |
| `out_s` | Stress S | 应力 S | `*ELEMENT OUTPUT`, `S` | M0018, M0047 |
| `out_sdeg` | Stiffness degradation SDEG | 刚度退化 SDEG | `*ELEMENT OUTPUT`, `SDEG`, `DAMAGET`, `DAMAGEC` | M0018, M0037, M0047, S0337 |
| `out_u` | Displacement U | 位移 U | `*NODE OUTPUT`, `U` | M0018, M0047 |

## pitfall (35)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `pit_amplitude` | Amplitude and time-step mismatch | 幅值与时步不匹配 | `*AMPLITUDE`, `*STEP` | M0044, M0030 |
| `pit_beam_orientation` | Beam orientation error | 梁方向错误 | `*BEAM SECTION` | M0042, M0047 |
| `pit_cable_slack` | Cable compression or slack | 拉索受压或松弛 | `*TRUSS SECTION, NO COMPRESSION` | M0008, M0047, S0444 |
| `pit_cdp_units` | CDP parameter units | CDP 参数单位 | `*CONCRETE DAMAGED PLASTICITY`, `*CONCRETE COMPRESSION HARDENING`, `*CONCRETE TENSION STIFFENING` | M0037, M0038, M0036 |
| `pit_contact` | Contact instability | 接触不稳定 | `*CONTACT PAIR`, `*CONTACT CONTROLS` | M0034, M0047 |
| `pit_contact_overlap` | Initial overclosure | 初始过盈 | `*CONTACT PAIR`, `*CONTACT CONTROLS` | M0034, M0047 |
| `pit_density` | Missing density | 缺少密度 | `*DENSITY` | M0032, M0047 |
| `pit_gravity` | Gravity direction and magnitude | 重力方向与大小 | `*DLOAD, GRAV` | M0031, M0047 |
| `pit_load_path` | Broken load path | 传力路径中断 | `*TIE`, `*COUPLING`, `*SPRING`, `*EQUATION` | M0009, M0033, M0047 |
| `pit_mass_scaling` | Excessive mass scaling | 质量缩放过度 | `*DYNAMIC, EXPLICIT`, `*MASS SCALING` | M0030, M0047 |
| `pit_material_nonlinear` | Unstable material softening | 材料软化不收敛 | `*CONCRETE DAMAGED PLASTICITY`, `*CONCRETE TENSION STIFFENING` | M0037, M0036, S0337 |
| `pit_mesh_convergence` | Single-mesh confidence | 单一网格结论 | `*ELEMENT`, `*OUTPUT` | M0047, M0003 |
| `pit_mesh_hourglass` | Hourglassing | 沙漏模式 | `*SECTION CONTROLS, HOURGLASS=ENHANCED` | M0047, M0003 |
| `pit_missing_bc` | Missing or insufficient supports | 约束不足 | `*BOUNDARY` | M0041, M0047 |
| `pit_modal_bc` | Artificial modal constraints | 模态人为约束 | `*BOUNDARY`, `*FREQUENCY` | M0024, M0041 |
| `pit_nonlinear_geometry` | Missing NLGEOM | 缺少几何非线性 | `*STEP, NLGEOM=YES` | M0012, M0047, S1066 |
| `pit_output_missing` | Missing output request | 输出请求缺失 | `*OUTPUT`, `*NODE OUTPUT`, `*ELEMENT OUTPUT` | M0018, M0047 |
| `pit_overconstraint` | Overconstraint | 过约束 | `*TIE`, `*COUPLING`, `*EQUATION`, `*MPC` | M0009, M0033, M0025, M0021 |
| `pit_prestress` | Prestress sign and loss | 预应力符号与损失 | `*INITIAL CONDITIONS, TYPE=STRESS`, `*TEMPERATURE`, `*EXPANSION` | M0023, M0010, S1004, S0444 |
| `pit_rebar_embed` | Embedded rebar coverage | 嵌入钢筋覆盖不足 | `*EMBEDDED REGION` | M0026, M0047 |
| `pit_rigid_modes` | Spurious rigid-body modes | 虚假刚体模态 | `*FREQUENCY`, `*BOUNDARY` | M0024, M0041 |
| `pit_section_assignment` | Unassigned or wrong section | 截面未分配或分配错误 | `*ELSET`, `*SHELL SECTION`, `*SOLID SECTION`, `*BEAM SECTION` | M0027, M0016, M0015 |
| `pit_section_offset` | Section offset error | 截面偏心错误 | `*SHELL SECTION`, `*BEAM SECTION` | M0016, M0042 |
| `pit_shell_normal` | Inconsistent shell normals | 壳法向不一致 | `*SHELL SECTION`, `*DLOAD, P`, `*SURFACE` | M0016, M0031, M0011 |
| `pit_shell_thickness` | Shell thickness vs geometry | 壳厚与几何不一致 | `*SHELL SECTION` | M0016, M0047, S1004 |
| `pit_solver_version` | Solver-version syntax drift | 求解器版本语法差异 |  | M0001, M0047 |
| `pit_spring_stiffness` | Uncalibrated spring stiffness | 弹簧刚度未标定 | `*SPRING` | M0014, M0047, S1099, S0750 |
| `pit_step_order` | Wrong step sequence | 分析步顺序错误 | `*STEP`, `*STATIC`, `*DYNAMIC` | M0012, M0013 |
| `pit_thermal` | Thermal expansion reference | 热膨胀参考温度 | `*EXPANSION`, `*INITIAL CONDITIONS, TYPE=TEMPERATURE`, `*TEMPERATURE` | M0010, M0023 |
| `pit_thermal_field` | Wrong thermal boundary | 热边界错误 | `*HEAT TRANSFER`, `*FILM`, `*DFLUX` | M0047, S0375, S0444 |
| `pit_tie_master` | Wrong tie master/slave | 绑定主从面错误 | `*TIE`, `*SURFACE` | M0009, M0011 |
| `pit_unconnected` | Unconnected nodes or parts | 节点或部件未连接 | `*NODE`, `*ELEMENT`, `*NSET` | M0020, M0028, M0047 |
| `pit_units` | Mixed unit systems | 单位制混用 |  | M0001, M0007 |
| `pit_vehicle_load` | Static vehicle approximation | 车辆荷载静力近似 | `*CLOAD`, `*AMPLITUDE`, `VDLOAD` | M0044, S0606, S0735 |
| `pit_zero_length_spring` | Zero-length spring | 零长度弹簧 | `*ELEMENT, TYPE=SPRINGA`, `*SPRING` | M0014, M0028 |

## section (12)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `sec_beam_box` | Box beam section | 箱形梁截面 | `*BEAM SECTION, SECTION=BOX` | M0042, M0047 |
| `sec_beam_general` | General beam section | 通用梁截面 | `*BEAM GENERAL SECTION` | M0043, M0047, S0781 |
| `sec_beam_i` | I-beam section | 工字梁截面 | `*BEAM SECTION, SECTION=I` | M0042, M0047, S1140 |
| `sec_beam_rect` | Rectangular beam section | 矩形梁截面 | `*BEAM SECTION, SECTION=RECT` | M0042, M0047 |
| `sec_cohesive` | Cohesive section | 内聚力截面 | `*COHESIVE SECTION`, `*ELASTIC, TYPE=TRACTION` | M0047, S0537 |
| `sec_connector` | Connector section | 连接器截面 | `*CONNECTOR SECTION`, `*CONNECTOR BEHAVIOR` | M0035, M0047 |
| `sec_rebar_layer` | Rebar layer | 钢筋层 | `*REBAR LAYER` | M0016, M0047 |
| `sec_shell` | Homogeneous shell section | 均质壳截面 | `*SHELL SECTION` | M0016, M0047, S1004 |
| `sec_shell_composite` | Composite shell section | 组合壳截面 | `*SHELL SECTION, COMPOSITE` | M0016, M0047, S0670, S0537 |
| `sec_solid` | Solid section | 实体截面 | `*SOLID SECTION` | M0015, M0047 |
| `sec_spring` | Spring stiffness | 弹簧刚度 | `*SPRING` | M0014, M0047 |
| `sec_truss` | Truss section | 桁架截面 | `*TRUSS SECTION, NO COMPRESSION` | M0008, M0047, S0444 |

## workflow (11)

| ID | English | 中文 | Abaqus keywords | Key sources |
|---|---|---|---|---|
| `wf_analysis` | Step sequence and solver choice | 分析步序列与求解器选择 | `*STEP`, `*STATIC`, `*DYNAMIC`, `*FREQUENCY` | M0012, M0013, M0030, M0024 |
| `wf_archetype` | Archetype selection | 桥型原型选择 |  | M0047, M0045 |
| `wf_assembly` | Assembly and load path | 装配与传力路径 | `*TIE`, `*COUPLING`, `*EQUATION`, `*SPRING` | M0047, M0009, M0033, M0025 |
| `wf_document` | Model card and provenance | 模型卡与溯源 |  | M0001, M0002 |
| `wf_geometry` | Coordinate system and stationing | 坐标系与桩号 | `*NODE`, `*NSET`, `*ELSET` | M0002, M0020 |
| `wf_intake` | Brief intake and unknowns | 任务解析与未知量清单 | `*NODE`, `*ELEMENT` | M0001, M0002 |
| `wf_material` | Material model selection | 材料模型选择 | `*MATERIAL`, `*ELASTIC`, `*PLASTIC` | M0022, M0029, M0037, S0337 |
| `wf_mesh` | Mesh design and convergence | 网格设计与收敛 | `*SECTION CONTROLS` | M0047, M0002 |
| `wf_section` | Section-property derivation | 截面特性推导 | `*BEAM SECTION`, `*SHELL SECTION`, `*SOLID SECTION` | M0042, M0016, S1004, S0690 |
| `wf_units` | Consistent unit system | 一致单位制 | `*DENSITY`, `*ELASTIC`, `*DLOAD` | M0001, M0007 |
| `wf_verify` | Verification and realism audit | 验证与真实性审计 | `*OUTPUT`, `*NODE OUTPUT`, `*ELEMENT OUTPUT` | M0003, M0046, M0018 |
