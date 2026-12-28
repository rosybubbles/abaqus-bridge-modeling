# 使用效果说明

本文展示本包实际生成的内容，以及它如何改变桥梁建模流程。重点是可观察的产物，而不是“设计自动化”的宣称。

![3D 知识图谱](images/atlas-zh.png)

## 1. 前后对比

典型提示：*“建立一座 2×30 m 混凝土梁桥，桥宽 12 m，4 片主梁，墩高 8 m，用于重力与模态分析。”*

| 环节 | 没有本包的通用 LLM 回答 | 使用本包 |
|---|---|---|
| 单位 | 常见 m 几何配 MPa 模量，或 kg/m³ 密度混用 | 声明 SI，并检查 E/密度/重力数量级 |
| 几何 | 臆造梁高/截面，或遗漏墩高 | 使用任务书；默认值与未知量写入模型卡 |
| 支座 | 共享主梁与桥墩节点，或全部固定 | 节点分离，竖向 SPRINGA，横向方程，仅一处纵向固定 |
| 截面 | 通用矩形截面，不检查方向 | `*BEAM SECTION, SECTION=RECT`，显式方向，主梁/横梁/墩帽/墩柱分集 |
| 材料 | 弹性混凝土无密度，或无材料模型 | 弹性或 CDP，含密度、膨胀与单位一致的表 |
| 荷载 | 只有静力荷载，无重力或模态步 | 重力、活载块、`*FREQUENCY` + `PERTURBATION` |
| 验证 | 无检查，直接声称可用 | 检查器 + 审计 + 模型卡 + 明确“尚未在 Abaqus 中试算” |
| 溯源 | 无来源 | 168 概念、70 规则、1,265 资料；模型卡引用概念/来源编号 |

## 2. 生成产物

对 `examples/specs/girder_2x30.json`：

```bash
python scripts/generate_model.py examples/specs/girder_2x30.json \
  --out-dir examples/outputs --name girder_2x30
```

生成：

```text
girder_2x30.inp
girder_2x30_model_card.md
girder_2x30_spec_used.json
girder_2x30_source_trace.json
girder_2x30_validate.json
girder_2x30_audit.json
```

关键统计：

| 产物 | 结果 |
|---|---|
| 节点 | 130 |
| 单元 | 168（156 B31 + 12 SPRINGA） |
| 单元集 | 5 个（`DECK_LONG`、`DECK_TRANS`、`PIER_CAP`、`PIER_COL`、`BEARING_SPRINGS`） |
| 截面 | 4 个 |
| 方程 | 16 个（12 横向 + 4 左桥台纵向） |
| 分析步 | 3 个（`GRAVITY`、`LIVE_LOAD`、`MODAL`） |
| 总质量 | 940,087.5 kg |
| 预期重量 | 9,222,258.4 N |
| 活载 | 500,000 N |
| 检查器 | 0 错误，0 警告 |
| 审计 | `pass`，0 错误，0 警告 |

### 2.1 输入文件片段

支座是弹簧，不是共享节点：

```abaqus
*ELEMENT, TYPE=SPRINGA
...
*SPRING, ELSET=BEARING_SPRINGS
2.0E+09
```

横向约束是方程：

```abaqus
*EQUATION
2
1, 2, 1., 117, 2, -1.
```

截面方向显式给出：

```abaqus
*BEAM SECTION, ELSET=DECK_LONG, MATERIAL=C50, SECTION=RECT
1.5, 0.8
0., 0., 1.
```

模态步是在静力状态附近的扰动分析：

```abaqus
*STEP, NAME=MODAL, PERTURBATION
*FREQUENCY, EIGENSOLVER=LANCZOS
10,
*OUTPUT, FIELD, VARIABLE=PRESELECT
*END STEP
```

### 2.2 模型卡

模型卡记录几何、单位、材料、假定、未知量、来源编号与验证状态。例如：

```text
## Assumptions
- Deck is represented by a 3D beam grillage with equivalent rectangular sections.
- Longitudinal fixed bearing is at the left abutment; all other bearings restrain transverse translation only.
- Piers are fixed at the base; pier caps are beam elements at bearing-seat level.
- Live load is a nodal patch at the centre of the longest span.

## Verification status
- The deck has not been solved in Abaqus by this generator.
- Run validate_inp.py and audit_realism.py.
- Run the deck in the target Abaqus release and compare reactions, frequencies, and deformed shape.
```

### 2.3 审计 JSON

```json
{
  "status": "pass",
  "errors": [],
  "warnings": [],
  "metrics": {
    "total_mass_kg": 940087.5,
    "total_weight_N": 9222258.375,
    "applied_cload_sum_N": -500000.0,
    "span_depth_ratio": 20.0,
    "girder_spacing_m": 3.0,
    "validator_errors": 0,
    "validator_warnings": 0,
    "fixed_nodes": 9,
    "spring_elements": 12
  }
}
```

审计是筛查报告，不替代 Abaqus 中的支反力核对。

## 3. 错误检测

测试套件故意注入两类常见错误，并验证检查器能捕获：

| 注入错误 | 检查器结果 |
|---|---|
| 声明 SI，但把 `E = 3.45E+10` Pa 改为 `3.45E+04` | `E_UNIT_E`：声明 SI 但 E 过小 |
| `SPRINGA` 两个节点重合 | `E_ZERO_SPRING`：零长度弹簧 |

其他检查包括：缺少截面、重力作用在无密度材料、单元/截面族不匹配、方程自由度重复、孤立节点、游离组件、箱梁壳法向。

## 4. 七种桥型，同一命令形式

```bash
python scripts/generate_model.py examples/specs/<name>.json --out-dir examples/outputs --name <name>
```

| 示例 | 节点 | 单元 | 质量（kg） | 审计 |
|---|---:|---:|---:|---|
| `girder_2x30` | 130 | 168 | 940,087.5 | pass |
| `box_girder_40` | 82 | 78 | 617,500.0 | pass |
| `cable_stayed_100-300-100` | 154 | 247 | 10,082,738.6 | pass |
| `suspension_200-800-200` | 172 | 279 | 27,820,592.3 | pass |
| `arch_120` | 72 | 120 | 1,656,169.9 | pass |
| `truss_100` | 55 | 176 | 534,791.8 | pass |
| `pier_foundation` | 82 | 85 | 348,500.0 | pass |

桥型不同，理想化、单元、截面、约束与检查也不同；输出契约一致。

## 5. 有依据的检索

检索是本地、快速、双语的：

```bash
python scripts/search_corpus.py "cable-stayed bridge modal cable tension" --top 5
```

示例首条：

```text
[22.02] S0381 (2023) Research on the Damage Diagnosis Model Algorithm of Cable-Stayed Bridges Based on Data Mining
         Sustainability | en | https://doi.org/10.3390/su15032347
```

中文查询：

```bash
python scripts/search_corpus.py "斜拉桥 车桥耦合" --top 5 --mode all
```

示例首条：

```text
[37.23] S0148 (2025) 移动荷载作用下曲线斜拉桥支座动态响应分析
         河北工程大学学报（自然科学版） | zh | ...
```

概念与规则检索：

```bash
python scripts/search_corpus.py "concrete damaged plasticity" --mode concepts --top 6
python scripts/search_corpus.py "bearing spring zero length" --mode rules --top 6
```

模型卡可以引用检索到的来源编号；3D 图谱以可视化方式呈现同一组链接。

## 6. 3D 双语知识图谱

![英文图谱](images/atlas-en.png)

网站展示：

- **1,514 节点、7,599 连线**——1,265 项资料、168 个概念、70 条规则、11 个桥型。
- **桥型圆环**：11 个桥型、概念聚类、规则节点、资料光晕。
- **搜索**：覆盖全部节点类型，带来源编号与元数据。
- **详情**：Abaqus 关键字、适用/避免、检查项、相关概念、来源链接。
- **资料库**：1,265 条记录，语言/类型筛选，按需加载完整摘要。
- **双语切换**：界面、概念、规则、桥型手册均可切换。

### 6.1 斜拉桥详情（英文）

![Cable-stayed inspector](images/inspector-en.png)

### 6.2 斜拉桥详情（中文）

![斜拉桥详情](images/inspector-zh.png)

### 6.3 资料库

![资料库](images/library-zh.png)

## 7. 仍需 Abaqus 完成的内容

本包明确边界：

- **平衡**：支反力总和与施加荷载、力矩平衡。
- **模态**：前几阶频率、振型、质量参与系数、无虚假刚体模态。
- **索力**：服役荷载下斜拉索/吊索力为正。
- **混凝土非线性**：收敛、网格敏感性、损伤与试验对比。
- **接触/冲击/爆炸**：能量平衡、接触力、单元删除标定。
- **显式动力**：稳定时步、质量缩放、沙漏/人工能。
- **规范合规**：按适用规范进行设计校核。
- **版本相关关键字**：在目标 Abaqus 版本中核对。

检查器/审计通过只是起点，不是结果。

## 8. 可复现性

每个生成模型都有：

- 实际合并任务书（`*_spec_used.json`）；
- 来源追踪（`*_source_trace.json`）；
- 静态检查 JSON；
- 审计 JSON；
- 含假定与未知量的模型卡。

语料构建是脚本化的，图谱布局是确定性的，测试套件只依赖 Python 标准库。对同一份来源元数据重新构建，会得到相同的图结构与数量。
