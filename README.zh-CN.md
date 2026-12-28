# ABAQUS Bridge Atlas

面向 ABAQUS 桥梁建模的可溯源技能包，附带中英双语 3D 知识图谱。

本仓库把桥梁图纸、草图或文字描述转换为结构化建模任务书、确定性的 ABAQUS 输入文件、模型卡和真实性审计。它建立在 1,265 项资料（1,191 条学术记录、47 条 Abaqus 2024 官方文档条目、27 个 GitHub 仓库）、168 个双语概念、70 条建模规则和 11 个桥型原型之上。

它针对的是 LLM 辅助有限元分析中最典型的一类问题：命令看起来合理，但与真实桥梁的几何、支承、截面或传力路径不一致。因此，本技能把三件事分开处理：

1. 知识——真实资料和 Abaqus 文档到底说了什么。
2. 生成——确定性、可检查的输入文件，并显式记录假定。
3. 验证——静态检查、物理检查，以及明确的求解器试算。

![ABAQUS Bridge Atlas 3D 知识图谱](docs/images/atlas-zh.png)

## 包内有什么

| 组成 | 数量 / 路径 | 用途 |
|---|---:|---|
| 资料语料 | `data/sources.json` 中 1,265 条 | 元数据、摘要、DOI/URL、来源 |
| 中文资料 | 131 条 | 中文桥梁建模文献 |
| Abaqus 官方文档条目 | 47 条 | 关键字、指南、理论、验证 |
| GitHub 仓库 | 27 个 | 脚本、示例、CDP 工具 |
| 证据摘录 | 15 篇开放论文的 120 句 | 简短、可引用的建模证据 |
| 概念 | `data/concepts.json` 中 168 个 | 双语，含 Abaqus 关键字与来源 |
| 规则 | `data/rules.json` 中 70 条 | 严重度、检查钩子、来源 |
| 桥型原型 | `data/archetypes.json` 中 11 个 | 从几何到模型的建模手册 |
| 3D 图谱 | 1,514 个节点、7,599 条连线 | `web/` 中的交互式双语图谱 |
| 参数化生成器 | 7 个 | 梁桥、箱梁、斜拉桥、悬索桥、拱桥、桁架、桥墩基础 |
| 静态检查 | `scripts/validate_inp.py` | 语法、引用、截面、材料、方程、单位 |
| 真实性审计 | `scripts/audit_realism.py` | 质量、重力、支座/索数量、比例、法向 |

## 快速开始

运行核心工具需要 Python 3.10+（仅标准库）。只有重建证据摘录时才需要 `pypdf`。使用网站不需要 Node.js，Three.js 已随仓库提供。

```bash
git clone <your-repository-url> abaqus-bridge-modeling
cd abaqus-bridge-modeling

# 运行测试
python -m unittest discover -s tests -v

# 检索语料
python scripts/search_corpus.py "cable-stayed modal cable tension" --top 6

# 生成并审计一座 2×30 m 连续梁桥
python scripts/generate_model.py examples/specs/girder_2x30.json \
  --out-dir examples/outputs --name girder_2x30

# 单独运行检查与审计
python scripts/validate_inp.py examples/outputs/girder_2x30.inp
python scripts/audit_realism.py examples/outputs/girder_2x30.inp \
  examples/outputs/girder_2x30_spec_used.json

# 打开 3D 知识图谱（同时支持 / 与 /web/）
python scripts/serve_atlas.py --port 8000
# http://127.0.0.1:8000/
```

不要直接双击 `web/index.html` 以 `file://` 方式打开；浏览器会阻止 JSON 读取。请使用本地服务器或 GitHub Pages。

发布后，请把 `web/assets/app.js` 顶部的 `REPO_URL` 改成你的仓库地址，使 GitHub 按钮指向正确位置。

## 安装为 Agent Skill

仓库根目录就是 skill 目录：`SKILL.md`、`scripts/`、`references/`、`data/`、`templates/` 与 `web/` 位于同一层。

对于从 `~/.agents/skills` 或 `~/.claude/skills` 等目录发现技能的 Agent：

```bash
git clone <your-repository-url> ~/.agents/skills/abaqus-bridge-modeling
```

随后让 Agent 在桥梁建模任务中使用 `abaqus-bridge-modeling`。技能会要求 Agent：

1. 解析任务书并列出未知量；
2. 选择桥型原型与理想化层级；
3. 检索语料并阅读相关参考文件；
4. 生成或改写 spec；
5. 运行检查器与真实性审计；
6. 在 Abaqus 中试算并核对支反力、模态与收敛；
7. 交付输入文件、模型卡与来源追踪。

技能采取保守策略：不臆造缺失几何、不混用单位、不在支座处共享主梁与桥墩节点、不允许拉索受压，也不在未试算的情况下宣称模型正确。

## 3D 知识图谱

`web/` 中的网站除随仓库提供的 Three.js/OrbitControls 外没有外部依赖：

- 3D 轨道视图：1,514 个节点、7,599 条连线。
- 中 / EN 切换：界面、概念、规则与桥型手册均可切换。
- 搜索：资料、概念、规则、桥型原型。
- 图层过滤：资料、概念、规则、桥型原型；资料可再按手册、代码仓库、中文筛选。
- 详情面板：Abaqus 关键字、适用/避免、检查项、相关概念与来源链接。
- 资料库：按语言/类型筛选、分页，按需加载完整摘要。
- 选中溯源：总览中隐藏“资料→概念”连线，选中节点后显示其来源关系。
- 可分享 URL：`#node=...&lang=zh`。

| English | 中文 |
|---|---|
| ![English atlas](docs/images/atlas-en.png) | ![中文知识图谱](docs/images/atlas-zh.png) |
| ![Cable-stayed inspector](docs/images/inspector-en.png) | ![斜拉桥详情](docs/images/inspector-zh.png) |

图谱由 `data/graph.json` 生成；每个资料节点都链接到其 URL，每个知识节点都引用来源编号。布局是确定性的：桥型位于可读的圆环上，概念按类型聚类，规则靠近相关概念，资料形成偏向主主题的外围光晕。

## 桥型原型与生成器

![七个生成器与十一个建模手册](docs/images/archetypes.png)

| `bridge.type` | 生成器 | 理想化 | 示例 |
|---|---|---|---|
| `girder` | `generate_girder` | 三维梁格、桥墩、支座弹簧、模态 | `examples/specs/girder_2x30.json` |
| `box_girder` | `generate_box_girder` | 壳单元箱梁、横隔板、桥墩 | `examples/specs/box_girder_40.json` |
| `cable_stayed` | `generate_cable_stayed` | 边梁式桥面、桥塔、只受拉斜拉索 | `examples/specs/cable_stayed_100-300-100.json` |
| `suspension` | `generate_suspension` | 边梁式桥面、桥塔、主缆、吊索、地锚 | `examples/specs/suspension_200-800-200.json` |
| `arch` | `generate_arch` | 拱肋、桥面、拱上立柱或吊杆 | `examples/specs/arch_120.json` |
| `truss` | `generate_truss` | 铰接三维桁架、桥面梁格 | `examples/specs/truss_100.json` |
| `pier_foundation` | `generate_pier_foundation` | 桥墩、承台、群桩、Winkler 土弹簧 | `examples/specs/pier_foundation.json` |

组合梁、铁路、人行桥、刚构、可开启桥与节段拼装桥在 `references/01_bridge_archetypes.md` 中有建模手册，在 `references/10_abaqus_keyword_cookbook.md` 中有输入模式，但没有参数化生成器；技能不会假装存在。

### 生成的模型包含什么

```text
<name>.inp                    Abaqus 输入文件
<name>_model_card.md          几何、单位、材料、约束、假定、未知量、来源
<name>_spec_used.json         实际使用的合并任务书
<name>_source_trace.json      概念/规则/来源编号
<name>_validate.json          静态语法/引用检查
<name>_audit.json             真实性审计
```

生成器使用 SI（m、kg、s、N、Pa）。它们生成静力重力、可选活载、可选准静态移动荷载分析步与模态提取；不生成标定后的预应力阶段、接触、爆炸、地震时程或车桥耦合用户单元。这些内容需要按手册扩展并试算。

## 验证与真实性审计

![验证流程](docs/images/validation.png)

`validate_inp.py` 检查：

- 关键字识别与节点/单元引用；
- 单元连接数、重复编号；
- 截面/材料引用、单元类型与截面族匹配；
- 梁方向向量、壳厚、桁架面积、弹簧刚度；
- 材料完整性，包括 CDP 硬化/软化表；
- 方程节点/自由度/系数与重复自由度警告；
- 边界/荷载引用与自由度范围；
- 重力方向与密度覆盖；
- 零长度弹簧、孤立节点、重复坐标、游离组件；
- 单位制启发式检查。

`audit_realism.py` 检查：

- 由截面与密度计算的结构质量与预期重量；
- 重力覆盖与方向；
- 活载总和与任务书一致；
- 支座、桥墩、拉索与桩数量；
- 跨高比、矢跨比、垂跨比、塔高比；
- 箱梁壳法向；
- 拉索只受拉标志；
- 桁架支承数量。

这两个工具都不能证明收敛或物理正确。最终检查是在 Abaqus 中试算：支反力平衡、无虚假刚体模态、频率与振型合理、索力为正、能量平衡可接受、网格敏感性已报告。

## 语料与溯源

语料仅包含元数据，不重新分发全文或官方文档。

- OpenAlex：37 个查询（5 页核心、24 个定向主题、8 个中文查询），确定性相关性过滤与去重，保留 1,191 条。
- Abaqus 2024 文档：47 条，指向 `help.3ds.com/2024/English/...`，覆盖指南与关键字页；访问需要 Dassault Systèmes 账号或机构登录。
- GitHub：通过 GitHub REST API 找到的 27 个公开仓库。
- 证据：15 篇开放获取 PDF 中的 120 句短摘录，连同页码、来源编号、DOI、URL 存放在 `data/evidence/snippets.jsonl`。

完整方法、局限与复现命令见 [`references/13_source_methodology.md`](references/13_source_methodology.md)。来源编号在本版本内稳定；刷新语料后数量与编号可能变化。

## 仓库结构

```text
abaqus-bridge-modeling/
├── SKILL.md                     Agent skill 指令
├── README.md                    英文总览
├── README.zh-CN.md              中文总览（本文件）
├── LICENSE                      代码 MIT
├── DATA_LICENSE.md              原创文档/数据 CC BY 4.0；第三方权利说明
├── THIRD_PARTY_NOTICES.md       Three.js/OrbitControls 与来源声明
├── CITATION.cff                 引用信息
├── Makefile                     常用命令
├── requirements.txt             可选证据提取依赖
├── references/                  18 个技术参考文件
├── data/
│   ├── sources.json             1,265 条资料
│   ├── concepts.json            168 个双语概念
│   ├── rules.json               70 条规则
│   ├── archetypes.json          11 个桥型手册
│   ├── graph.json               1,514 节点、7,599 连线
│   └── evidence/                120 条摘录 + 清单
├── templates/
│   ├── bridge_spec.schema.json  输入 JSON Schema
│   └── spec_template.json       空白任务书
├── scripts/                     采集、检索、生成、检查、审计、图谱、绘图
├── examples/
│   ├── specs/                   7 个示例任务书
│   └── outputs/                 生成的输入文件、模型卡、审计
├── tests/                       21 个单元/集成测试
├── web/                         交互式 3D 图谱
├── docs/                        中英文使用说明、效果说明、图片
└── .github/workflows/           CI 与 GitHub Pages
```

## 使用细节

### 检索

```bash
python scripts/search_corpus.py "concrete damaged plasticity" --mode concepts --top 6
python scripts/search_corpus.py "bearing spring zero length" --mode rules --top 6
python scripts/search_corpus.py "斜拉桥 车桥耦合" --top 8 --mode all
python scripts/search_corpus.py "thermal box girder" --language en --year-min 2018
```

检索使用 BM25，覆盖标题、摘要、关键字、期刊/会议与作者，并带短语加权。中文查询按字符切分；结果包含来源编号、期刊、URL 与摘要。

### 生成

```bash
python scripts/generate_model.py examples/specs/cable_stayed_100-300-100.json \
  --out-dir examples/outputs --name cable_stayed_100-300-100
```

生成器写出输入文件，并默认运行检查器与审计；可用 `--no-audit` 关闭。

### 单独检查与审计

```bash
python scripts/validate_inp.py examples/outputs/cable_stayed_100-300-100.inp --json
python scripts/audit_realism.py examples/outputs/cable_stayed_100-300-100.inp \
  examples/outputs/cable_stayed_100-300-100_spec_used.json --json
```

检查通过时退出码为 0（审计 `warn` 仍为 0），失败为 1。

### 模型复核

使用 `references/14_model_review_checklist.md`。简要版：

1. 单位与重力。
2. 传力路径与支座释放。
3. 截面推导与梁方向。
4. 材料模型与参数。
5. 网格分辨率与收敛。
6. 分析步顺序与非线性。
7. 支反力平衡、频率、索力、能量。
8. 模型卡与未解决未知量。

## 文档

| 文档 | 内容 |
|---|---|
| [`docs/USER_GUIDE.md`](docs/USER_GUIDE.md) | 英文高级使用说明：spec、生成器、检查、网站、扩展 |
| [`docs/USER_GUIDE.zh-CN.md`](docs/USER_GUIDE.zh-CN.md) | 中文高级使用说明 |
| [`docs/EFFECTS.md`](docs/EFFECTS.md) | 英文使用效果说明：前后对比、生成产物、截图 |
| [`docs/EFFECTS.zh-CN.md`](docs/EFFECTS.zh-CN.md) | 中文使用效果说明 |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | 数据流、图谱结构、生成器设计、验证分层 |
| [`docs/SOURCES.md`](docs/SOURCES.md) | 语料数量、来源家族、溯源、刷新流程 |
| [`references/`](references/) | 18 个技术参考文件与索引 |

![工作流程](docs/images/workflow.png)

## 测试

```bash
python -m unittest discover -s tests -v
```

测试覆盖语料完整性、概念/规则/桥型引用、图谱完整性、网站数据、全部 7 个生成器、检查器错误检测（错误单位、零长度弹簧）、CDP 生成、移动荷载分析步、中英文检索与 CLI 产物。仅使用标准库。

GitHub Actions 在 Python 3.11 上运行同一套测试，并检查网站数据与生成图谱一致。

## 边界与诚实说明

- 不是求解器。 除非你或 CI 实际运行，生成的输入文件尚未在 Abaqus 中计算。检查器/审计通过是必要条件，不是充分条件。
- 仅元数据语料。 1,265 条记录是元数据 + 摘要 + 120 条摘录，不是每篇全文。中文覆盖（131 条）不是 CNKI/万方的完整调查。
- 官方文档需登录。 47 条文档条目指向官方门户；关键字细节需按目标版本核对。
- 版本相关。 Abaqus 关键字与默认值随版本变化；请固定目标版本并试算。
- 理想化局限。 梁格不能报告局部桥面板应力；弹性模型不能报告开裂；梁模型不能报告局部屈曲；土弹簧模型不能捕捉三维桩-土-桩相互作用。
- 不作规范合规结论。 技能不认证桥梁是否满足规范；需由注册工程师复核模型与结果。

## 扩展

- 增加资料： 扩展 `scripts/collect_sources.py`，或追加带真实 URL 与来源的条目，再运行 `normalize_sources.py` 与 `build_knowledge_base.py`。
- 增加概念/规则： 修改 `scripts/kb_concepts_.py` 或 `scripts/kb_rules.py`，补充来源编号，重建图谱并运行测试。
- 增加桥型： 在 `scripts/kb_archetypes.py` 增加手册；有生成器则实现并加入 `generate_model.py`，没有则标记 `generator: null`；增加示例并重建。
- 调整图谱布局： 修改 `build_knowledge_base.py`；布局是确定性的。
- 刷新截图： 本地启动网站，按 `docs/USER_GUIDE.md` 所列视图截图。

## 引用

如在研究或报告中使用本包，请引用本仓库以及实际依赖的原始资料。仓库提供 `CITATION.cff`；每条资料记录自带 DOI/URL。

## 许可

- 代码（`scripts/`、`tests/`、`web/assets/app.js`、`web/index.html`、`web/assets/styles.css`）：MIT。
- 原创文档、概念、规则、桥型手册、图件与生成示例：CC BY 4.0。
- 第三方元数据与摘要：仍受原始来源条款约束。语料仅保存元数据与短摘录用于研究与溯源，不重新分发全文或 Abaqus 官方文档。

详见 [`LICENSE`](LICENSE)、[`DATA_LICENSE.md`](DATA_LICENSE.md) 与 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。

## 致谢

OpenAlex 提供学术元数据；Dassault Systèmes SIMULIA 提供 Abaqus 文档门户；感谢被语料索引的作者与仓库。本包独立开发，与 Dassault Systèmes 无隶属或背书关系。
