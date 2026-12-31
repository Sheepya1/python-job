# 生成式 AI 教育研究的关键词结构、主题演化与共现网络（2023–2026）

**——基于 1,404 篇 OpenAlex 题录的可复现文献计量分析**

姓名：李重洋　学号：S261233070　课程：研究生 Python 程序设计　日期：2026-12-31

## 1　科研问题与背景

ChatGPT 发布后，生成式 AI 进入教育研究的速度很快，但领域知识结构并不清楚：哪些议题只是工具热度，哪些正在沉淀为稳定主题？项目回答四个可由数据检验的问题：RQ1 2023–2026 年该语料的规模、类型与主题结构；RQ2 同义词归并后哪些概念构成研究核心；RQ3 概念之间形成怎样的共现社区与“核心—边缘”结构；RQ4 前后两期关键词份额如何变化，结论对阈值与随机性是否稳健。研究对象是 OpenAlex 人机交互文献中的 GenAI×教育子集（2023–2026，1,404 篇），同时交付一个可复现的命令行工具 `genaiedu`。

## 2　数据来源与预处理

数据取自 Kaggle 公开数据集 `human-ai-interaction-research-2015-2026-openalex`（Das Gupta, 2026；CC0）：16,443 条 OpenAlex 题录，快照 2026-11-23，含标题、DOI、年份、类型、期刊、OpenAlex 关键词（约 8 个/篇）、主题、被引等 44 列，**无摘要**。来源为 human-AI interaction（取 19,512 条命中里被引最高的 10,000 条）、human-centered AI、HCI×LLM 三族检索的并集；故本语料只是“该人机交互文献中的教育子集”，不能外推到全部 GenAI 教育研究。

预处理由 `python -m genaiedu run --config config.example.yaml` 一次完成，形成五步筛选漏斗（逐级计数见 `results/tables/screening_flow.csv`）：16,443 条原始记录 → 年份 2023–2026 保留 15,517 → 标题/关键词命中 GenAI 词表且 `primary_topic` 命中教育主题保留 1,517 → 保留 article、conference-paper、preprint、review、book-chapter 五类 1,424 → 按规范化 DOI 与标题去重得 **1,404**。最终语料：2023 年 49 篇、2024 年 143、2025 年 366、2026 年 846（截至 11-23，残年）；article 798、conference-paper 320、preprint 156、review 66、book-chapter 64；英文占 98.2%；OpenAlex 主主题以 Artificial Intelligence in Education（664 篇，47.3%）为主。去重剔除 20 条，全部为标题规范化后重复（按被引最高、年份最新保留）；缺失字段（DOI 35、venue 27、keywords 1 等）保留为空，不以 0 填充。

## 3　方法、程序流程与核心设计

代码按 `io → models → clean → keywords → analyze → viz → pipeline` 分层，核心为不可变 `Paper`、`Corpus` 数据结构与配置驱动的 `run_pipeline`；年份、类型、正则、词典、DF 阈值、共现阈值、Louvain 分辨率与 `seed=42` 均在 YAML 中，不硬编码路径。

- **关键词层**：1,404 篇共 3,865 个原始写法；`configs/synonyms.yaml` 的 27 组 / 108 个别名规则把它归并为 3,768 个关键词（如 ChatGPT/GPT 合并 9 个别名、AI in education 合并 10 个别名）。`removed` 去掉 8 个泛词；8 个检索/语境词（Generative AI、Human-AI collaboration、Large language models、AI in education、ChatGPT / GPT、human-ai interaction、human-centered AI、human-computer interaction）保留在频次表但不进共现网络。
- **共现与主题**：DF≥20 的 55 个关键词中，47 个实质概念进入网络；对每对概念计算共现次数与 Salton 余弦，保留“共现≥3 且余弦≥0.08”的 101 条边；Louvain（resolution=1.0，seed=42）划分社区并算模块度；用边权定义簇密度（簇内平均边权）与中心度（簇外边权和），按中位数划分 Callon 四象限。
- **演化与稳健性**：比较 2023–24（n=192）与 2025–26（n=1,212）的关键词份额（百分点）；对 min_df × min_association × resolution 的 27 组参数重跑网络，用 ARI 与基准划分比较；再做 200 次“打乱年份标签”的置换检验作负对照。
- **复现**：全部输入随仓库提交（`csv.gz` 3.9 MB，sha256 见 `data/raw/META.json`），运行约 12 秒，输出 15 个表（CSV）、6 张图（PNG 300 dpi + PDF）、`run.log` 与 `run_summary.json`。

## 4　正确性验证

（1）**已知答案断言**：cosine 用 4 篇合成论文手算（DF(A)=3、DF(B)=2、共现=2 ⇒ 0.816497）；ARI 手算（棋盘格 = −0.5）；两个三角形加弱桥的 Louvain 必须分为 2 个社区；主题图象限用 4 个手工簇验证；端到端断言 1,404 条、49/143/366/846、47 节点/101 边/9 社区、Q=0.4630。（2）**可核对性**：漏斗每一步可由原始表复算，20 条重复有明细清单，同义词归并前后 Top 20 有对照表（`synonym_impact_top20.csv`）。（3）**敏感性**：27 组参数下 Q=0.35–0.60、社区数 4–18；与基准划分的 ARI 中位 0.54（同分辨率邻域 0.77/0.96/1.0），说明“分几个簇”对阈值敏感，主文只把 6 个主簇当作探索性主题。（4）**负对照**：观测平均 |Δpp|=1.78，置换零分布均值 1.03、95 分位 1.25，置换 p=0.005，说明后期份额变化整体强于随机年份标签。（5）**28 个 pytest 全过**（覆盖正常、边界、非法输入与端到端）。失败案例：教育正则最初含裸 “learning”，把 “Multimodal Machine Learning Applications”（93 条）等共 202 条非教育主题误收，删除后候选由 1,719 降为 1,517，并以单测固化。

## 5　主要结果与解释

**关键词结构**：Generative AI 680 篇（48.4%）、Human-AI collaboration 533（38.0%）、Large language models 374（26.6%）、AI in education 329（23.4%）、ChatGPT / GPT 277（19.7%）、human-ai interaction 200（14.2%）位列前六，均为检索/语境词（已排除出网络）；实质概念居前的是 AI literacy 159（11.3%）、AI ethics 125（8.9%）、Higher education 123（8.8%）、Chatbots 113（8.0%）、Personalized learning 98（7.0%）、Academic integrity 87（6.2%）、critical thinking 与 prompt engineering 各 67（4.8%）。

**共现社区**：47 个概念形成 6 个 ≥2 概念的社区（另 3 个孤立概念：trust in AI、cooperative learning、clinical reasoning），Q=0.463。C1（10）智能辅导与评估：Chatbots、Personalized learning、Intelligent tutoring systems、Student engagement、AI feedback、Automated assessment、cognitive load、Learner autonomy、programming education、scaffolding；C2（9）AI 素养与自主学习：AI literacy、Higher education、critical thinking、Student self-regulation、metacognition、ai-assisted learning、cognitive offloading、Student agency、student motivation；C3（8）学术诚信与 AI 辅助写作：Academic integrity、prompt engineering、academic writing、AI governance、ai-assisted writing、authorship、agentic AI、prompt literacy；C4（7）教师发展与感知：Teacher professional development、Student perceptions、K-12 education、Pre-service teachers、instructional design、Self-efficacy、Teacher perceptions；C5（6）伦理、偏见与医疗应用：AI ethics、Algorithmic bias、clinical decision support、curriculum development、Data privacy、artificial intelligence in healthcare；C6（4）人机共创与创造力：human-ai co-creation、creativity、idea generation、design education。主题图上 C3 位于 Motor（高中心度、高密度），C2/C5 位于 Basic/transversal，C4/C6 位于 Niche；C1 按中位数规则落在“Emerging or declining”象限，但它有 10 个概念、中心度 1.33 仅略低于中位数 1.49，更像边界清晰、对外联动较少的应用型簇，不宜按象限名解读为衰退。

**演化（图 1）**：ChatGPT / GPT 份额 47.4% → 15.3%（−32.0 pp），human-computer interaction −9.1 pp，Large language models 31.8% → 25.8%（−6.0 pp），Data privacy −3.5 pp，Academic integrity −3.1 pp；上升侧 Human-AI collaboration +9.6 pp、**AI literacy 4.7% → 12.4%（+7.7 pp）**、Generative AI +7.2 pp、critical thinking +4.3 pp、Student self-regulation +3.6 pp、Intelligent tutoring systems +3.5 pp、Teacher professional development 与 cognitive offloading 各 +3.0 pp。综合两期结果可谨慎概括为：以具体工具名称为中心的话题在退潮，而以素养、高阶思维、自我调节与教师发展等“能力/过程”概念的讨论在上升；2026 占后期样本 70%，该对比应视为描述性而非预测。

![图 1　2023–24 与 2025–26 的关键词份额变化。(a) 检索/语境词；(b) 实质概念中变化最大的前 7 个上升与 7 个下降概念。](../results/figures/fig6_period_change.png)

## 6　局限、失败案例与后续改进

**局限**：（1）来源语料受三族检索与 human-AI interaction 组“仅取前 10,000 篇高被引”限制，漏掉 2025–2026 低被引新文，不能代表全部 GenAI 教育研究；（2）无摘要，只能做标题 + 关键词层面分析；（3）OpenAlex 关键词非作者关键词，27 组同义词、停用词与语境词均依赖人工判断，27 组参数下社区数 4–18、ARI 中位 0.54 说明分簇不稳；（4）2026 为残年（占 60.3%），年度增长部分来自收录扩张，英文占 98.2%；（5）主题图四象限名称只是惯例，C1 的归类暴露了中位数切分的敏感性；（6）未做被引加权、引文网络与显著性检验。

**失败案例**：先选的 khairan7 数据集虽有摘要，但 GenAI×教育命中仅 336 条、2025 年仅 22 篇且偏医学教育，年份偏差会误导趋势分析，故弃用；初版教育正则含 “learning” 造成 “Machine Learning” 主题误入（1,719→1,517，共 202 条）；初版网络采用 Kamada–Kawai 布局导致标签严重重叠，改为社区环状布局 + adjustText。**后续**：回填 OpenAlex 摘要与作者关键词；用 Leiden、多分辨率与 bootstrap 置信区间评估社区稳定性；对两期分别建图比较结构变化；对三族来源分层做敏感性分析。

## 7　参考文献、数据来源与外部代码

[1] Das Gupta, R. (2026). *Human-AI Interaction Research 2015–2026 (OpenAlex)*. Kaggle. https://www.kaggle.com/datasets/rajandasguptaml/human-ai-interaction-research-2015-2026-openalex
[2] OpenAlex (OurResearch), CC0 1.0. https://openalex.org
[3] Blondel, V. D., Guillaume, J.-L., Lambiotte, R., & Lefebvre, E. (2008). Fast unfolding of communities in large networks. *Journal of Statistical Mechanics*, P10008.
[4] Callon, M., Courtial, J.-P., & Laville, F. (1991). Co-word analysis as a tool for describing the network of interactions between basic and technological research. *Scientometrics*, 22, 155–205.
[5] van Eck, N. J., & Waltman, L. (2014). Visualizing bibliometric networks. In *Measuring Scholarly Impact* (pp. 285–320). Springer.
[6] NetworkX Developers. NetworkX（Louvain 社区 API）；adjustText. https://networkx.org；https://github.com/Phlya/adjustText

AI 使用与审查记录（5 次交互、5 个 AI 错误/不适用及修正）见 `docs/AI_USAGE.md`；测试记录见 `docs/TESTING.md`；数据与复现步骤见 `README.md`、`data/DATA.md`。
