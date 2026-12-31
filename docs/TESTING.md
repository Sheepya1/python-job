# TESTING.md — 测试记录

## 1. 运行环境与命令

- 平台：Windows 11；Python 3.13.14；pytest 9.2.0
- 依赖安装：`pip install -e ".[dev]"`
- 命令：

```bash
python -m pytest -q
# 28 passed in 15.88s
```

- 全部测试**离线**：只读取仓库内 `data/raw/works_openalex_hai_2026-11-23.csv.gz` 与 `data/sample/works_sample_200.csv`，不访问网络，不写仓库 `results/`（端到端测试使用 `tmp_path`）。

## 2. 测试清单（28 项）

### `tests/test_analyze.py`（8 项）

| 测试 | 覆盖点 |
|---|---|
| `test_adjusted_rand_index_known_values` | ARI 已知答案：相同=1、重标号=1、棋盘= -0.5；长度不等/空输入抛 `ValueError` |
| `test_document_frequency_and_selection` | 文档频次、`min_df` 纳入标志、context/concept 角色、网络词选择顺序 |
| `test_cooccurrence_cosine_known_answer` | **已知答案**：DF(A)=3, DF(B)=2, 共现=2 ⇒ cosine = 2/√6 ≈ 0.816497；Jaccard=2/3；阈值过滤 |
| `test_cooccurrence_rejects_invalid_arguments` | 非法 metric、`min_count=0`、负 `min_association`、重复关键词均抛 `ValueError` |
| `test_detect_communities_two_cliques_known_structure` | 两个三角形 + 弱桥 → Louvain 必须分成 2 个社区（seed 固定）；`resolution=0` 抛错 |
| `test_thematic_map_quadrants_known_answer` | 手工 4 簇 → Motor / Basic / Niche / Emerging 四象限；单概念簇被排除；中位数正确 |
| `test_period_comparison_known_shares` | 手工 4 篇：前后期份额 1.0→1.0、0.5→0、0→0.5，pp 差 ±50 |
| `test_negative_control_shape_and_reproducibility` | 置换检验行数 = 1+9；同 seed 结果完全可复现 |

### `tests/test_clean.py`（6 项）

| 测试 | 覆盖点 |
|---|---|
| `test_normalise_doi_and_title` | DOI 去前缀/小写；标题大小写、全角、破折号、冒号归一 |
| `test_matches_relevance_blocks_machine_learning_topics` | 教育主题正则不放过 "Multimodal Machine Learning Applications"；教育主题但无 GenAI 不放行 |
| `test_apply_filters_known_funnel_counts` | **已知答案**：16,443 → 15,517 → 1,517 → 1,424（各步排除 926 / 14,000 / 93） |
| `test_deduplicate_known_counts_and_years` | **已知答案**：删 20 条、留 1,404 条；年份 49/143/366/846；原因 ∈ {doi,title}；不允许自重复 |
| `test_deduplicate_keeps_most_cited_and_latest_year_on_ties` | 同 DOI 大小写/前缀保留被引最高；同标题同被引取较新年份 |
| `test_deduplicate_keeps_distinct_papers` | 不同 DOI/标题不会被误合并 |

### `tests/test_io.py`（7 项）

| 测试 | 覆盖点 |
|---|---|
| `test_sha256_file_known_value` | 已知答案：`sha256("abc")` |
| `test_read_works_sample_has_expected_shape` | 样例 200 行、含关键列 |
| `test_read_works_csv_missing_column_raises` | 缺列 → `DataSchemaError` |
| `test_read_works_csv_missing_file_raises` | 文件不存在 → `FileNotFoundError` |
| `test_parse_raw_keywords_cleans_and_deduplicates` | `|` 分隔、空白、空项、重复、`None` |
| `test_paper_from_row_parses_types_and_rejects_missing_fields` | 类型解析（int/bool/可选 float）；空标题/缺字段抛错 |
| `test_corpus_from_rows_reports_row_index` | 坏行报错带行号；`Corpus.year_counts()` |

### `tests/test_keywords.py`（6 项）

| 测试 | 覆盖点 |
|---|---|
| `test_normalise_merges_synonyms_and_drops_stopwords` | LLMs/GenAI/ChatGPT-4/AI ethics in education 归并；machine learning 被移除 |
| `test_normalise_handles_missing_and_duplicates` | `None`/空串/重复变体 |
| `test_role_context_versus_concept` | 语境词与实质概念角色 |
| `test_load_lexicon_rejects_conflicting_aliases` | 同一别名映射到两个 canonical → `LexiconError` |
| `test_load_lexicon_rejects_missing_groups` | 缺 `groups` → `LexiconError` |
| `test_synonym_impact_table_known_answer` | 归并前后 Top-N 对照表结构与数值 |

### `tests/test_pipeline.py`（1 项端到端）

`test_full_pipeline_on_snapshot`：在 `tmp_path` 中运行 `run_pipeline(config.example.yaml, output_root=tmp_path)`，断言：

- 原始 16,443 条、最终 1,404 条、去重 20 条、筛选后各阶段 15,517 / 1,517 / 1,424；
- 年份 `{"2023": 49, "2024": 143, "2025": 366, "2026": 846}`；
- `n_at_min_df = 55`；网络 47 节点、101 条边、9 社区（6 个 ≥2 概念）；孤立概念 = {trust in ai, cooperative learning, clinical reasoning}；模块度 = 0.4630；
- 敏感性 27 次；置换检验 `permutation_p ≤ 0.05`；
- 6 张图 PNG+PDF 与 `run_summary.json`、`run.log` 均生成。

## 3. 完整输出

```text
============================= test session starts =============================
platform win32 -- Python 3.13.14, pytest-9.2.0, pluggy-1.7.0
rootdir: ...\genai-edu-biblio
configfile: pyproject.toml
collected 28 items

tests/test_analyze.py ........                                           [ 28%]
tests/test_clean.py ......                                               [ 50%]
tests/test_io.py .......                                                 [ 75%]
tests/test_keywords.py ......                                            [ 96%]
tests/test_pipeline.py .                                                 [100%]

============================= 28 passed in 15.88s =============================
```

## 4. 覆盖的考核要求

| 作业要求 | 对应用例 |
|---|---|
| 正常输入 | 全部用例；`test_full_pipeline_on_snapshot` |
| 边界情况 | 空关键词、单概念簇、同票/同年去重、`min_df` 临界（55 个达标词） |
| 异常/非法输入 | 缺列 CSV、空标题、非法年份、未知 metric、`min_count=0`、负阈值、`resolution=0`、重复别名、缺 `groups` |
| 核心计算正确性 | cosine = 2/√6、Jaccard = 2/3、ARI = -0.5/1.0、筛选漏斗与年份分布、Louvain 两团结构、主题图象限 |
| 端到端可复现 | `test_full_pipeline_on_snapshot`（固定 seed，输出 47/101/9/0.463） |

## 5. 说明

- 报告中的“尝试过的失败/边界”也来自测试与手工核查：第一版教育正则含裸 `learning` 导致 1,719 条（后修正为 1,517，减少 202 条）；第一版网络布局标签重叠（改社区环状布局 + adjustText）。详见 `docs/AI_USAGE.md`。
- 测试不保证论文结论正确，只保证实现与预先声明的口径一致；结论的合理性见 `docs/report.md` 与 `README.md` 的局限部分。
