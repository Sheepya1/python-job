# 文件清单：每个文件做什么、为什么需要它

本文件逐个说明仓库中每个文件的用途、存在理由，以及它对应作业要求中的哪一条。所有结果文件都由
`python -m genaiedu run --config config.example.yaml` 从 `data/raw/` 的快照自动重新生成，不含手工改过的图或表。

## 1. 根目录

| 文件 | 作用 | 说明 / 为什么需要 |
|---|---|---|
| `README.md` | 项目说明：研究问题、数据来源与许可、目录结构、安装、运行、复现、输出文件、主要结果、已知限制、FAQ、AI 说明位置 | 作业要求 README 至少含 9 项内容，逐条对应 |
| `pyproject.toml` | 包定义（`genaiedu` 1.0.0）、`requires-python = ">=3.10"`、运行依赖（numpy/pandas/matplotlib/networkx/PyYAML/adjustText）与 `dev` 依赖（pytest/scipy）、pytest 配置 | 作业要求提交规范的依赖说明；`pip install -e ".[dev]"` 即可 |
| `config.example.yaml` | 唯一运行配置：`seed: 42`、输入输出路径、`min_df: 20`、共现参数（cosine / min_count 3 / min_association 0.08 / resolution 1.0）、敏感性三组取值、200 次置换、300 dpi | 作业要求“配置文件管理参数、不硬编码绝对路径、随机过程固定种子”；改这里可现场改参数 |
| `DECLARATION.md` | 原创性与 AI 使用声明：姓名/学号/日期、仓库地址、核心归属、AI 使用范围 | 作业要求声明哪些由本人完成、哪些由 AI 辅助 |
| `.gitignore` | 排除 `.venv/`、`__pycache__/`、`.pytest_cache/`、`*.egg-info/`、`.env`、`kaggle.json`、`*.local.yaml` 等 | 作业要求不得提交虚拟环境、缓存、密钥；`data/raw/` 只放行李的压缩快照与 `META.json` |

## 2. `configs/` — 口径与词典（全部为 YAML，可审查）

| 文件 | 作用 | 说明 / 为什么需要 |
|---|---|---|
| `configs/queries.yaml` | 数据源三条原始检索式及条数、年份窗口 2023–2026、GenAI 正则、教育主题正则、允许的 5 种文献类型、去重策略 | 把“为什么这 1,404 篇算数”固定成可复核的规则；教育正则故意不含裸 `learning`（防止 Machine Learning 主题混入） |
| `configs/synonyms.yaml` | 27 组同义词、108 个别名（如 GPT-3/3.5/4/4o → `ChatGPT / GPT`；10 种写法 → `AI in education`） | OpenAlex 关键词写法不统一；不归并同一概念会被拆散；归并前后 Top20 对照是验证证据 |
| `configs/stopwords.yaml` | `removed`（8 个泛词，如 machine learning、usability）与 `context_terms`（8 个检索/语境词，如 Generative AI、large language models） | 泛词无区分度；语境词若留在网络里会把所有社区连成一团，故只在频次表中出现 |

## 3. `data/` — 数据与数据说明

| 文件 | 作用 | 说明 / 为什么需要 |
|---|---|---|
| `data/DATA.md` | 数据来源与许可（CC0）、三条检索式、44 列字段说明、缺失值策略、排除类型、去重规则、关键词清洗、语料画像、使用限制 | 作业必交 `DATA.md`：清洗、缺失处理、排除记录、使用限制 |
| `data/raw/works_openalex_hai_2026-11-23.csv.gz` | 原始快照：16,443 条 OpenAlex 题录 × 44 列，gzip 压缩（约 3.9 MB） | 保证离线可复现；原始 14.8 MB CSV 压到 3.9 MB 后随仓库提交 |
| `data/raw/META.json` | Kaggle 数据集地址、抓取日期、许可、行列数、源文件与压缩包的 sha256 | 提供校验值；每次运行先用 sha256 校验快照 |
| `data/sample/works_sample_200.csv` | 从原始快照随机抽 200 行的小样例（seed=42） | 作业要求“原始大文件提供小样例”，便于快速看字段 |

## 4. `src/genaiedu/` — 源代码（8 个模块，按数据流分层）

| 模块 | 作用 | 关键函数 / 为什么这样设计 |
|---|---|---|
| `__init__.py` | 包声明与版本号 `1.0.0` | 供 `--version` 与 `run_summary.json` 使用 |
| `__main__.py` | 命令行入口：`python -m genaiedu run --config config.example.yaml`（可加 `--output`）、`--version` | 作业要求明确的程序入口与服务码返回 |
| `models.py` | `Paper`（冻结 dataclass，`from_row` 解析字段）、`Corpus`（过滤、计数、迭代）、`DataSchemaError` 与类型转换函数 | 作业要求“至少一个自定义类或数据结构抽象”；把脏数据校验集中在入口 |
| `io.py` | `sha256_file`、`load_yaml`、`read_works_csv`（自动识别 gzip、缺列/缺文件报错）、`write_csv`、`write_json` | 所有 I/O 集中一处，便于测试；不联网 |
| `clean.py` | 评分/去重规则：`FilterRules.from_yaml`、`normalise_doi`、`normalise_title`、`matches_relevance`、`apply_filters`（三阶段计数）、`deduplicate`（按 DOI/标题、保留被引最高并留明细） | 方向 B 的“去重与字段清洗”；分阶段计数直接产出筛选漏斗 |
| `keywords.py` | `split_raw_keywords`、`KeywordLexicon`（归一、角色）、`load_lexicon`（冲突别名抛 `LexiconError`）、`normalise_corpus_keywords` | 关键词归并与 concept/context 角色划分，是后续所有统计的基础 |
| `analyze.py` | 年度与类型计数、主题画像、文档频次、网络选词、关键词×年、两期对比、余弦共现、建图、Louvain 社区、社区指标、主题图（中位数四象限）、ARI、27 组敏感性、200 次置换负对照、同义词影响 | 每个函数对应一个研究问题；ARI/置换/敏感性是“正确性验证”的硬材料 |
| `viz.py` | 统一样式（色盲安全配色、去上/右边框、英文标注、300 dpi）、`_save`（PNG+PDF）、6 个绘图函数（含社区环状布局 + adjustText 防重叠） | 输出论文风格图；图只从结果表重绘，改样式不用重跑清洗 |
| `pipeline.py` | `run_pipeline(config)`：读配置 → 日志 → 校验快照 → 筛选 → 去重 → 关键词归一 → 各项分析 → 绘图 → 写表与 `run_summary.json` | 把“输入 → 清洗 → 分析 → 图表汇总”串成一条可复现流程，CLI 与测试共用 |

## 5. `scripts/` 与 `tests/` — 过程脚本与自动化测试

| 文件 | 作用 | 说明 / 为什么需要 |
|---|---|---|
| `scripts/write_git_history.py` | 调用 `git log --oneline --graph --decorate --all` 与 `git branch -vv`，生成 `docs/GIT_HISTORY.md` | 作业要求提交 GIT_HISTORY；脚本化保证可重新生成 |
| `tests/conftest.py` | pytest 共享夹具：定位 `src`、加载 `FilterRules` / `KeywordLexicon`、读原始快照、合成小语料 | 测试离线、路径统一 |
| `tests/test_io.py`（7 项） | 读 gzip CSV、schema 校验、sha256 已知值、写 CSV/JSON、缺列/缺文件报错 | 正常 + 异常输入 |
| `tests/test_clean.py`（6 项） | DOI/标题归一、Machine Learning 主题不得漏入、漏斗已知答案（16,443→15,517→1,517→1,424）、去重计数与保留规则 | 核心规则 + 已知答案 |
| `tests/test_keywords.py`（6 项） | 同义词归并、缺失/重复处理、context/concept 角色、冲突别名与缺 `groups` 抛 `LexiconError`、synonym impact 已知值 | 归并逻辑 + 异常输入 |
| `tests/test_analyze.py`（8 项） | **已知答案**：cosine = 2/√6 ≈ 0.816497、Jaccard 2/3、ARI 棋盘格 −0.5、两团 Louvain 必分 2 社区、手工四簇主题图象限、前后期份额 ±50pp；非法参数抛 `ValueError`；置换可复现 | 作业要求“至少一项核心计算结果的正确性” |
| `tests/test_pipeline.py`（1 项） | 在 `tmp_path` 上对真实快照跑端到端 `run_pipeline`，断言 1,404 条、年份分布、47 节点/101 边/9 社区/Q=0.4630、27 组敏感性、6 张图全部生成 | 端到端回归，保证模块拼起来仍正确 |

运行：`python -m pytest -q` → **28 passed**。

## 6. `results/` — 运行结果（由代码生成，不手工修改）

| 路径 | 作用 | 主要内容 |
|---|---|---|
| `results/run.log` | 关键运行日志 | 版本、种子、快照 sha256、各阶段数量、去重、网络指标、负对照、耗时（约 12 秒） |
| `results/tables/screening_flow.csv` | 五步筛选漏斗 | 16,443 → 15,517 → 1,517 → 1,424 → 1,404 |
| `results/tables/removed_duplicates.csv` | 去重剔除明细 | 20 条记录及各自保留对象、原因（均为标题重复） |
| `results/tables/corpus_filtered.csv` | 最终语料（21 列，可二次分析） | 1,404 行 |
| `results/tables/yearly_counts.csv`、`yearly_type_counts.csv`、`topic_profile.csv` | 年度量、年度×类型、主要 OpenAlex 主题 | 49/143/366/846；类型构成；47.3% AI in Education 等 |
| `results/tables/keyword_frequency.csv` | 3,768 个归并后关键词 | DF、份额、是否达阈值、角色（concept/context） |
| `results/tables/synonym_impact_top20.csv` | 同义词归并前后 Top 20 对照 | 归并效果的验证证据 |
| `results/tables/keyword_year.csv` | 55 个达标关键词的逐年计数与份额 | 热力图数据源 |
| `results/tables/period_comparison.csv` | 2023–24 vs 2025–26 份额与百分点差 | ChatGPT/GPT −32.05pp、AI literacy +7.69pp 等 |
| `results/tables/cooccurrence_edges.csv` | 101 条共现边 | 每对词的共现次数与余弦值 |
| `results/tables/cluster_summary.csv` | 9 个 Louvain 社区 | 成员、DF 和、密度、中心度、标签（6 个 ≥2 概念） |
| `results/tables/thematic_map.csv` | 主题图 | 6 个社区的密度/中心度、中位数、四象限归属 |
| `results/tables/sensitivity.csv` | 27 组参数敏感性 | 节点/边/簇/模块度/ARI |
| `results/tables/negative_control.csv` | 负对照（置换 200 次） | 观测与零分布的 \|Δpp\| 统计 |
| `results/tables/run_summary.json` | 机器可读汇总 | 版本、参数、计数、网络指标、稳健性结论 |
| `results/figures/fig1_corpus_overview`（png+pdf） | 图 1 | 筛选漏斗 + 年度堆叠柱（2026 斜纹标注残年） |
| `results/figures/fig2_top_keywords`（png+pdf） | 图 2 | Top 20 关键词条形图（标注 context 角色） |
| `results/figures/fig3_cooccurrence_network`（png+pdf） | 图 3 | 47 概念共现网络（社区环状布局、孤立概念单列） |
| `results/figures/fig4_thematic_map`（png+pdf） | 图 4 | 主题图（中位数四象限） |
| `results/figures/fig5_concept_evolution_heatmap`（png+pdf） | 图 5 | 概念×年份份额热力图 |
| `results/figures/fig6_period_change`（png+pdf） | 图 6 | 两期份额变化（上升/下降对照） |

## 7. `docs/` 与 `defense/` — 报告、过程材料与答辩

| 文件 | 作用 | 说明 |
|---|---|---|
| `docs/report.md` | 两页报告源文（Markdown） | 7 节：问题 / 数据 / 方法 / 验证 / 结果 / 局限与失败案例 / 参考文献 |
| `docs/report.docx` | 报告的 Word 版（由 `report.md` 排版生成） | 提交时用 Word 另存 PDF；已核对 2 页 |
| `docs/report.pdf` | 提交用 PDF（2 页） | 由 Word 导出，`report.docx` 改动后需重新导出 |
| `docs/TESTING.md` | 测试记录 | 运行命令、28 项清单、完整 pytest 输出、与考核要求的对应 |
| `docs/AI_USAGE.md` | AI 使用与审查记录 | 工具与用途、5 次关键交互、5 个 AI 错误/不适用及修正、核心归属、帮助与风险 |
| `docs/GIT_HISTORY.md` | Git 过程记录 | `git log --oneline --graph --decorate --all`、分支状态、提交说明表 |
| `docs/FILES.md` | 本文件 | 逐文件说明作用与存在理由（即仓库中的“文件导览”） |
| `defense/genai-edu_答辩_5页.pptx` | 可选答辩演示（5 页） | 封面 / 研究问题与筛选漏斗 / 共现社区 / 两期演化 / 证据、局限与现场改参数 |

## 8. 不会进入仓库的内容（见 `.gitignore`）

- `.venv/`（虚拟环境）、`__pycache__/`、`.pytest_cache/`、`src/genaiedu.egg-info/`：均为本地缓存或安装产物，克隆后重新安装即可。
- `.env`、`kaggle.json`、`*.local.yaml`：可能含凭据，禁止入库；本项目本身也不需要任何密钥或联网。
- 原始未压缩 CSV（14.8 MB）：用 `data/raw/*.csv.gz` 与 `META.json` 的 sha256 替代；需要原始文件可按 `data/DATA.md` 的步骤从 Kaggle 下载并核对。

## 9. 重新生成全部结果的命令

```bash
python -m venv .venv
.venv/Scripts/python.exe -m pip install -e ".[dev]"
.venv/Scripts/python.exe -m genaiedu run --config config.example.yaml   # 约 12 秒
.venv/Scripts/python.exe -m pytest -q                                   # 28 passed
```

输出会覆盖 `results/` 下同名文件；数字应与提交版本一致（`git checkout v1.0 -- results/` 可还原）。
