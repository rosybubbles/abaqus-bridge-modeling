# 12 — Bilingual glossary (English / 中文)

| English | 中文 | Note |
|---|---|---|
| ABAQUS/Standard | ABAQUS/Standard | implicit solver, static/modal/thermal |
| ABAQUS/Explicit | ABAQUS/Explicit | explicit solver, impact/blast/contact |
| Analysis step | 分析步 | `*STEP` … `*END STEP` |
| Arc-length method | 弧长法 | `*STATIC, RIKS` |
| Bearing | 支座 | fixed/expansion/elastomeric/isolation |
| Beam element | 梁单元 | B31/B32 |
| Beam grillage | 梁格模型 | longitudinal + transverse beam grid |
| Boundary condition | 边界条件 | `*BOUNDARY` |
| Box girder | 箱梁 | single-cell/multi-cell |
| Cable-stayed bridge | 斜拉桥 | deck–pylon–stay cables |
| Cable tension | 索力 | positive in tension |
| Cast-in-place | 现浇 | construction stage |
| Cohesive element | 内聚力单元 | COH3D8, traction–separation |
| Composite bridge | 组合桥梁 | steel–concrete composite |
| Concrete damaged plasticity | 混凝土损伤塑性 | CDP |
| Concrete compression hardening | 混凝土压缩硬化 | CDP table |
| Concrete tension stiffening | 混凝土拉伸软化 | CDP table |
| Constraint | 约束 | tie/coupling/rigid/MPC/equation |
| Contact pair | 接触对 | `*CONTACT PAIR` |
| Continuum shell | 连续壳 | SC8R |
| Coupling | 耦合 | kinematic/distributing |
| Creep | 徐变 | time-dependent deformation |
| Critical buckling load | 屈曲临界荷载 | eigenvalue × reference load |
| Damage variable | 损伤变量 | SDEG/DAMAGET/DAMAGEC |
| Damping | 阻尼 | modal/dynamic |
| Deck | 桥面/主梁 | deck system |
| Diaphragm | 横隔板 | support/load point |
| Displacement | 位移 | `U` |
| Dynamic explicit | 显式动力 | `*DYNAMIC, EXPLICIT` |
| Dynamic implicit | 隐式动力 | `*DYNAMIC` |
| Eigenvalue | 特征值 | frequency/buckling |
| Elastic modulus | 弹性模量 | E |
| Embedded region | 嵌入区域 | rebar/tendon |
| End anchorage | 端部锚固 | tendon/rebar |
| Equation constraint | 方程约束 | `*EQUATION` |
| Expansion joint | 伸缩缝 | bridge deck joint |
| Explicit time integration | 显式时间积分 | stable time increment |
| Finite element model | 有限元模型 | FEM |
| Fixed bearing | 固定支座 | restrains x,y; no moment |
| Expansion bearing | 活动支座 | restrains y; allows x |
| Foundation | 基础 | pile/cap/soil |
| Frequency analysis | 频率分析 | `*FREQUENCY` |
| Friction | 摩擦 | contact |
| Geometric nonlinearity | 几何非线性 | `NLGEOM=YES` |
| Gravity load | 重力荷载 | `*DLOAD, GRAV` |
| Hanger | 吊杆/吊索 | suspension/arch |
| Heat transfer | 热传导 | `*HEAT TRANSFER` |
| Hourglass control | 沙漏控制 | reduced integration |
| Implicit time integration | 隐式时间积分 | `*DYNAMIC` |
| Initial stress | 初始应力 | prestress |
| Integration point | 积分点 | output location |
| Interface slip | 界面滑移 | composite/contact |
| Isolation bearing | 隔震支座 | nonlinear connector |
| Lamina | 单层板 | FRP |
| Load amplitude | 荷载幅值 | `*AMPLITUDE` |
| Mass scaling | 质量缩放 | explicit |
| Mesh convergence | 网格收敛 | 3 densities |
| Modal analysis | 模态分析 | `*FREQUENCY` |
| Modal dynamic | 模态动力 | `*MODAL DYNAMIC` |
| Mohr–Coulomb | 摩尔-库仑 | soil/rock |
| Moving load | 移动荷载 | influence line/VBI |
| Multi-point constraint | 多点约束 | `*MPC` |
| Natural frequency | 自振频率 | Hz |
| Newton–Raphson | 牛顿-拉夫逊 | implicit iteration |
| Node set | 节点集 | `*NSET` |
| Element set | 单元集 | `*ELSET` |
| Non-conforming mesh | 非协调网格 | tie/transition |
| Normal direction | 法向 | shell/contact |
| Orientation | 方向/局部轴 | beam/shell/material |
| Pile cap | 承台 | pile group cap |
| Pile foundation | 桩基础 | pile/soil |
| Plastic hinge | 塑性铰 | seismic |
| Plastic strain | 塑性应变 | PE/PEEQ |
| Prestress | 预应力 | tendon/cable |
| Prestressed concrete | 预应力混凝土 | PC |
| Pressure load | 压力荷载 | `*DLOAD, P` |
| Pylon | 桥塔 | cable-stayed |
| Reaction force | 支反力 | RF |
| Reinforcement | 钢筋 | rebar |
| Restart | 重启分析 | `*RESTART` |
| Riks analysis | Riks 分析 | arc-length |
| Rigid body | 刚体 | `*RIGID BODY` |
| Section | 截面 | beam/shell/solid/truss |
| Section offset | 截面偏心 | reference surface |
| Seismic excitation | 地震激励 | base motion |
| Shell element | 壳单元 | S4R/S8R |
| Simply supported | 简支 | pin/roller |
| Solid element | 实体单元 | C3D8R/C3D8I/C3D20R |
| Span | 跨径 | span length |
| Spring element | 弹簧单元 | SPRINGA |
| Staged construction | 分期施工 | construction stages |
| Static analysis | 静力分析 | `*STATIC` |
| Steel plasticity | 钢材塑性 | `*PLASTIC` |
| Stiffness degradation | 刚度退化 | SDEG |
| Strain rate | 应变率 | impact/blast |
| Stress concentration | 应力集中 | local detail |
| Submodel | 子模型 | global-local |
| Substructure | 子结构 | `*SUBSTRUCTURE` |
| Support | 支承 | boundary/bearing |
| Surface | 面 | `*SURFACE` |
| Suspension bridge | 悬索桥 | main cable/hanger/tower |
| Symmetry | 对称 | half model |
| Temperature gradient | 温度梯度 | thermal |
| Tendon | 预应力筋 | post-tensioned |
| Thermal expansion | 热膨胀 | `*EXPANSION` |
| Tie constraint | 绑定约束 | `*TIE` |
| Time step | 时间步 | dynamic |
| Torsion constant | 扭转常数 | J |
| Truss element | 桁架单元 | T3D2 |
| Truss bridge | 桁架桥 | chords/diagonals |
| UHPC | 超高性能混凝土 | ultra-high-performance concrete |
| Unit system | 单位制 | consistent units |
| User element | 用户单元 | UEL |
| User material | 用户材料 | UMAT/VUMAT |
| Vehicle–bridge interaction | 车桥耦合 | VBI |
| Vertical stiffness | 竖向刚度 | bearing/spring |
| Viscosity | 粘性系数 | CDP regularization |
| Warping | 翘曲 | thin-walled beam |
| Yield strength | 屈服强度 | steel |
| Zero-length spring | 零长度弹簧 | invalid SPRINGA |
| 3D stress | 三维应力 | solid element |
