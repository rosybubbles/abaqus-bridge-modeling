# 16 — Rule index

Auto-generated from `data/rules.json`. Severity: critical, high, medium.

| ID | Category | Severity | Rule | 规则 | Check |
|---|---|---|---|---|---|
| `R001` | units | critical | Declare one unit system | 声明唯一单位制 | `unit_manifest` |
| `R002` | units | critical | Check modulus and stress exponents | 检查模量与应力量级 | `modulus_scale` |
| `R003` | units | critical | Check density and gravity together | 联合检查密度与重力 | `mass_gravity_scale` |
| `R004` | intake | critical | Do not invent missing dimensions | 不得臆造缺失尺寸 | `assumption_trace` |
| `R005` | intake | high | Name the analysis objective | 明确分析目标 | `objective_declared` |
| `R006` | intake | high | Record the bridge archetype | 记录桥型原型 | `archetype_declared` |
| `R007` | geometry | high | Use one station table | 使用统一桩号表 | `station_consistency` |
| `R008` | geometry | high | Set a right-handed global system | 建立右手全局坐标系 | `axis_consistency` |
| `R009` | idealization | critical | Match element family to mechanism | 按受力机理选择单元族 | `element_family_check` |
| `R010` | element | high | Avoid C3D4 for bending | 受弯问题避免 C3D4 | `tet4_bending` |
| `R011` | element | high | Use at least 3-4 solid layers through bending depth | 弯曲厚度方向至少 3~4 层实体单元 | `through_thickness` |
| `R012` | element | high | Check shell normals | 检查壳法向 | `shell_normal` |
| `R013` | element | high | Use B31 orientation explicitly | 显式定义 B31 方向 | `beam_orientation` |
| `R014` | section | critical | Assign every element a section | 每个单元必须分配截面 | `section_coverage` |
| `R015` | section | high | Derive equivalent sections from geometry | 由真实几何推导等效截面 | `section_derivation` |
| `R016` | section | high | Keep true shell thickness | 保持真实壳厚 | `shell_thickness` |
| `R017` | section | high | Use tension-only truss sections for cables | 拉索采用只受拉桁架截面 | `cable_tension` |
| `R018` | section | medium | Check section offsets | 检查截面偏心 | `section_offset` |
| `R019` | material | high | Select material model by mechanism | 按机理选择材料模型 | `material_model_check` |
| `R020` | material | critical | Check CDP stress units and strain definition | 检查 CDP 应力单位与应变定义 | `cdp_table_units` |
| `R021` | material | high | Include density where mass matters | 质量相关分析必须包含密度 | `density_coverage` |
| `R022` | material | high | Do not use engineering stress directly | 不得直接使用工程应力 | `plastic_conversion` |
| `R023` | material | high | Calibrate UHPC and FRP separately | 分别标定 UHPC 与 FRP | `special_material_calibration` |
| `R024` | material | medium | Match thermal expansion reference | 匹配热膨胀参考温度 | `thermal_reference` |
| `R025` | material | medium | Use objective softening for concrete | 混凝土软化需网格客观 | `softening_objectivity` |
| `R026` | constraint | critical | Provide a stable load path to ground | 提供稳定传力路径至地面 | `support_stability` |
| `R027` | constraint | critical | Do not share deck and pier nodes at bearings | 支座处不得共享主梁与桥墩节点 | `bearing_node_sharing` |
| `R028` | constraint | critical | Offset pier top by bearing height | 墩顶按支座高度偏移 | `spring_length` |
| `R029` | constraint | high | Model bearing releases explicitly | 显式模拟支座释放 | `bearing_release_check` |
| `R030` | constraint | high | Do not overconstrain an interface | 界面不得过约束 | `overconstraint_check` |
| `R031` | constraint | high | Choose tie master and slave correctly | 正确选择绑定主从面 | `tie_master_slave` |
| `R032` | constraint | high | Calibrate bearing stiffness | 标定支座刚度 | `bearing_stiffness_source` |
| `R033` | constraint | high | Use tension-only behavior for cables | 拉索采用只受拉行为 | `cable_slack` |
| `R034` | constraint | high | Keep prestress self-equilibrated | 预应力应自平衡 | `prestress_equilibrium` |
| `R035` | constraint | high | Model soil springs from calibrated curves | 土弹簧按标定曲线建模 | `soil_spring_calibration` |
| `R036` | constraint | medium | Use symmetry only when valid | 仅在有效时使用对称 | `symmetry_validity` |
| `R037` | constraint | medium | Define connector axes and components | 定义连接器方向与分量 | `connector_components` |
| `R038` | mesh | high | Use at least three mesh densities | 至少比较三种网格密度 | `mesh_convergence` |
| `R039` | mesh | high | Resolve the web and slab | 解析腹板与桥面板 | `shell_mesh_density` |
| `R040` | mesh | high | Control hourglassing | 控制沙漏 | `hourglass_energy` |
| `R041` | mesh | medium | Avoid orphan nodes | 避免孤立节点 | `orphan_nodes` |
| `R042` | mesh | medium | Use transitions deliberately | 谨慎设置网格过渡 | `mesh_transition` |
| `R043` | mesh | medium | Check element quality | 检查单元质量 | `element_quality` |
| `R044` | mesh | medium | Mesh reinforcement host adequately | 钢筋宿主网格足够 | `embed_coverage` |
| `R045` | mesh | medium | Use beam mesh nodes at supports and loads | 梁网格在支承与荷载处设节点 | `beam_mesh_nodes` |
| `R046` | analysis | critical | Use a stable step sequence | 采用稳定分析步序列 | `step_sequence` |
| `R047` | analysis | high | Enable NLGEOM for large-displacement bridges | 大位移桥梁启用 NLGEOM | `nlgeom` |
| `R048` | analysis | high | Check gravity direction and magnitude | 检查重力方向与大小 | `gravity_check` |
| `R049` | analysis | high | Do not apply uniform seismic acceleration | 不得施加整体均匀地震加速度 | `seismic_input` |
| `R050` | analysis | high | Check moving-load representation | 检查移动荷载表示 | `moving_load_check` |
| `R051` | analysis | high | Match time step to loading | 时步与荷载变化匹配 | `time_step_resolution` |
| `R052` | analysis | high | Use explicit dynamics only where appropriate | 仅在适用时使用显式动力 | `explicit_energy` |
| `R053` | analysis | high | Check modal supports and density | 检查模态支承与密度 | `modal_sanity` |
| `R054` | analysis | high | Interpret buckling eigenvalues as load factors | 屈曲特征值应解释为荷载因子 | `buckle_interpretation` |
| `R055` | analysis | high | Check energy balance in explicit dynamics | 检查显式动力能量平衡 | `energy_balance` |
| `R056` | analysis | medium | Use heat-transfer boundary conditions deliberately | 谨慎设置热边界 | `thermal_boundary` |
| `R057` | analysis | medium | Use construction stages when sequence matters | 施工顺序重要时采用阶段分析 | `construction_stages` |
| `R058` | output | high | Request output before running | 运行前请求输出 | `output_request` |
| `R059` | output | high | Close the equilibrium check | 闭合平衡检查 | `reaction_equilibrium` |
| `R060` | output | high | Distinguish stress points and averaging | 区分应力点与平均 | `stress_postprocessing` |
| `R061` | output | high | Do not equate damage with crack width | 不得将损伤变量等同于裂缝宽度 | `damage_interpretation` |
| `R062` | output | high | Record ODB extraction metadata | 记录 ODB 提取元数据 | `odb_traceability` |
| `R063` | output | high | Run the linter before delivery | 交付前运行检查器 | `lint_clean` |
| `R064` | output | high | Run the realism audit | 运行真实性审计 | `realism_audit` |
| `R065` | output | critical | Disclose unverified items | 披露未验证事项 | `verification_disclosure` |
| `R066` | output | medium | Cite source IDs in the model card | 模型卡引用来源编号 | `citation_trace` |
| `R067` | output | medium | State idealization limits | 说明理想化局限 | `limitation_statement` |
| `R068` | output | medium | Document unit conversion | 记录单位换算 | `unit_conversion` |
| `R069` | geometry | medium | Check symmetry before using half model | 半模型前检查对称 | `half_model_validity` |
| `R070` | analysis | medium | Check spring and connector stiffness units | 检查弹簧与连接器刚度单位 | `spring_units` |
