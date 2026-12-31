# DATA.md — 数据来源、字段与处理说明

## 1. 数据来源与引用

- **Kaggle 数据集**：`rajandasguptaml/human-ai-interaction-research-2015-2026-openalex`
  - URL：https://www.kaggle.com/datasets/rajandasguptaml/human-ai-interaction-research-2015-2026-openalex
  - 文件：`works.csv`（16,443 行 × 44 列，14.83 MB）；`keywords.csv`、`topics.csv` 等未使用
  - 构建/快照日期：**2026-11-23**；下载日期：**2026-12-30**（通过 Kaggle 公共下载接口 `https://www.kaggle.com/api/v1/datasets/download/<owner>/<slug>`）
  - 许可：**CC0 1.0**（OpenAlex 元数据为 CC0；Kaggle 编译者亦声明 CC0）
  - 引用：Das Gupta, R. (2026). *Human-AI Interaction Research 2015–2026 (OpenAlex)*. Kaggle.
  - 底层来源：OpenAlex（OurResearch，CC0 1.0）
- **随仓库快照**：`data/raw/works_openalex_hai_2026-11-23.csv.gz`
  - sha256（gzip 文件）：`2544d8e01a5139e3c8f18a02c4ef9b71520a03105ec635eab1698bfee8fcc4fe`
  - sha256（原始解压 `works.csv`）：`d9ce5d87971015d68386a21e5be71452250d5522716997ba9f7a338d1ac6e154`
  - 元信息：`data/raw/META.json`
- **小样本**：`data/sample/works_sample_200.csv`（从原始 16,443 行中按 `seed=42` 随机抽取 200 行，保留全部 44 列，仅用于测试/演示）

### 原始数据集的三条 OpenAlex 检索式（`configs/queries.yaml` 的 `source_queries`）

| 查询组 | 检索表达式 | 数据集内条数 | 备注 |
|---|---|---:|---|
| `human_ai_interaction` | `"human-AI interaction" OR "human-AI collaboration" OR "human-AI teaming" OR "human-AI co-creation"` | 10,000 | **仅取 19,512 条命中中被引最高的 10,000 条**（来源方分页限制），长尾（多为 2025–2026 低被引）缺失 |
| `human_centered_ai` | `"human-centered AI" OR "human-centred AI" OR "human-centered artificial intelligence" OR "human-centred artificial intelligence"` | 4,383 | 完整 |
| `hci_llm` | `("human-computer interaction" OR "human computer interaction" OR HCI) AND ("large language model(s)" OR LLM(s) OR "generative AI" OR ChatGPT)` | 2,469 | 完整 |

> 三条检索的并集（按 OpenAlex work id 去重）为 16,443 条（与来源数据集 README 一致）。
> **这不是全部 GenAI×教育文献**，而是“人机交互 / 以人为中心 AI / HCI×LLM”文献中的教育子集；结论只能在该范围内解释。

## 2. 字段说明（`works.csv` 主要 44 列）

| 字段 | 含义 | 本项目用途 |
|---|---|---|
| `openalex_id` | OpenAlex work id | 主键、去重时保留对象的标识 |
| `doi` | DOI（35 条空） | 归一化后用于去重（本项目最终语料未出现 DOI 重复，20 条重复均为标题重复） |
| `title` | 标题 | 相关性判断（GenAI 词）+ 去重（标题规范化） |
| `publication_year` | 发表年份 | 年份筛选（2023–2026）、年度趋势 |
| `publication_date` | 精确日期 | 仅保留字段，不参与统计 |
| `type` | 文献类型 | 类型白名单：article / conference-paper / preprint / review / book-chapter |
| `language` | 语言 | 描述统计（英文 1,379 / 1,404） |
| `venue` / `publisher` | 期刊/会议、出版方 | 描述统计（740 个非空来源） |
| `primary_topic`、`subfield`、`field` | OpenAlex 主题与学科 | **教育相关性**只在 `primary_topic` 上判断；主题分布 |
| `keywords` | OpenAlex 关键词，`|` 分隔（约 8 个/篇） | 核心分析对象（拆分→归并→DF→共现） |
| `n_authors`、`first_author`、`countries` | 作者数与国家 | 仅保留/描述 |
| `is_oa`、`cited_by_count`、`fwci`、`landing_page_url`、`query_groups` | 开放获取、引用、FWCI、链接、来源检索组 | 描述统计与留档；未做被引加权 |
| 其余列 | `concepts`、`type_crossref`、`venue_*` 等 | 保留在原始快照，不进入分析 |

**原始数据不包含摘要和全文**（来源 README 明确说明）。

## 3. 处理流程（与 `python -m genaiedu run --config config.example.yaml` 完全一致）

| 步骤 | 规则 | 输入 → 输出 | 排除数 |
|---|---|---|---:|
| 0 | 原始 Kaggle/OpenAlex 快照 | 16,443 | — |
| 1 | `publication_year ∈ [2023, 2026]` | 16,443 → 15,517 | 926 |
| 2 | **GenAI × 教育**：`(title 或 keywords 命中 GenAI 正则) AND (primary_topic 命中教育正则)` | 15,517 → 1,517 | 14,000 |
| 3 | 类型白名单 `{article, conference-paper, preprint, review, book-chapter}` | 1,517 → 1,424 | 93 |
| 4 | 去重：DOI 小写规范化 + 标题小写去标点；按 `cited_by_count` 降序、`year` 降序、`openalex_id` 升序保留首条 | 1,424 → **1,404** | 20 |

- GenAI 正则（`configs/queries.yaml`）：`generative ai / generative artificial intelligence / genai / large language model(s) / llm(s) / chatgpt / gpt-1..5 / gemini / claude / copilot / llama / chatbot(s)`（大小写不敏感）。
- 教育主题正则：`educat / teaching / teacher / tutor / curricul / pedagog / classroom / academic / EFL / ESL / school / universit / MOOC / student`；**刻意不含裸 `learning`**，避免 `Multimodal Machine Learning Applications`（93 条）、`Adversarial Robustness in Machine Learning`（41 条）、`Machine Learning in Materials Science`（15 条）等误入（AI 第一版错误，见 `docs/AI_USAGE.md`）。
- **被类型排除的 93 条**：dataset 26、editorial 20、dissertation 20、book 7、other 6、conference-abstract 5、study-registration 4、letter 2、report 2、data-paper 1。
- 去重剔除的 20 条：**均为标题规范化后重复**（DOI 未出现重复）；保留被引最高版本。示例：*Supermind Ideator*、*The Conversational Exam*、*A metacognitive approach to learning and performance in human-AI interaction* 等。明细见 `results/tables/removed_duplicates.csv`。

## 4. 关键词清洗与归并

- 原始关键词：`|` 分隔 → 小写、合并空白、去重；最终 1,404 篇原始关键词共 **3,865** 个不同写法（其中 1 篇原始记录本身没有关键词）。
- 同义词归并：`configs/synonyms.yaml` 的 **27 组**规则、**108 个别名**（共 135 种写法），例如：
  - `Generative AI` ← genai, generative artificial intelligence
  - `Large language models` ← large language model, llm, llms, generative large language models
  - `ChatGPT / GPT` ← chatgpt, chatgpt-4, chatgpt-3.5, gpt-3.5, gpt-4, gpt-4o, gpt-3, gpt-4.1, gpt-5
  - `AI in education` ← generative ai in education, artificial intelligence in education, ai in teaching, generative ai in higher education, …（10 个别名）
  - `AI ethics` 等（完整见 YAML）
- 移除词（`stopwords.yaml` 的 `removed`，8 个）：`artificial intelligence`、`machine learning`、`natural language processing`、`research trends`、`usability`、`user experience`、`technology acceptance`、`artificial intelligence adoption`。
- 语境词（`context_terms`，8 个）：归并后的 `Generative AI`、`Large language models`、`ChatGPT / GPT`、`AI in education`、`Human-AI collaboration`、`human-ai interaction`、`human-centered ai`、`human-computer interaction`——保留在频次表（`role=context`），但**不参加共现网络**，避免检索词/领域泛词支配社区结构。
- 结果：归并后 **3,768** 个关键词；DF ≥ 20 的有 **55** 个；其中 47 个 `concept` 进入网络。

## 5. 最终语料画像（`results/tables/corpus_filtered.csv`）

- 1,404 篇；年份 2023: **49** / 2024: **143** / 2025: **366** / 2026: **846**（2026 截至 2026-11-23，为残年）。
- 类型：article 798、conference-paper 320、preprint 156、review 66、book-chapter 64。
- 语言：en 1,379、it 6、id 5、es 3、vi 2；开放获取 1,062（75.6%）；有 DOI 1,369（97.5%）。
- 非空来源期刊/会议 740 个；Top（简写）：arXiv 61、Zenodo 47、LNCS 43、SSRN 22、CCIS 18、Frontiers in Psychology 17。
- 缺失字段（最终语料）：`doi` 35、`venue` 27、`publisher` 200、`keywords` 1、`first_author` 6、`countries` 213、`fwci` 156；均按缺失保留，未用 0 填充。

## 6. 使用限制

1. 来源语料本身受三族检索限制，且 `human_ai_interaction` 组只取高被引前 10,000 条；结论不能外推到全部 GenAI 教育研究。
2. 无摘要：只能做标题 + OpenAlex 关键词 + 主题层面的分析。
3. 关键词为 OpenAlex 算法关键词而非作者关键词；同义词表和语境词/停用词表是人工判断，换表会改变频次与网络。
4. 2026 为不完整年份；不同年份的收录与检索覆盖不同，年度对比需谨慎。
5. 商业/非英语期刊覆盖不足（英文占 98.2%）；预印本与会议论文占比不低。
6. 未做引文网络与被引加权（来源数据的引用计数来自 OpenAlex，跨年可比性有限）。

## 7. 再分发与合规

- 数据为 CC0，可随仓库再分发；仓库内只保留 **gzip 压缩快照（3.9 MB）** 而不是 14.83 MB 原文；未包含任何个人信息、账号、密钥或受限数据。
- 若需重新获取原始文件：在 Kaggle 数据集页面下载 `works.csv`，或使用 `https://www.kaggle.com/api/v1/datasets/download/rajandasguptaml/human-ai-interaction-research-2015-2026-openalex`，解压后核对上面的 sha256，再（可选）重新压缩为 `csv.gz`。
