# AI_USAGE.md — AI 使用与审查记录

## 1. 使用的 AI 工具及用途

- **工具**：WorkBuddy 编码助手（AI Agent，运行于本地工作区）。
- **用途**：
  - 需求分析：把“方向 B + 关键词 generative AI + education/teaching”细化为 RQ1–RQ4、筛选口径与验证清单；
  - 编码：按作者确认的口径生成 `src/genaiedu/`、`tests/`、`scripts/` 的代码并迭代修复；
  - 数据处理与探索：通过 Kaggle 公共接口检索/下载候选数据集、统计各候选的命中量与年份分布；
  - 写作：README、DATA.md、TESTING.md、本文件与 2 页报告初稿；
  - 图表：matplotlib 绘图代码与版式调整。
- 作者的角色：确定方向 B、关键词与时间窗口；确认“以 Kaggle 题录类数据集替代知网”的路线；逐轮审查 AI 的筛选口径、结果数字与图表；运行并核对关键输出；负责最终提交与答辩。

## 2. 关键交互记录（5 次）

### 交互 1 — 在 Kaggle 上找合适的题录数据集

- **任务**：用户要求“我的关键词是 generative AI + education/teaching，你能直接在 kaggle 上找到一些数据集帮我做下去吗”。
- **AI 的初步建议**：先在 Kaggle 搜索 `generative ai education`，前 20 个结果几乎全是问卷/调查数据（PISA 2025、ChatGPT 学生调查等）和面向教育的合成数据（如自动短答案评分数据）。
- **问题**：这些不是“论文题录”，不能做方向 B 的去重/关键词统计/共现分析。
- **修正**：AI 改用 Kaggle 公共 API 批量检索 `education research papers`、`arxiv education`、`generative AI papers metadata` 等词，下载并核对了 6 个题录类数据集（arXiv 快照、NIPS、OpenAlex HAI 等），最终选定 `rajandasguptaml/human-ai-interaction-research-2015-2026-openalex`（16,443 条，含标题/关键词/主题/年份/类型）。
- **采纳**：作者确认该语料与筛选结果（1,404 条）后进入项目实现。

### 交互 2 — 选择底库：有摘要的“小”数据集 vs 多年份的“大”数据集

- **任务**：AI 需要为 GenAI × 教育选择底库；用户未指定数据集，只给了关键词。
- **AI 的初始建议**：先选中 `khairan7/global-ai-ml-research-papers-2020-2026`（3,417 篇、含摘要、2020–2026），理由是字段丰富（abstract、FWCI、topic）。
- **发现的问题（AI 错误 1）**：按 GenAI+教育规则筛后仅 336 篇，且年份极不均匀：2023 年 121 篇、2024 年 72 篇、**2025 年只有 22 篇**、2026 年 116 篇，且命中标题多为医学教育/临床（radiology、neurosurgery board exams 等）。用它做“年度趋势”会把数据集的选材偏差误读成领域趋势。
- **修正**：改选 `human-ai-interaction-research` OpenAlex 数据集；按相同规则筛后 1,517 条（去重后 1,404 条），2023–2026 为 49 / 143 / 366 / 846，年份单调增长，与 arXiv/AI 领域整体扩张一致。
- **代价**：该底库没有摘要；因此在报告“局限”中明确写明只能做标题+关键词层面的分析。

### 交互 3 — 教育主题正则：`learning` 泄漏

- **任务**：定义“教育相关”的判定规则（用于 `configs/queries.yaml`）。
- **AI 第一版规则**：`(educat|teaching|teacher|...|school|universit|MOOC|student|learning)`，因为“learning”看起来像教育词。
- **发现的问题（AI 错误 2）**：检查 `primary_topic` 分布时发现 `Multimodal Machine Learning Applications`（93 条）、`Adversarial Robustness in Machine Learning`（41 条）、`Machine Learning in Materials Science`（15 条）等非教育主题被纳入，原因是主题名里的 “Machine **Learning**” 命中了 `learning`。
- **修正**：从教育正则中删除裸 `learning`（保留 `teaching/teacher/educat/curricul/pedagog/...`），GenAI×教育候选从 **1,719 → 1,517**（严格口径，减少 202 条）；重跑后主题分布只剩教育与教育交叉主题（AI in Education 664、AI in Healthcare and Education 217、Design Education 125 等）。
- **验证**：`tests/test_clean.py::test_matches_relevance_blocks_machine_learning_topics` 固化了这个反例。

### 交互 4 — 数据卡与真实表头不一致

- **任务**：筛选候选数据集时，AI 读到 `impremmohan/global-ai-research-papers-2020-2026` 的数据卡写着 “10,000 recent ML and Deep Learning papers **with abstracts**”。
- **发现的问题（AI 错误 3）**：下载后读取 CSV 表头，只有 `abstract_length`、`word_count`，**没有摘要正文**；如果轻信数据卡就会在该数据集上做“摘要文本分析”，导致整条路线失败。
- **处理**：放弃该数据集（另一个原因是它的记录全部集中在 2026 年）；同时在 `data/DATA.md` 中明确注明所用底库“无摘要”。
- **教训**：数据卡/标题不能替代真实 schema 检查；本项目在 `io.read_works_csv` 中强制校验必需列。

### 交互 5 — 共现网络的版面与可读性

- **任务**：把 47 个概念、101 条边的共现图做成“论文风格”。
- **AI 第一版**：使用 Kamada–Kawai 布局；出图后中心区域标签与节点严重重叠（“Personalized learning/AI literacy/Higher education…” 挤在一起），无法阅读。
- **发现与修正**：AI 自查图片后，先试了 spring 布局（k=0.9/1.4/2.0，仍不理想），最终改成**按 Louvain 社区环状排布 + 社区内小圆排布 + adjustText 去重叠 + 孤立概念单列一行**；并给主题图标签加了白底避免压住中位线。
- **结果**：图 3 每个簇可辨认（Chatbots/个性化学习位于顶部环、AI literacy 在右侧、Teacher PD 在底部等），社区颜色与图例一致。
- **采纳**：作者确认最终版图片后保留。

## 3. AI 输出错误/不适用之处汇总

| 编号 | 错误或不适用 | 如何发现 | 如何修正 |
|---|---|---|---|
| 1 | 误以为 Kaggle 上可直接搜到“GenAI×教育”题录数据；实际多为问卷/合成数据 | 查看搜索结果的数据卡与字段 | 改用 Kaggle API 找题录类数据集并筛选 |
| 2 | 初选 `khairan7/...` 数据集；其 GenAI×教育命中仅 336 条且年份极不均（2025 仅 22 条） | 逐数据集统计命中量与年份分布 | 换用 OpenAlex HAI 数据集（1,404 条、年份连续） |
| 3 | 教育主题正则含裸 `learning`，把 “Machine Learning” 主题误纳 | 检查 `primary_topic` 分布发现非教育主题 | 删除 `learning`；候选 1,719→1,517（−202）；加单测固化 |
| 4 | 轻信 `impremmohan` 数据卡“有摘要”，实际只有 `abstract_length` | 读取 CSV 表头核对 | 放弃该数据集；代码强制列校验 |
| 5 | 共现网络 KK 布局标签严重重叠 | 目视检查生成的 PNG | 改社区环状布局 + adjustText，重绘 |

## 4. 核心工作的归属

- **问题定义**：作者选定方向 B、关键词 “generative AI + education/teaching”，确认以“人机交互语料中的教育子集”作为研究对象；AI 将其细化为 RQ1–RQ4 并给出筛选/验证设计。
- **算法选择**：Louvain 社区+余弦共现+中位数主题图+ARI 敏感性+置换检验由 AI 建议，作者确认后采用；同义词/停用词/语境词表由 AI 起草、作者复核（提交前请再检查一遍 `configs/synonyms.yaml` 与 `stopwords.yaml` 的合理性）。
- **结果验证**：AI 编写 28 个测试、把筛选漏斗与已知答案（cosine=0.8165、漏斗计数、ARI=-0.5 等）固化为自动断言；作者复核 `results/` 中的关键数字（1,404、49/143/366/846、47 节点/101 边/9 社区、Q=0.463、负对照 p=0.005）与图表。
- **代码范围**：`src/genaiedu/*.py`、`tests/*.py`、`scripts/write_git_history.py`、本文件与 `docs/report.md` 的文字初稿、绘图代码均为 AI 生成并经过多轮调试；Git 仓库由作者初始化（`git init`、身份配置），后续提交、分支、合并与打标签在作者逐步核对下执行，过程见 `docs/GIT_HISTORY.md`。

## 5. 实际帮助与风险

- **帮助**：把 3 周工作量压缩到可当天完成；快速比较 6 个数据集/多种参数；自动生成测试、图表和一致的文档数字。
- **风险**：
  1. 对 AI 的默认信任（如数据卡、初步选型）会引入系统性错误——本案已实际发生 3 次，靠“看真实表头、统计、看分布、看图”发现；
  2. 图表与代码由 AI 生成，答辩时若不能解释核心逻辑会被扣分——作者需通读 `clean.py`、`analyze.py` 并亲手做一次现场改参数；
  3. AI 写的同义词/停用词表带有主观判断，结论对其敏感（已在敏感性分析与局限中说明）。
- **原则**：论文中的每个数字都可在 `results/tables/` 或 `tests/` 中找到对应，不以“AI 说合理”作为任何结论的依据。
