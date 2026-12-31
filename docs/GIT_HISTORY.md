# GIT_HISTORY.md — Git 过程记录

- 项目：`genai-edu-biblio`（方向 B：生成式 AI 教育研究的文献计量分析）
- 生成时间：2026-12-31 13:56（本地时间）
- 生成时 HEAD：`da7f649`；提交总数（不含本文件对应的提交）：**27**
- 当前 `git describe --tags --always`：`da7f649`

> 本文件由 `scripts/write_git_history.py` 在 `v1.0` 标签创建**之前**生成；因此在下面的历史里还看不到
> 本文件自身的提交和 `v1.0` 标签。提交本文件后执行 `git tag -a v1.0 ...`，在仓库中运行
> `git log --oneline --graph --decorate --all` 即可看到 `(HEAD -> main, tag: v1.0)`。

## 1. `git log --oneline --graph --decorate --all`

```text
* da7f649 (HEAD -> main, origin/main) 文档: 添加文件导览后刷新 Git 历史
* a2c2a55 文档: 添加逐文件导览并登记仓库地址
* 3b0513c 文档: 复核修正后刷新 Git 历史
* 35ef354 文档: 更正 learning 泄漏的计数与表格总数
* 6c9169d 修复: 为原先没有文档字符串的函数补写 docstring
* 76e8170 文档: 填写作者信息后刷新 Git 历史
* 27bc8f9 文档: 填写作者姓名与学号
* 60ade83 文档: 加入 v1.0 的 Git 历史导出
*   ab667ce 合并: 合入文档与两页报告
|\  
| * 496c456 (feat/docs-report) 文档: 添加原创性声明、两页报告（md/docx/pdf）与历史生成脚本
| * 136e8f2 文档: 添加 5 页答辩演示
| * 58d217a 文档: 添加 AI 使用记录（5 次交互与已复核的错误）
| * 9172028 文档: 添加 28 项测试的测试记录
| * f062284 文档: 添加 DATA.md，说明筛选漏斗、字段含义与使用限制
| * f2c7e76 文档: 添加 README，写明数据来源、用法与主要结果
|/  
*   405f721 合并: 合入测试与 v1.0 结果
|\  
| * bad5bee (feat/tests-results) 结果: 加入 1,404 篇语料的表格、6 张图与运行日志
| * 1088d4d 测试: 添加 28 个离线测试，包含已知答案与端到端检查
|/  
*   3e4086f 合并: 合入分析、绘图与命令行流水线
|\  
| * 87a6b46 (feat/analysis-pipeline) 功能: 串起端到端命令行流水线，含日志与汇总
| * 39f7c7a 功能: 添加 6 张论文风格 matplotlib 图表（PNG + PDF）
| * d41a9a8 功能: 添加年度趋势、共现网络、Louvain 社区与稳健性分析
|/  
* e944064 功能: 添加关键词拆分、同义词归并与停用词处理
* 33d563a 功能: 添加年份/相关性/类型筛选与 DOI/标题去重
* 270ff06 功能: 添加 Paper / Corpus 数据模型与带校验的快照读写
* 085f8ce 数据: 加入 CC0 的 Kaggle/OpenAlex 快照、元信息与 200 行样例
* 147ca7f 构建: 搭建包结构、配置与筛选词典
* 1a481af (tag: v1.0) docs: refresh git history after adding the file guide
* 7c37dae docs: add file-by-file guide and record repository URL
* 7053e17 docs: refresh git history after the review fixes
* 85ce84f docs: correct the learning-leak counts and table totals
* 1a4ef14 fix: document previously undocumented helper functions
* a39b566 docs: refresh git history after filling author details
* b440e4a docs: fill in author name and student id
* 0258b22 docs: add exported git history for v1.0
*   a94925d merge: integrate documentation and two-page report
|\  
| * 4bace29 docs: add declaration, two-page report (md/docx/pdf) and history script
| * d3291aa docs: add five-page defense deck
| * 0bfce8f docs: add AI usage log with five interactions and reviewed mistakes
| * 88de192 docs: add test record for the 28-test suite
| * f5d491a docs: add DATA.md with screening funnel, field notes and limits
| * ea7e179 docs: add README with provenance, usage and key results
|/  
*   3af21e9 merge: integrate tests and v1.0 results
|\  
| * abe0b45 results: add 1,404-paper tables, six figures and run log
| * 58048ec test: add 28 offline tests incl. known-answer and end-to-end checks
|/  
*   1bd8d0c merge: integrate analysis, figures and CLI pipeline
|\  
| * d681e6d feat: wire end-to-end CLI pipeline with logging and summaries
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
feat/analysis-pipeline 87a6b46 功能: 串起端到端命令行流水线，含日志与汇总
  feat/docs-report       496c456 文档: 添加原创性声明、两页报告（md/docx/pdf）与历史生成脚本
  feat/tests-results     bad5bee 结果: 加入 1,404 篇语料的表格、6 张图与运行日志
* main                   da7f649 [origin/main] 文档: 添加文件导览后刷新 Git 历史
```

## 3. 标签（`git tag -n`）

```text
v1.0            v1.0: reproducible GenAI-education bibliometric pipeline, results, report and file guide (commit 1a481af)
```

## 4. 提交清单（时间正序）

| commit | 日期 | 提交信息 |
|---|---|---|
| 147ca7f | 2026-12-30 | 构建: 搭建包结构、配置与筛选词典 |
| 085f8ce | 2026-12-30 | 数据: 加入 CC0 的 Kaggle/OpenAlex 快照、元信息与 200 行样例 |
| 270ff06 | 2026-12-30 | 功能: 添加 Paper / Corpus 数据模型与带校验的快照读写 |
| 33d563a | 2026-12-30 | 功能: 添加年份/相关性/类型筛选与 DOI/标题去重 |
| e944064 | 2026-12-30 | 功能: 添加关键词拆分、同义词归并与停用词处理 |
| d41a9a8 | 2026-12-30 | 功能: 添加年度趋势、共现网络、Louvain 社区与稳健性分析 |
| 39f7c7a | 2026-12-30 | 功能: 添加 6 张论文风格 matplotlib 图表（PNG + PDF） |
| 87a6b46 | 2026-12-30 | 功能: 串起端到端命令行流水线，含日志与汇总 |
| 3e4086f | 2026-12-30 | 合并: 合入分析、绘图与命令行流水线 |
| 1088d4d | 2026-12-30 | 测试: 添加 28 个离线测试，包含已知答案与端到端检查 |
| bad5bee | 2026-12-30 | 结果: 加入 1,404 篇语料的表格、6 张图与运行日志 |
| 405f721 | 2026-12-30 | 合并: 合入测试与 v1.0 结果 |
| f2c7e76 | 2026-12-30 | 文档: 添加 README，写明数据来源、用法与主要结果 |
| f062284 | 2026-12-30 | 文档: 添加 DATA.md，说明筛选漏斗、字段含义与使用限制 |
| 9172028 | 2026-12-30 | 文档: 添加 28 项测试的测试记录 |
| 58d217a | 2026-12-30 | 文档: 添加 AI 使用记录（5 次交互与已复核的错误） |
| 136e8f2 | 2026-12-30 | 文档: 添加 5 页答辩演示 |
| 496c456 | 2026-12-30 | 文档: 添加原创性声明、两页报告（md/docx/pdf）与历史生成脚本 |
| ab667ce | 2026-12-30 | 合并: 合入文档与两页报告 |
| 60ade83 | 2026-12-30 | 文档: 加入 v1.0 的 Git 历史导出 |
| 27bc8f9 | 2026-12-31 | 文档: 填写作者姓名与学号 |
| 76e8170 | 2026-12-31 | 文档: 填写作者信息后刷新 Git 历史 |
| 6c9169d | 2026-12-31 | 修复: 为原先没有文档字符串的函数补写 docstring |
| 35ef354 | 2026-12-31 | 文档: 更正 learning 泄漏的计数与表格总数 |
| 3b0513c | 2026-12-31 | 文档: 复核修正后刷新 Git 历史 |
| a2c2a55 | 2026-12-31 | 文档: 添加逐文件导览并登记仓库地址 |
| da7f649 | 2026-12-31 | 文档: 添加文件导览后刷新 Git 历史 |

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
