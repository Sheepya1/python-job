# GIT_HISTORY.md — Git 过程记录

- 项目：`genai-edu-biblio`（方向 B：生成式 AI 教育研究的文献计量分析）
- 生成时间：2026-12-31 13:43（本地时间）
- 生成时 HEAD：`7c37dae`；提交总数（不含本文件对应的提交）：**26**
- 当前 `git describe --tags --always`：`v1.0-1-g7c37dae`

> 本文件由 `scripts/write_git_history.py` 在 `v1.0` 标签创建**之前**生成；因此在下面的历史里还看不到
> 本文件自身的提交和 `v1.0` 标签。提交本文件后执行 `git tag -a v1.0 ...`，在仓库中运行
> `git log --oneline --graph --decorate --all` 即可看到 `(HEAD -> main, tag: v1.0)`。

## 1. `git log --oneline --graph --decorate --all`

```text
* 7c37dae (HEAD -> main) docs: add file-by-file guide and record repository URL
* 7053e17 (tag: v1.0) docs: refresh git history after the review fixes
* 85ce84f docs: correct the learning-leak counts and table totals
* 1a4ef14 fix: document previously undocumented helper functions
* a39b566 docs: refresh git history after filling author details
* b440e4a docs: fill in author name and student id
* 0258b22 docs: add exported git history for v1.0
*   a94925d merge: integrate documentation and two-page report
|\  
| * 4bace29 (feat/docs-report) docs: add declaration, two-page report (md/docx/pdf) and history script
| * d3291aa docs: add five-page defense deck
| * 0bfce8f docs: add AI usage log with five interactions and reviewed mistakes
| * 88de192 docs: add test record for the 28-test suite
| * f5d491a docs: add DATA.md with screening funnel, field notes and limits
| * ea7e179 docs: add README with provenance, usage and key results
|/  
*   3af21e9 merge: integrate tests and v1.0 results
|\  
| * abe0b45 (feat/tests-results) results: add 1,404-paper tables, six figures and run log
| * 58048ec test: add 28 offline tests incl. known-answer and end-to-end checks
|/  
*   1bd8d0c merge: integrate analysis, figures and CLI pipeline
|\  
| * d681e6d (feat/analysis-pipeline) feat: wire end-to-end CLI pipeline with logging and summaries
| * ee14b4c feat: add six paper-style matplotlib figures (PNG + PDF)
| * 0b6754d feat: add trend, co-occurrence, Louvain and robustness analyses
|/  
* 272ccd1 feat: add keyword split, synonym mapping and stop-word handling
* 8336e27 feat: add year/relevance/type screening and DOI/title deduplication
* 6599b07 feat: add Paper and Corpus models with validated snapshot I/O
* b438f7f data: add CC0 Kaggle/OpenAlex snapshot, metadata and 200-row sample
* 97c8eb6 chore: scaffold package, config and screening lexicon
```

## 2. 分支状态（`git branch -vv`）

```text
feat/analysis-pipeline d681e6d feat: wire end-to-end CLI pipeline with logging and summaries
  feat/docs-report       4bace29 docs: add declaration, two-page report (md/docx/pdf) and history script
  feat/tests-results     abe0b45 results: add 1,404-paper tables, six figures and run log
* main                   7c37dae docs: add file-by-file guide and record repository URL
```

## 3. 标签（`git tag -n`）

```text
v1.0            v1.0: reproducible GenAI-education bibliometric pipeline, results and report (commit 7053e17)
```

## 4. 提交清单（时间正序）

| commit | 日期 | 提交信息 |
|---|---|---|
| 97c8eb6 | 2026-12-30 | chore: scaffold package, config and screening lexicon |
| b438f7f | 2026-12-30 | data: add CC0 Kaggle/OpenAlex snapshot, metadata and 200-row sample |
| 6599b07 | 2026-12-30 | feat: add Paper and Corpus models with validated snapshot I/O |
| 8336e27 | 2026-12-30 | feat: add year/relevance/type screening and DOI/title deduplication |
| 272ccd1 | 2026-12-30 | feat: add keyword split, synonym mapping and stop-word handling |
| 0b6754d | 2026-12-30 | feat: add trend, co-occurrence, Louvain and robustness analyses |
| ee14b4c | 2026-12-30 | feat: add six paper-style matplotlib figures (PNG + PDF) |
| d681e6d | 2026-12-30 | feat: wire end-to-end CLI pipeline with logging and summaries |
| 1bd8d0c | 2026-12-30 | merge: integrate analysis, figures and CLI pipeline |
| 58048ec | 2026-12-30 | test: add 28 offline tests incl. known-answer and end-to-end checks |
| abe0b45 | 2026-12-30 | results: add 1,404-paper tables, six figures and run log |
| 3af21e9 | 2026-12-30 | merge: integrate tests and v1.0 results |
| ea7e179 | 2026-12-30 | docs: add README with provenance, usage and key results |
| f5d491a | 2026-12-30 | docs: add DATA.md with screening funnel, field notes and limits |
| 88de192 | 2026-12-30 | docs: add test record for the 28-test suite |
| 0bfce8f | 2026-12-30 | docs: add AI usage log with five interactions and reviewed mistakes |
| d3291aa | 2026-12-30 | docs: add five-page defense deck |
| 4bace29 | 2026-12-30 | docs: add declaration, two-page report (md/docx/pdf) and history script |
| a94925d | 2026-12-30 | merge: integrate documentation and two-page report |
| 0258b22 | 2026-12-30 | docs: add exported git history for v1.0 |
| b440e4a | 2026-12-31 | docs: fill in author name and student id |
| a39b566 | 2026-12-31 | docs: refresh git history after filling author details |
| 1a4ef14 | 2026-12-31 | fix: document previously undocumented helper functions |
| 85ce84f | 2026-12-31 | docs: correct the learning-leak counts and table totals |
| 7053e17 | 2026-12-31 | docs: refresh git history after the review fixes |
| 7c37dae | 2026-12-31 | docs: add file-by-file guide and record repository URL |

## 5. 工作流说明

- 分支策略：`main` 仅接收通过 `--no-ff` 合并的提交；功能分支 `feat/analysis-pipeline`（分析、图表、CLI）、`feat/tests-results`（测试与全量结果）、`feat/docs-report`（文档与报告）分别开发后合并，历史中保留分叉与合并拓扑。
- 提交粒度：每条提交只做一件事（配置/数据/模型/清洗/关键词/分析/绘图/CLI/测试/结果/文档），提交信息说明“改了什么、为什么改”。
- `.gitignore` 排除了 `.venv/`、`__pycache__/`、`*.egg-info/`、`.pytest_cache/`、`.env`、`kaggle.json` 等；原始快照以 3.9 MB 的 `.csv.gz` 形式入库，未提交 14.83 MB 未压缩 CSV 与虚拟环境。

## 6. 干净目录复现检查

```bash
git clone <仓库地址> genai-edu-biblio
cd genai-edu-biblio
python -m venv .venv
# Windows: .venv\Scripts\python.exe ；Linux/macOS: .venv/bin/python
.venv/Scripts/python.exe -m pip install -e ".[dev]"
.venv/Scripts/python.exe -m genaiedu run --config config.example.yaml
.venv/Scripts/python.exe -m pytest -q
```

预期：约 12 秒完成；`results/tables/run_summary.json` 显示 1,404 篇、47 个网络节点、101 条边、9 个社区、Q=0.463；
测试 28 项全部通过。
