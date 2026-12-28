# 高级使用说明

本说明覆盖任务书规范、生成器、检查工具、3D 知识图谱与扩展方式。快速开始见 `README.zh-CN.md`。

![系统架构](images/architecture.png)

## 1. 安装与目录

仓库是自包含的技能包。核心工具只使用 Python 标准库。

```bash
git clone <your-repository-url> abaqus-bridge-modeling
cd abaqus-bridge-modeling
python -m unittest discover -s tests -v
```

可选依赖：

- `pypdf`：仅用于从开放获取 PDF 重建 `data/evidence/snippets.jsonl`。
- 内置静态服务器 `scripts/serve_atlas.py`，无额外依赖。
- Abaqus 2023/2024 或其他目标版本：用于试算生成的输入文件。

包分为四层：

| 层级 | 文件 | 作用 |
|---|---|---|
| 来源层 | `data/sources.json`、`data/evidence/` | 1,265 项资料与 120 条摘录 |
| 知识层 | `data/concepts.json`、`rules.json`、`archetypes.json`、`graph.json` | 双语知识与 3D 图谱 |
| 行动层 | `scripts/` | 检索、生成、检查、审计 |
| 展示层 | `web/`、`docs/`、`references/` | 3D 图谱与文档 |

## 2. 建模流程

![工作流程](images/workflow.png)

技能遵循八步：

1. **任务解析**——提取几何、材料、支承、荷载、目标、单位与图纸来源。
2. **桥型原型**——选择最接近的桥型与理想化层级。
3. **单位与坐标**——固定一套单位制与右手全局坐标系。
4. **传力路径**——主梁→支座→墩帽→桥墩→基础；确定释放与固定。
5. **截面与材料**——推导截面特性、选择材料模型、记录参数。
6. **网格**——解析梯度；检查厚度方向与腹板分辨率。
7. **分析步与荷载**——重力、预应力、活载、模态/动力；按需启用 NLGEOM。
8. **验证与交付**——检查器、审计、Abaqus 试算、支反力/模态/能量检查、模型卡。

完整流程、拒绝条件与输出契约见 `references/00_workflow_and_contract.md`。

## 3. 任务书规范

生成器读取 JSON 任务书。完整 schema 为 `templates/bridge_spec.schema.json`；空白示例为 `templates/spec_template.json`。

### 3.1 project 块

```json
"project": {
  "name": "2×30 m 连续混凝土梁桥",
  "description": "图纸 S-01 版次 B；12 m 桥宽；4 片主梁；8 m 桥墩。"
}
```

`name` 用于默认输出文件名与模型卡标题。`description` 应写明图纸或文字来源与版次。

### 3.2 bridge 块

通用字段：

| 字段 | 单位 | 适用 | 含义 |
|---|---|---|---|
| `type` | — | 全部 | `girder`、`box_girder`、`cable_stayed`、`suspension`、`arch`、`truss`、`pier_foundation` |
| `spans_m` | m | 全部 | 跨径；斜拉桥/悬索桥要求三跨；拱桥/桁架桥一跨 |
| `continuity` | — | 梁桥/箱梁 | `continuous`（默认）或 `simple`（仅单跨） |
| `deck_width_m` | m | 梁/箱/斜拉/悬索/拱/桁 | 桥面总宽 |
| `deck_depth_m` | m | 梁/斜拉/悬索/拱 | 主梁或边梁高度 |
| `deck_edge_width_m` | m | 斜拉/悬索/拱/桁 | 边梁宽度 |
| `girder_count` | — | 梁桥 | 纵向主梁线数 |
| `girder_width_m` | m | 梁桥 | 等效主梁宽度 |
| `transverse_beam_width_m` / `_depth_m` | m | 梁/斜拉/悬索/拱/桁 | 横梁尺寸 |
| `transverse_spacing_m` | m | 梁/斜拉 | 横梁间距 |
| `pier_height_m` | m | 梁/箱/斜拉/悬索/墩 | 支座座面以下的桥墩/桥塔高度 |
| `pier_width_m` / `pier_depth_m` | m | 梁/箱/墩 | 桥墩截面 |
| `pier_cap_depth_m` / `pier_cap_width_m` | m | 梁/箱 | 墩帽截面 |
| `bearing_height_m` | m | 梁/箱/斜拉/悬索/拱 | 主梁与墩顶之间的支座高度 |
| `bearing_vertical_stiffness_N_per_m` | N/m | 梁/箱/斜拉/悬索/拱 | 竖向弹簧刚度 |
| `elements_per_span` | — | 全部 | 每跨单元数（不同类型有最小值） |
| `material_type` | — | 全部 | `concrete` 或 `steel` |
| `material_name` | — | 全部 | Abaqus 材料名 |
| `E_Pa`、`nu`、`density_kg_m3`、`alpha_per_K`、`zero_temperature_K` | SI | 全部 | 结构材料 |
| `material_model` | — | 梁/箱 | `elastic` 或 `cdp`（仅混凝土） |
| `fc_Pa`、`ft_Pa` | Pa | CDP | 初始 CDP 表的抗压/抗拉强度 |
| `live_load_total_N` | N | 梁/箱/斜拉/悬索/拱/桁 | 最长跨跨中活载总量 |

箱梁字段：

| 字段 | 含义 |
|---|---|
| `bottom_width_m` | 底板宽度 |
| `girder_depth_m` | 箱梁高度 |
| `top_thickness_m`、`bottom_thickness_m`、`web_thickness_m` | 顶板/底板/腹板厚度 |
| `cantilever_thickness_m` | 悬臂板厚度 |
| `diaphragm_thickness_m` | 横隔板壳厚 |

斜拉桥字段：

| 字段 | 含义 |
|---|---|
| `pylon_height_above_deck_m` | 桥塔高出桥面 |
| `pylon_leg_offset_m` | 塔腿相对桥面边缘的外移 |
| `pylon_width_m`、`pylon_depth_m` | 塔腿截面 |
| `cables_per_side_per_pylon` | 每座塔每侧拉索锚点数 |
| `cable_area_m2`、`cable_E_Pa`、`cable_density_kg_m3`、`cable_alpha_per_K` | 斜拉索属性 |

悬索桥字段：

| 字段 | 含义 |
|---|---|
| `tower_height_above_deck_m` | 塔顶高出桥面 |
| `tower_leg_offset_m`、`tower_width_m`、`tower_depth_m` | 桥塔几何 |
| `sag_ratio` | 主跨垂跨比（默认 0.10） |
| `anchor_z_m` | 地锚相对桥面的高程（默认 −1.0 m） |
| `main_cable_area_m2`、`hanger_area_m2` | 主缆/吊索面积 |
| `cable_E_Pa`、`cable_density_kg_m3`、`cable_alpha_per_K` | 索属性 |

拱桥字段：

| 字段 | 含义 |
|---|---|
| `arch_rise_m` | 拱矢高 |
| `arch_clearance_m` | 桥面高出拱顶 |
| `arch_type` | `deck`（拱上立柱）或 `tied`（只受拉吊杆） |
| `arch_rib_offset_m`、`arch_rib_width_m`、`arch_rib_depth_m` | 拱肋几何 |
| `spandrel_column_width_m`、`spandrel_column_depth_m` | 立柱截面 |
| `arch_brace_width_m`、`arch_brace_depth_m` | 横撑截面 |
| `hanger_area_m2` | 系杆拱吊杆面积 |

桁架桥字段：

| 字段 | 含义 |
|---|---|
| `truss_depth_m` | 桁架高度 |
| `panel_length_m` | 目标节间长度；实际 = 跨径 / round(跨径/节间) |
| `truss_member_area_m2`、`brace_area_m2` | 杆件/支撑面积 |
| `deck_depth_m`、`deck_edge_width_m` | 桥面梁截面 |
| `deck_E_Pa`、`deck_density_kg_m3` | 混凝土桥面属性 |

桥墩基础字段：

| 字段 | 含义 |
|---|---|
| `pile_spacing_x_m`、`pile_spacing_y_m` | 2×2 群桩间距 |
| `cap_beam_width_m`、`cap_beam_depth_m` | 承台梁截面 |
| `pile_length_m`、`pile_diameter_m`、`pile_segments` | 桩几何 |
| `soil_lateral_stiffness_N_per_m`、`soil_tip_stiffness_N_per_m` | Winkler 弹簧刚度 |
| `soil_spring_offset_m` | 弹簧固定节点偏移 |
| `vertical_load_N`、`lateral_load_N` | 墩顶使用荷载 |

### 3.3 analysis 块

```json
"analysis": {
  "types": ["static", "modal"],
  "modal_modes": 10,
  "moving_load": false
}
```

- `static`：生成重力步；若 `live_load_total_N > 0`，增加活载步。
- `modal`：生成频率步；若在静力步之后，使用 `PERTURBATION` 考虑预载状态。
- `moving_load: true`：在最长跨上生成一系列准静态移动节点荷载步。这是影响线近似，不是动态车桥耦合。

### 3.4 未知量

不要为了“让生成器跑通”而用默认值填充未知几何。若可以接受默认值，可省略该字段并让生成器使用文档默认值；否则在模型卡中列出缺失值。生成器会在模型卡中写入桥型元数据的“未知量”章节，项目特定未知量需手工补充。

## 4. 生成器细节

### 4.1 梁桥梁格

`generate_girder` 生成：

- 纵向 B31 主梁，位置 `y_j = -B/2 + (j+0.5)B/n`；
- 支座、跨中与每 `transverse_spacing_m` 处的横向 B31 梁；
- 桥台固定节点与中间墩帽/墩柱；
- 每条主梁线的竖向 SPRINGA 支座；
- 横向 DOF 2 方程；纵向仅左桥台固定；
- 主梁、横梁、墩帽、墩柱重力；
- 最长跨跨中活载节点块；
- 可选准静态移动荷载步；
- 模态提取。

示例结果（`girder_2x30`）：130 节点、168 单元（156 B31 + 12 SPRINGA）、4 个截面、12 个支座弹簧、总质量 940,087.5 kg，审计通过。

### 4.2 箱梁壳模型

`generate_box_girder` 每个桩号生成 6 条壳带：

- 左悬臂、顶板中段、右悬臂；
- 底板；
- 左、右腹板。

法向朝外：顶板 +Z、底板 −Z、左腹板 −Y、右腹板 +Y。支座处设置单块壳横隔板。支座为腹板线下的弹簧；下方为墩帽/墩柱。`material_model: "cdp"` 时生成 CDP 材料表。

示例结果（`box_girder_40`）：82 节点、78 单元（74 S4R + 4 SPRINGA）、质量 617,500 kg，审计通过。

### 4.3 斜拉桥

`generate_cable_stayed` 生成：

- 三跨边梁式桥面梁格；
- 桥面外侧两座塔架，含支座标高处与塔顶横梁；
- 从塔顶横梁到桥面边梁锚点的扇形/半扇形斜拉索；
- 只受拉 `*TRUSS SECTION, NO COMPRESSION`；
- 桥台与塔处横梁的竖向支座弹簧；
- 横向方程；左桥台纵向固定；
- 静力 `NLGEOM=YES`、活载、模态。

默认没有初始索力；重力平衡使拉索受拉。服役状态张拉、施工阶段与索力损失必须在设计使用前标定。

示例结果（`cable_stayed_100-300-100`）：154 节点、247 单元（199 B31 + 40 T3D2 + 8 SPRINGA）、40 根斜拉索、质量 10,082,738.6 kg，审计通过。

### 4.4 悬索桥

`generate_suspension` 生成：

- 三跨边梁式桥面梁格；
- 桥面外侧两座桥塔，含横梁；
- 只受拉 T3D2 主缆，主跨抛物线、边跨直线；
- 主缆高于桥面处设置吊索；
- 桥面端部固定地锚节点；
- 塔与桥台处支座弹簧；
- 静力 `NLGEOM=YES`、活载、模态。

示例结果（`suspension_200-800-200`）：172 节点、279 单元、质量 27,820,592.3 kg，审计通过。

### 4.5 拱桥

`generate_arch` 生成：

- 抛物线拱肋与横撑；
- 拱上桥面梁格；
- 拱上立柱（`arch_type: "deck"`）或只受拉吊杆（`arch_type: "tied"`）；
- 固定拱脚与桥面端部支座弹簧；
- 静力 `NLGEOM=YES`、活载、模态。

示例结果（`arch_120`）：72 节点、120 单元、质量 1,656,169.9 kg，审计通过。

### 4.6 桁架桥

`generate_truss` 生成：

- 两片桁架，含上下弦、竖杆、斜杆；
- 上下横向支撑；
- 桥面中心梁与横梁；
- 左端下弦铰支、右端滚动；
- 静力重力、活载、模态。

示例结果（`truss_100`）：55 节点、176 单元（144 T3D2 + 32 B31）、质量 534,791.8 kg，审计通过。

### 4.7 桥墩基础

`generate_pier_foundation` 生成：

- 墩柱、2×2 承台梁格、4 根桩；
- 每个桩节点的 x/y 向土弹簧与桩端竖向弹簧；
- 固定地面节点；
- 静力重力与墩顶竖向/横向使用荷载；模态。

示例结果（`pier_foundation`）：82 节点、85 单元（33 B31 + 52 SPRINGA）、52 个土弹簧、质量 348,500 kg，审计通过。

## 5. 命令参考

### 5.1 `search_corpus.py`

```bash
python scripts/search_corpus.py "<查询>" [--mode sources|concepts|rules|all] \
  [--top 8] [--language en|zh] [--year-min 2000] [--json]
```

在所选索引上做 BM25。`--mode all` 合并资料、概念、规则并按分数排序。中文按字符切分，英文按词切分。

### 5.2 `generate_model.py`

```bash
python scripts/generate_model.py spec.json --out-dir out --name model [--no-audit]
```

写出 `<name>.inp`、`<name>_model_card.md`、`<name>_spec_used.json`、`<name>_source_trace.json`、`<name>_validate.json`、`<name>_audit.json`。默认运行两项检查。

### 5.3 `validate_inp.py`

```bash
python scripts/validate_inp.py model.inp [--json]
```

无错误退出 0，否则 1。警告不导致失败。JSON 报告包含 `errors`、`warnings`、`info`、`stats`、`units`、`ok`。

### 5.4 `audit_realism.py`

```bash
python scripts/audit_realism.py model.inp spec.json [--json] [--out audit.json]
```

`pass` 或 `warn` 退出 0，`fail` 退出 1。报告包含 `status`、`errors`、`warnings`、`info`、`metrics`、`checks`。

### 5.5 知识与文档脚本

```bash
python scripts/collect_sources.py        # OpenAlex 元数据
python scripts/enrich_sources.py         # 手册 + GitHub
python scripts/normalize_sources.py      # 编号、去重、清理
python scripts/extract_evidence.py       # 开放论文摘录（需 pypdf）
python scripts/build_knowledge_base.py   # 概念/规则/桥型/图谱
python scripts/render_reference_index.py # Markdown 索引
python scripts/render_diagrams.py        # docs/images/*.png
```

## 6. 检查与审计结果解读

![验证流程](images/validation.png)

### 6.1 检查器代码

常见错误：

| 代码 | 含义 | 修复 |
|---|---|---|
| `E_NODE_DATA` | `*NODE` 行格式错误 | id, x, y, z |
| `E_DUP_NODE` / `E_DUP_ELEMENT` | 编号重复 | 重新编号 |
| `E_CONNECTIVITY` | 单元节点数不符 | 检查单元类型/连接 |
| `E_SECTION_SET` / `E_SECTION_MAT` | 集合/材料缺失 | 定义或修正名称 |
| `E_BEAM_DIMS` / `E_BEAM_ORI` | 梁尺寸/方向无效 | 正尺寸、非零方向 |
| `E_NO_SECTION` | 单元未分配截面 | 分配截面 |
| `E_GRAV_DENSITY` | 重力作用在无密度材料上 | 增加 `*DENSITY` |
| `E_ZERO_SPRING` | 零长度 SPRINGA | 错开节点 |
| `E_UNIT_E` | 声明 SI 但 E 过小 | 检查 Pa/MPa |
| `E_BOUNDARY_NODE` / `E_CLOAD_NODE` | 节点/集合缺失 | 修正引用 |
| `E_EQUATION_NODE` / `E_EQUATION_DOF` | 方程错误 | 检查节点、DOF 1–6 |

常见警告：

- `W_ORPHAN_NODE`——节点未被单元/边界/荷载/方程使用；
- `W_DUP_COORD`——坐标重复；检查是否有意；
- `W_FREE_COMPONENT`——组件无边界支承；
- `W_EQUATION_DUP`——同一节点/DOF 出现在多个方程项中；
- `W_MULTI_SECTION`——单元被分配多个截面；
- `W_UNKNOWN_KEYWORD`——关键字不在检查器已知集合中；需人工核对。

### 6.2 审计代码

| 代码 | 含义 |
|---|---|
| `A_MISSING_DENSITY` | 单元材料缺少密度 |
| `A_GRAVITY_OMIT` | 已分配截面的单元未进入重力集 |
| `A_GRAVITY_DIR` | 重力不向下 |
| `A_LIVE_SUM` | 活载总和与任务书不符 |
| `A_BEARING_COUNT` | 支座弹簧数量不符 |
| `A_CABLE_COUNT` / `A_CABLE_COMPRESSION` | 索数量或只受拉标志问题 |
| `A_SHELL_NORMAL` | 顶/底板壳法向不一致 |
| `A_SPAN_DEPTH`、`A_GIRDER_SPACING`、`A_PYLON_RATIO`、`A_TOWER_RATIO`、`A_SAG_RATIO`、`A_ARCH_RISE`、`A_TRUSS_DEPTH` | 比例警告 |
| `A_TRUSS_SUPPORT` | 支承数量不符 |
| `A_PILE_COUNT` / `A_NO_SOIL_SPRING` | 桩/土弹簧问题 |

审计是筛查工具。质量积分采用简化算法（矩形梁面积、壳面积×厚度、六面体/四面体体积），不能当作工程量清单。

## 7. 3D 知识图谱

![3D 知识图谱](images/atlas-zh.png)

### 7.1 启动

```bash
# 在仓库根目录
python scripts/serve_atlas.py --port 8000
```

打开 `http://127.0.0.1:8000/`（或 `/web/`）。该服务器把两个路径都映射到 `web/`，并从包根目录提供 `/docs/` 与 `/references/`。页面加载 `data/graph.json` 与 `data/archetypes.json`；资料完整摘要在需要时从 `data/sources.json` 加载。

### 7.2 操作

| 操作 | 功能 |
|---|---|
| 拖动 | 旋转 |
| 滚轮/双指 | 缩放 |
| 右键拖动/双指拖动 | 平移 |
| 搜索 | 查找资料、概念、规则、桥型 |
| 图层 | 显示/隐藏资料、概念、规则、桥型 |
| 资料子筛选 | 全部/手册/代码仓库/中文 |
| 全部开启 | 重置图层与资料筛选 |
| 重置视角 | 恢复相机 |
| 自动旋转 | 开关自动旋转 |
| Aa | 显示/隐藏标签 |
| 聚焦 | 缩放到选中节点 |
| 详情/资料库/关于 | 节点详情、资料表、方法说明 |
| EN/中文 | 切换语言 |

### 7.3 URL 状态

选中节点与语言写入 hash：

```text
http://127.0.0.1:8000/#node=archetype_cable_stayed&lang=zh
```

可用于分享特定概念、规则、桥型或资料。

### 7.4 资料库

资料库标签列出全部 1,265 条资料，含标题、作者、年份、期刊/会议、类型与语言。支持文本、语言、类型筛选，每页 25 条。点击行会选中资料并在详情中显示完整摘要。

### 7.5 部署

网站是静态的。`.github/workflows/pages.yml` 发布仓库根目录；根目录 `index.html` 重定向到 `web/`。如果只部署 `web/`，需把 `web/index.html` 与 `web/assets/app.js` 中的 `../docs` 链接改到实际位置。

## 8. 示例：2×30 m 梁桥

任务书：`examples/specs/girder_2x30.json`。

```bash
python scripts/generate_model.py examples/specs/girder_2x30.json \
  --out-dir examples/outputs --name girder_2x30
```

输出摘要：

- 130 节点、168 单元：156 B31 + 12 SPRINGA；
- 单元集：`DECK_LONG`、`DECK_TRANS`、`PIER_CAP`、`PIER_COL`、`BEARING_SPRINGS`；
- 4 个截面：主梁、横梁、墩帽、墩柱；
- 3 个支承 × 4 片主梁 = 12 个支座弹簧；
- 16 个方程：12 个横向 + 4 个左桥台纵向；
- 3 个分析步：`GRAVITY`、`LIVE_LOAD`、`MODAL`；
- 总质量 940,087.5 kg；预期重量 9,222,258.4 N；
- 活载 500,000 N；
- 审计 `pass`，无错误与警告。

模型卡记录了假定：梁格理想化、左支座纵向固定、墩底固定、跨中节点活载块；并声明尚未在 Abaqus 中试算。

## 9. 示例：斜拉桥

任务书：`examples/specs/cable_stayed_100-300-100.json`。

- 154 节点、247 单元：199 B31 + 40 T3D2 + 8 SPRINGA；
- 40 根斜拉索：2 塔 × 2 侧 × 5 根 × 2 索面；
- `*TRUSS SECTION, ELSET=STAY_CABLES, MATERIAL=CABLE_STEEL, NO COMPRESSION`；
- 静力重力 `NLGEOM=YES`；
- 总质量 10,082,738.6 kg；
- 审计 `pass`；索数量与塔高/主跨比（0.20）检查通过。

模型卡列出未知量：索初始张拉力、实际塔腿倾角、施工顺序。桥面为双边梁梁格；局部桥面屈曲需壳子模型。

## 10. 扩展

### 10.1 增加资料

1. 准备含 `id`、`title`、`authors`、`year`、`type`、`language`、`venue`、`doi`、`url`、`abstract`、`source_api` 的记录。
2. 加入 `data/sources.json`（或扩展采集脚本）。
3. 需要时运行 `normalize_sources.py`。
4. 运行 `build_knowledge_base.py` 重建图谱与网站数据。
5. 运行测试。

### 10.2 增加概念或规则

- 概念位于 `scripts/kb_concepts_core.py`、`kb_concepts_materials.py`、`kb_concepts_mesh.py`。
- 规则位于 `scripts/kb_rules.py`。
- 使用双语 `name_en`/`name_zh`、`desc_en`/`desc_zh`；引用来源编号；`related` 必须指向已存在 ID。
- 运行 `build_knowledge_base.py`；测试会检查引用。

### 10.3 增加桥型

1. 在 `scripts/kb_archetypes.py` 增加手册字典（双语名称、理想化、检查项、局限、来源、相关概念、生成器名或 `None`）。
2. 在 `ARCHETYPE_ZH` 增加中文渲染。
3. 如有生成器，实现函数并在 `generate_model.py` 注册。
4. 增加示例任务书并生成输出。
5. 重建图谱并运行测试。

### 10.4 调整图谱布局

布局在 `build_knowledge_base.py`：桥型位于圆环，概念按类型聚类，规则靠近相关概念，资料形成外围光晕。坐标归一化到 150 单位半径。保持坐标有限且在 ±200 内（测试会检查）。

### 10.5 刷新文档图片

1. 本地启动网站。
2. 以 1440×900 截取 `atlas-en.png`、`atlas-zh.png`、`inspector-en.png`、`inspector-zh.png`、`library-en.png`、`about-zh.png`。
3. 运行 `python scripts/render_diagrams.py` 生成架构、流程、验证、桥型图。
4. 语料变化时更新 README/文档中的数量。

## 11. 故障排查

| 问题 | 原因 | 修复 |
|---|---|---|
| `ModuleNotFoundError` | 工作目录不对 | 从仓库根目录运行，或把 `scripts` 加入 `PYTHONPATH` |
| `FileNotFoundError` 找不到 `data/graph.json` | 静态服务器目录不对 | 服务 `web/`；图谱在 `web/data/` |
| 网站一直加载 | JSON 被阻止或缺失 | 使用 HTTP 服务；查看浏览器控制台/网络 |
| 检查器报 `E_UNIT_E` | 声明 SI 但 E 用 MPa | 转换为 Pa 或修改单位注释/单位制 |
| 检查器报 `E_NO_SECTION` | 单元集未分配截面 | 为每个单元增加截面/弹簧/连接器 |
| 检查器报 `E_GRAV_DENSITY` | 重力集含无密度材料 | 增加 `*DENSITY` 或移出重力集 |
| 审计报 `A_GRAVITY_OMIT` | 结构集未进入重力 | 把集合加入 `*DLOAD, GRAV` |
| 审计报 `A_CABLE_COMPRESSION` | 索桁架截面缺少 `NO COMPRESSION` | 增加参数 |
| Abaqus 不收敛 | 非线性材料/接触/分析步 | 减小增量、粘性、正则化、检查约束 |
| 索力为负 | 松弛/受压或张拉不足 | 只受拉截面、标定预应力、检查工况 |
| 模态零频 | 支承缺失或部件未连接 | 追踪传力路径；不要随意加约束 |

## 12. 边界

- 生成器是起始模型工具，不是设计自动化。
- 语料是元数据 + 摘要 + 120 条摘录，并非全部全文。
- Abaqus 官方文档需登录；关键字细节需在目标版本中核对。
- 检查器/审计不能证明收敛或规范合规。
- 混凝土非线性、接触、爆炸、地震、车桥耦合、索张拉均需标定与试算验证。

完整复核清单见 `references/14_model_review_checklist.md`。
