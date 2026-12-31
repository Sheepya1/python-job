# genaiedu — 生成式 AI 教育研究的可复现文献计量工具

> 面向「方向 B：文献题录或科研文本分析」的 Python 命令行项目。
> 以 2023–2026 年 1,404 篇 OpenAlex 题录为语料，完成**筛选 → 去重 → 关键词归一 → 年度趋势 → 共现网络/主题图 → 稳健性检验 → 图表与汇总**的完整流程。

- 版本：v1.0（`git tag` 查看；提交历史见 `docs/GIT_HISTORY.md`）
- 分析语料：1,404 篇论文（2023: 49 / 2024: 143 / 2025: 366 / 2026: 846）
- 运行耗时：约 12 秒（CPU，离线）
- 测试：28 个 pytest 全部通过（离线）
- 仓库：<https://github.com/Sheepya1/python-job>
- 文件导览：每个文件做什么、为什么需要，见 [`docs/FILES.md`](docs/FILES.md)

---

## 1. 科研问题

**题目**：*生成式 AI 教育研究的关键词结构、主题演化与共现网络（2023–2026）——基于 1,404 篇 OpenAlex 题录*

- **RQ1 规模与结构**：2023–2026 年该语料如何增长？文献类型、期刊与 OpenAlex 主题如何分布？
- **RQ2 关键词结构**：同义词归并后，哪些概念构成研究核心？哪些是检索/领域泛词，哪些是实质概念？
- **RQ3 共现与主题**：47 个高频概念如何形成共现社区？哪些主题处于“核心—边缘”的什么位置？
- **RQ4 演化与稳健性**：2023–24 与 2025–26 的关键词份额如何变化？变化是否稳健、是否只是随机波动？

## 2. 数据来源与许可

- **Kaggle 数据集**：`rajandasguptaml/human-ai-interaction-research-2015-2026-openalex`
  （https://www.kaggle.com/datasets/rajandasguptaml/human-ai-interaction-research-2015-2026-openalex）
  - 16,443 条 OpenAlex 题录（2015–2026），2026-11-23 构建；含标题、DOI、年份、类型、期刊、OpenAlex 关键词、主题、被引等 44 列（**无摘要**）。
  - 该数据集由三条 OpenAlex 检索（human-AI interaction / human-centered AI / HCI×LLM）汇总而成，作者声明其元数据与再分发为 **CC0 1.0**；底层 OpenAlex 元数据同为 CC0。
- **随仓库快照**：`data/raw/works_openalex_hai_2026-11-23.csv.gz`（3.93 MB，压缩自 Kaggle 的 `works.csv`，原文件 14.83 MB）；校验值、许可证、获取日期见 `data/raw/META.json` 与 `data/DATA.md`。
- **许可**：代码与文档随课程作业提交；数据为 CC0，允许再分发与二次分析，引用信息见 `data/DATA.md` 第 1 节。
- **重要范围限制**：底库只覆盖“人机交互 / 以人为中心 AI / HCI×LLM”三族检索的 16,443 条，本语料是其中的教育子集，**不代表全部 GenAI×教育文献**；详见 `data/DATA.md` 与 `docs/report.md`。

## 3. 目录结构

```text
genai-edu-biblio/
├── README.md                     # 本文件
├── pyproject.toml                # 打包与依赖（含 dev 依赖）
├── config.example.yaml           # 可直接运行的示例配置（全部报告结果即由此产生）
├── .gitignore
├── DECLARATION.md                # 原创性与 AI 使用声明（含姓名学号与 AI 使用披露）
├── configs/
│   ├── queries.yaml              # 来源数据集 3 条检索式 + 筛选正则 + 类型规则
│   ├── synonyms.yaml             # 27 组同义词归并（OpenAlex 关键词，108 个别名）
│   └── stopwords.yaml            # 移除词 + 网络分析排除的检索/语境泛词
├── data/
│   ├── DATA.md                   # 数据来源、字段、清洗、排除记录、使用限制
│   ├── raw/
│   │   ├── works_openalex_hai_2026-11-23.csv.gz   # 压缩快照（3.9 MB）
│   │   └── META.json             # 来源、日期、行数、sha256
│   └── sample/works_sample_200.csv # 200 行原始样例（测试/演示用）
├── src/genaiedu/
│   ├── __init__.py               # 版本号 1.0.0
│   ├── __main__.py               # CLI: python -m genaiedu run --config ...
│   ├── models.py                 # Paper / Corpus（不可变 dataclass + 校验）
│   ├── io.py                     # CSV/gzip 读取、YAML、sha256、JSON 写入
│   ├── clean.py                  # 年份/主题/类型筛选 + DOI/标题归一 + 去重
│   ├── keywords.py               # 关键词切分、同义词映射、停用词/语境词
│   ├── analyze.py                # 趋势、DF、共现、Louvain、主题图、ARI、敏感性、置换检验
│   ├── viz.py                    # 6 张论文风格图（PNG 300dpi + PDF）
│   └── pipeline.py               # 端到端流程、日志、结果表与 run_summary.json
├── tests/                        # 28 个 pytest（5 个测试文件 + conftest）
├── scripts/write_git_history.py  # 从 git log 生成 docs/GIT_HISTORY.md
├── defense/
│   └── genai-edu_答辩_5页.pptx   # 5 页答辩演示（可选材料，3 分钟讲法）
├── results/
│   ├── figures/                  # fig1–fig6（PNG + PDF，各 6 个文件）
│   ├── tables/                   # 15 个 CSV + run_summary.json
│   └── run.log                   # 本次运行日志
└── docs/
    ├── report.md / .docx / .pdf  # 2 页项目报告（docx 经 Word 导出 PDF）
    ├── AI_USAGE.md               # AI 使用记录（5 次交互、5 个 AI 错误/不适用及修正）
    ├── TESTING.md                # 测试记录
    ├── FILES.md                  # 逐文件说明：作用、存在理由、对应要求
    └── GIT_HISTORY.md            # 由脚本生成的 Git 过程记录
```

## 4. 环境安装

要求 Python 3.10+（开发环境 3.13.14，Windows 11；Linux/macOS 同理）。

```bash
cd genai-edu-biblio
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1 ；Git Bash: source .venv/Scripts/activate
.venv/Scripts/python.exe -m pip install -e ".[dev]"
# Linux/macOS：把 .venv/Scripts/python.exe 换成 .venv/bin/python（下同）
```

依赖：`numpy pandas matplotlib networkx PyYAML adjustText`；开发依赖：`pytest scipy`。

## 5. 运行方式

### 最小运行（生成全部图表与结果）

```bash
python -m genaiedu run --config config.example.yaml
```

- 读取 `data/raw/works_openalex_hai_2026-11-23.csv.gz`（无需联网）。
- 约 12 秒后写出 `results/tables/`、`results/figures/`、`results/run.log`、`results/tables/run_summary.json`。
- 可选 `--output <目录>` 覆盖输出根目录（相对路径按项目根解析，测试用）。

### 运行测试

```bash
python -m pytest -q
# 28 passed（约 15 秒）
```

### 结果复现核对

```bash
python -m genaiedu run --config config.example.yaml --output repro_check
```

再次运行应得到相同的行数（1,404）、年份分布（49/143/366/846）、47 个网络节点、101 条边、9 个社区（6 个 ≥2 个概念）与 Q = 0.463；图与表由同一份 table 重绘。所有随机过程固定 `seed: 42`（Louvain、置换检验；本项目本身是确定性分析）。

## 6. 输入与输出文件说明

### 输入

| 文件 | 用途 |
|---|---|
| `configs/queries.yaml` | 来源检索式、年份范围、类型白名单、GenAI 正则、教育主题正则 |
| `configs/synonyms.yaml` | 27 组同义词（canonical + 108 个别名，加载时小写、冲突报错） |
| `configs/stopwords.yaml` | `removed`（不进入统计的泛词）与 `context_terms`（保留在频次表、但不进共现网络） |
| `data/raw/works_openalex_hai_2026-11-23.csv.gz` | 44 列原始 OpenAlex 快照，16,443 行 |
| `config.example.yaml` | 分析参数：`keywords.min_df=20`，共现 `cosine / min_count=3 / min_association=0.08 / resolution=1.0`，`seed=42` |

### 输出（`results/tables/` 主要文件）

| 文件 | 内容 |
|---|---|
| `screening_flow.csv` | 5 步筛选漏斗（16,443 → 15,517 → 1,517 → 1,424 → 1,404） |
| `removed_duplicates.csv` | 去重剔除的 20 条记录（标题、年份、重复对象、原因） |
| `corpus_filtered.csv` | 最终 1,404 条语料（21 列，便于二次分析） |
| `yearly_counts.csv` / `yearly_type_counts.csv` / `topic_profile.csv` | 年度发文量、年度×类型、主要 OpenAlex 主题 |
| `keyword_frequency.csv` | 3,768 个归并后关键词的 DF、份额、是否达阈值、角色（concept/context） |
| `synonym_impact_top20.csv` | 归并前后 Top 20 关键词对照（同义词归并前后的差异证据） |
| `keyword_year.csv` | 55 个达标关键词的逐年计数与份额 |
| `period_comparison.csv` | 2023–24 vs 2025–26 份额及百分点差（全部 55 个） |
| `cooccurrence_edges.csv` | 101 条共现边（共现次数 + cosine） |
| `cluster_summary.csv` | 9 个 Louvain 社区（成员、DF 和、density、centrality） |
| `thematic_map.csv` | 6 个 ≥2 概念社区的象限（中位数划分） |
| `sensitivity.csv` | 27 组参数组合（min_df × min_association × resolution）的节点/边/簇/Q/ARI |
| `negative_control.csv` | 真标签 + 200 次置换的 period 变化统计 |
| `run_summary.json` | 汇总（版本、参数、计数、网络指标、稳健性、输出路径） |

## 7. 主要结果

### 7.1 语料与描述统计

- 1,404 篇：article 798、conference-paper 320、preprint 156、review 66、book-chapter 64；740 个来源期刊/会议。
- 年份：**49 / 143 / 366 / 846**（2023→2026）；2026 为残年（数据截至 2026-11-23），图中以斜纹标注。
- 语言：英文 1,379（98.2%）；开放获取 1,062（75.6%）；有 DOI 1,369（97.5%）。
- 主要 OpenAlex 主题：Artificial Intelligence in Education 664（47.3%）、Artificial Intelligence in Healthcare and Education 217（15.5%）、Design Education and Practice 109（7.8%）、Intelligent Tutoring Systems and Adaptive Learning 84（6.0%）。

### 7.2 关键词结构（同义词归并后）

Top 10：Generative AI 680（48.4%）、Human-AI collaboration 533（38.0%）、Large language models 374（26.6%）、AI in education 329（23.4%）、ChatGPT / GPT 277（19.7%）、human-ai interaction 200（14.2%）、AI literacy 159（11.3%）、AI ethics 125（8.9%）、Higher education 123（8.8%）、Chatbots 113（8.0%）。

- 归并效果：`AI in education` 合并了 10 个别名（generative ai in education、artificial intelligence in education 等）；`ChatGPT / GPT` 合并了 9 个别名（GPT-3/3.5/4/4o 等）；`AI ethics` 合并了 8 个别名。见 `synonym_impact_top20.csv`。
- 前 8 个高频词（Generative AI、Human-AI collaboration、Large language models、AI in education、ChatGPT / GPT、human-ai interaction、human-centered AI、human-computer interaction）属于**检索/领域语境词**：保留在频次表，但不进入共现网络，避免泛词主导社区划分。

### 7.3 共现网络与主题（47 个概念、101 条边、Q = 0.463）

6 个 ≥2 概念的社区（另 3 个孤立概念：trust in ai、cooperative learning、clinical reasoning）：

| 簇 | 规模 | 成员（按 DF 排序） | 主题图象限 |
|---|---|---|---|
| C1 | 10 | Chatbots, Personalized learning, Intelligent tutoring systems, Student engagement, AI feedback, Automated assessment, cognitive load, Learner autonomy, programming education, scaffolding | Emerging or declining（边界簇） |
| C2 | 9 | AI literacy, Higher education, critical thinking, Student self-regulation, metacognition, ai-assisted learning, cognitive offloading, Student agency, student motivation | Basic / transversal |
| C3 | 8 | Academic integrity, prompt engineering, academic writing, AI governance, ai-assisted writing, authorship, agentic ai, prompt literacy | **Motor themes** |
| C4 | 7 | Teacher professional development, Student perceptions, K-12 education, Pre-service teachers, instructional design, Self-efficacy, Teacher perceptions | Niche themes |
| C5 | 6 | AI ethics, Algorithmic bias, clinical decision support, curriculum development, Data privacy, artificial intelligence in healthcare | Basic / transversal |
| C6 | 4 | human-ai co-creation, creativity, idea generation, design education | Niche themes |

> 主题图按中位数把 6 个簇分成四象限（图 4）。C1 按规则落在“低中心度、低密度”象限，但它有 10 个概念（概念数最多，DF 合计 482 仅次于 C2 的 591），中心度（1.33）也接近中位数（1.49）——更像一个自洽的应用型簇，不应按象限名直接解读为“衰退”。

### 7.4 2023–24 → 2025–26 的份额变化（n = 192 → 1,212）

- **下降**：ChatGPT / GPT 47.4% → 15.3%（**−32.0 pp**）；human-computer interaction −9.1 pp；Large language models 31.8% → 25.8%（−6.0 pp）；Data privacy −3.5 pp；Academic integrity −3.1 pp；Chatbots −2.7 pp；Algorithmic bias −2.7 pp。
- **上升**：Human-AI collaboration +9.6 pp；**AI literacy 4.7% → 12.4%（+7.7 pp）**；Generative AI 42.2% → 49.4%（+7.2 pp）；critical thinking +4.3 pp；Student self-regulation +3.6 pp；Intelligent tutoring systems +3.5 pp；Teacher professional development +3.0 pp；cognitive offloading +3.0 pp；Student agency +2.7 pp。
- **解释**（仅描述性）：以“工具名（ChatGPT/GPT）”为中心的话题占比回落，而以“素养（AI literacy）、高阶思维（critical thinking）、自我调节学习、教师发展”等能力/过程概念上升。2026 为残年且 2026 占后期 70%，趋势解释需谨慎。

### 7.5 稳健性与正确性证据

- **筛选漏斗核对**：16,443 → 15,517 → 1,517 → 1,424 → 1,404（20 条重复均为归一化标题重复，见 `removed_duplicates.csv`）；由 `tests/test_clean.py` 断言。
- **已知答案测试**：DF(A)=3、DF(B)=2、共现=2 ⇒ cosine = 2/√6 ≈ 0.8165（断言 1e-6 精度）；ARI 已知值（棋盘格 = −0.5）；两个三角形 + 弱桥的 Louvain 必须分成 2 个社区；手工四簇主题图象限；完整清单见 `docs/TESTING.md`。
- **敏感性**：27 组参数（min_df ∈ {15,20,25} × min_association ∈ {0.06,0.08,0.10} × resolution ∈ {0.8,1.0,1.2}），Q = 0.35–0.60，簇数 4–18；与基准划分的 ARI 中位数 0.54（同分辨率邻域 0.77/0.96/1.0）。**说明簇的数量对阈值敏感，报告只把 6 个主簇作为探索性主题**。
- **负对照（置换 200 次）**：观测的平均 |Δpp| = 1.78 pp，零分布均值 1.03 pp、95 分位 1.25 pp，置换检验 p = 0.005；说明后期份额变化整体上大于“年份标签随机打乱”的波动。

## 8. 已知限制

1. **数据来源范围**：底库只含三条 OpenAlex 检索（human-AI interaction 仅取前 10,000 篇高被引、human-centered AI、HCI×LLM）；本语料是其中教育子集，不能代表全部 GenAI 教育文献；高被引筛选会漏掉 2025–2026 的低被引新文。
2. **无摘要**：原始数据集无摘要文本，只能做标题 + OpenAlex 关键词 + 主题层面的分析；不能做摘要级文本抽取或主题模型。
3. **关键词是 OpenAlex 关键词**（非作者关键词），且覆盖不完整、写法不统一；同义词归并由人工定义，可能漏并或过并。
4. **主题图/C1 象限**：中位数划分对社区数与数值敏感；C1 的“Emerging or declining”是惯例标签，不宜按字面理解。
5. **2026 为残年**（截至 2026-11-23，占 60.3%）且来源检索本身随时间偏向英文/预印本，年度增长部分反映收录增长。
6. **8 个语境词（Generative AI、ChatGPT / GPT 等）保留在频次表但不进共现网络**，另 8 个泛词按 `removed` 直接移出统计；这是分析选择，读者可在 `configs/stopwords.yaml` 中调整。
7. **预印本占 11.1%、会议论文 22.8%**：类型混合且质量不一；未做被引加权分析。

## 9. 常见问题（FAQ）

- **结果会因运行环境改变吗？** 不会；除 matplotlib 字体渲染外，全部计算确定性；Louvain 与置换检验固定 `seed=42`。CPU 约 12 秒。
- **如何改参数做现场演示？** 编辑 `config.example.yaml` 中 `keywords.min_df` 或 `cooccurrence.min_association`（如 0.08→0.10），重新执行 `python -m genaiedu run --config config.example.yaml`，查看 `cluster_summary.csv` 与 `run_summary.json` 的簇数/边数/模块度变化；无需改代码。
- **如何换同义词或新增概念？** 修改 `configs/synonyms.yaml` 的 `groups`（同一别名重复会抛 `LexiconError`），重跑即可。
- **为什么原始 `works.csv` 没入库？** 压缩为 `csv.gz`（3.9 MB）入库以控制体积；14.83 MB 原文件可用 `data/DATA.md` 中的 Kaggle 下载方式获取并核对 sha256。
- **缺少摘要怎么办？** 可接入 OpenAlex 原始 API 回填（需 API key）；本项目不依赖联网。

## 10. 报告、AI 使用与 Git 材料

- 报告：`docs/report.md`、`docs/report.docx` 与 `docs/report.pdf`（2 页，已由 Word 导出）。
- 答辩演示（可选）：`defense/genai-edu_答辩_5页.pptx`（5 页：封面 / 研究问题与筛选漏斗 / 共现社区 / 两期演化 / 证据与现场可改；封面署名为李重洋 / S261233070）。
- AI 使用记录：`docs/AI_USAGE.md`（5 次交互、5 个 AI 错误/不适用之处及修正、核心设计归属）。
- 测试记录：`docs/TESTING.md`；Git 过程：`docs/GIT_HISTORY.md`（运行 `scripts/write_git_history.py` 生成）。
- 文件导览：`docs/FILES.md`（逐个说明仓库中每个文件的作用与存在理由）。
- 声明：`DECLARATION.md`（仓库地址 https://github.com/Sheepya1/python-job）。

## 11. 引用

- Das Gupta, R. (2026). *Human-AI Interaction Research 2015–2026 (OpenAlex)*. Kaggle. https://www.kaggle.com/datasets/rajandasguptaml/human-ai-interaction-research-2015-2026-openalex
- OpenAlex (OurResearch), CC0 1.0. https://openalex.org
- 方法与工具：Salton cosine 关联强度；Louvain 社区检测（NetworkX）；Callon 主题图（中位数划分，本文实现）；Adjusted Rand Index（本文实现）；adjustText（标签避让）。
