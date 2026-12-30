# DECLARATION.md — 原创性与 AI 使用声明

> 提交前请填写【】中的个人信息；本文件随仓库提交。

## 1. 基本信息

- 项目名称：genaiedu — 生成式 AI 教育研究的可复现文献计量工具（方向 B）
- 姓名：【提交前填写】
- 学号：【提交前填写】
- 课程：研究生 Python 程序设计（期末大作业）
- 提交日期：【提交前填写，如 2027-01-xx】
- 仓库地址：【提交前填写：GitHub / Gitee / 学校 GitLab URL】
- 最终版本：`v1.0`（commit：`git rev-parse HEAD` 或 `git describe --tags` 查看）

## 2. 原创性声明

- 本项目的选题（方向 B：文献题录分析）、关键词口径（generative AI + education/teaching）、数据源选择、分析设计与最终结论由本人负责确认；代码、测试、图表与文档初稿在 AI 编码助手辅助下完成，具体范围见第 3 节与 `docs/AI_USAGE.md`。
- 除 `docs/AI_USAGE.md` 与代码注释中注明的外部库/数据来源外，本项目未抄袭他人代码或结果；所有数字与图表均由 `python -m genaiedu run --config config.example.yaml` 从 `data/raw/works_openalex_hai_2026-11-23.csv.gz` 重新计算得到。
- 本人能够解释核心代码（`src/genaiedu/` 的筛选/去重/关键词归并/共现/主题图/稳健性模块）及主要结果与局限，并已完成一次现场改参数重跑练习（见 README 第 9 节）。
- 数据为公开 CC0 的 Kaggle/OpenAlex 题录，不含个人敏感信息或受限数据；未伪造、篡改任何数据或图表。

## 3. AI 使用声明

- 使用工具：WorkBuddy 编码助手（AI Agent，本地工作区）。
- 使用环节：需求细化、Kaggle 数据集检索/下载、代码生成与调试、测试编写、图表实现、文档与报告初稿。
- 审查与验证：
  - AI 的 5 个错误/不适用之处（其中 3 个实质性：选错底库、教育正则被 "learning" 污染、轻信数据卡）均由本人/检查流程发现并修正，记录于 `docs/AI_USAGE.md` 第 2–3 节；
  - 28 个 pytest 与已知答案断言（cosine=0.8165、筛选漏斗、ARI、主题图象限）固化了关键计算，记录于 `docs/TESTING.md`；
  - 所有报告数字均与 `results/tables/`、`run.log` 对齐，未经“AI 说合理”直接采用。
- 详细交互（5 次）与核心归属见 `docs/AI_USAGE.md`。

## 4. 外部代码与数据引用

- 数据：Das Gupta, R. (2026). *Human-AI Interaction Research 2015–2026 (OpenAlex)*. Kaggle. https://www.kaggle.com/datasets/rajandasguptaml/human-ai-interaction-research-2015-2026-openalex （CC0）；底层 OpenAlex（OurResearch，CC0）。
- 库：numpy、pandas、matplotlib、networkx（Louvain）、PyYAML、adjustText、pytest；算法：Salton cosine、Louvain、Callon thematic map、Adjusted Rand Index（实现见 `src/genaiedu/analyze.py`）。
- 本文与图表由本仓库代码生成，无手工修改的结果图。

签名：【提交前手写/电子签名】   日期：【提交前填写】
