# GIT_HISTORY.md — Git 过程记录

- 项目：`genai-edu-biblio`（方向 B：生成式 AI 教育研究的文献计量分析）
- 生成时间：2026-12-31 14:53（本地时间）
- 生成时 HEAD：`eee7b11`；提交总数（不含本文件对应的提交）：**33**
- 当前 `git describe --tags --always`：`eee7b11`

> 本文件由 `scripts/write_git_history.py` 在 `v1.0` 标签创建**之前**生成；因此在下面的历史里还看不到
> 本文件自身的提交和 `v1.0` 标签。提交本文件后执行 `git tag -a v1.0 ...`，在仓库中运行
> `git log --oneline --graph --decorate --all` 即可看到 `(HEAD -> main, tag: v1.0)`。

## 1. `git log --oneline --graph --decorate --all`

```text
* eee7b11 (HEAD -> main, origin/main) 文档: 中文校对后刷新 Git 历史快照（并作为 v1.0 标签指向）
* 3b08125 文档: 校对全部中文说明并修正 10 余处表述错误
* 14f1c2c 文档: 上述修正后再次刷新 Git 历史快照
* e5771ad 文档: 修正报告图号引用、图片相对路径与 README 中 C1 规模的描述
* e48a94a 修复: 运行日志与结果摘要不再写入本机绝对路径
* 3bd6004 文档: 将全部提交信息改为中文并刷新 Git 历史快照
* 546009e 文档: 添加文件导览后刷新 Git 历史快照
* 30ee1d5 文档: 新增逐文件导览 docs/FILES.md 并登记 GitHub 仓库地址
* fe26112 文档: 数字更正与 docstring 修复后刷新 Git 历史
* acb3247 文档: 更正 learning 泄漏的计数与结果表数量表述
* c62842b 修复: 为 23 个缺少文档字符串的函数/方法补写 docstring
* 5fa70e2 文档: 填写作者信息后刷新 Git 历史快照
* a7ee733 文档: 填写作者姓名与学号（李重洋 / S261233070）
* abf2d26 文档: 生成并提交 Git 历史记录（git log --graph 与分支状态）
*   e4b8b12 合并: 将文档、报告与答辩材料合并入 main
|\  
| * d796acb (feat/docs-report) 文档: 添加原创性声明、两页报告（md/docx/pdf）与 Git 历史生成脚本
| * f797bd8 文档: 添加 5 页答辩演示（封面/问题与漏斗/共现/演化/证据与现场可改）
| * 3386aa4 文档: 添加 AI_USAGE.md（5 次关键交互与 5 处 AI 错误/不适用及修正）
| * 60701bf 文档: 添加 TESTING.md 测试记录（28 项清单、完整输出与要求对应表）
| * c7fe5cb 文档: 添加 DATA.md（三条检索式、44 列字段、筛选漏斗与使用限制）
| * 1f5f46e 文档: 添加 README（研究问题、数据许可、用法、结果、局限、FAQ）
|/  
*   6a95168 合并: 将测试与 v1.0 结果合并入 main
|\  
| * b7a06b4 (feat/tests-results) 结果: 提交 1,404 篇语料的 15 张结果表、6 张图与运行日志
| * 177d706 测试: 添加 28 个离线测试（已知答案、边界、异常输入与端到端）
|/  
*   d8b5446 合并: 将分析、绘图与命令行流水线合并入 main
|\  
| * 7f9c483 (feat/analysis-pipeline) 功能: 串起端到端命令行流水线，写入日志与结果摘要
| * 5237a20 功能: 添加 6 张论文风格 matplotlib 图表（PNG + PDF）
| * 09f1066 功能: 添加年度趋势、共现网络、Louvain 社区与稳健性分析
|/  
* 2f0eb4b 功能: 添加关键词拆分、同义词归并与停用词/语境词处理
* 93bb64d 功能: 添加年份/相关性/类型筛选与 DOI/标题去重
* d2ec7aa 功能: 添加 Paper / Corpus 数据模型与带校验的快照读写
* 1056dc3 数据: 加入 CC0 的 Kaggle/OpenAlex 快照、元信息与 200 行样例
* 5c15ba6 构建: 搭建项目骨架（包结构、依赖、示例配置与筛选词典）
```

## 2. 分支状态（`git branch -vv`）

```text
feat/analysis-pipeline 7f9c483 功能: 串起端到端命令行流水线，写入日志与结果摘要
  feat/docs-report       d796acb 文档: 添加原创性声明、两页报告（md/docx/pdf）与 Git 历史生成脚本
  feat/tests-results     b7a06b4 结果: 提交 1,404 篇语料的 15 张结果表、6 张图与运行日志
* main                   eee7b11 [origin/main] 文档: 中文校对后刷新 Git 历史快照（并作为 v1.0 标签指向）
```

## 3. 标签（`git tag -n`）

```text
(no tags yet — v1.0 is created right after this file is committed)
```

## 4. 提交清单（时间正序）

| commit | 日期 | 提交信息 |
|---|---|---|
| 5c15ba6 | 2026-12-30 | 构建: 搭建项目骨架（包结构、依赖、示例配置与筛选词典） |
| 1056dc3 | 2026-12-30 | 数据: 加入 CC0 的 Kaggle/OpenAlex 快照、元信息与 200 行样例 |
| d2ec7aa | 2026-12-30 | 功能: 添加 Paper / Corpus 数据模型与带校验的快照读写 |
| 93bb64d | 2026-12-30 | 功能: 添加年份/相关性/类型筛选与 DOI/标题去重 |
| 2f0eb4b | 2026-12-30 | 功能: 添加关键词拆分、同义词归并与停用词/语境词处理 |
| 09f1066 | 2026-12-30 | 功能: 添加年度趋势、共现网络、Louvain 社区与稳健性分析 |
| 5237a20 | 2026-12-30 | 功能: 添加 6 张论文风格 matplotlib 图表（PNG + PDF） |
| 7f9c483 | 2026-12-30 | 功能: 串起端到端命令行流水线，写入日志与结果摘要 |
| d8b5446 | 2026-12-30 | 合并: 将分析、绘图与命令行流水线合并入 main |
| 177d706 | 2026-12-30 | 测试: 添加 28 个离线测试（已知答案、边界、异常输入与端到端） |
| b7a06b4 | 2026-12-30 | 结果: 提交 1,404 篇语料的 15 张结果表、6 张图与运行日志 |
| 6a95168 | 2026-12-30 | 合并: 将测试与 v1.0 结果合并入 main |
| 1f5f46e | 2026-12-30 | 文档: 添加 README（研究问题、数据许可、用法、结果、局限、FAQ） |
| c7fe5cb | 2026-12-30 | 文档: 添加 DATA.md（三条检索式、44 列字段、筛选漏斗与使用限制） |
| 60701bf | 2026-12-30 | 文档: 添加 TESTING.md 测试记录（28 项清单、完整输出与要求对应表） |
| 3386aa4 | 2026-12-30 | 文档: 添加 AI_USAGE.md（5 次关键交互与 5 处 AI 错误/不适用及修正） |
| f797bd8 | 2026-12-30 | 文档: 添加 5 页答辩演示（封面/问题与漏斗/共现/演化/证据与现场可改） |
| d796acb | 2026-12-30 | 文档: 添加原创性声明、两页报告（md/docx/pdf）与 Git 历史生成脚本 |
| e4b8b12 | 2026-12-30 | 合并: 将文档、报告与答辩材料合并入 main |
| abf2d26 | 2026-12-30 | 文档: 生成并提交 Git 历史记录（git log --graph 与分支状态） |
| a7ee733 | 2026-12-31 | 文档: 填写作者姓名与学号（李重洋 / S261233070） |
| 5fa70e2 | 2026-12-31 | 文档: 填写作者信息后刷新 Git 历史快照 |
| c62842b | 2026-12-31 | 修复: 为 23 个缺少文档字符串的函数/方法补写 docstring |
| acb3247 | 2026-12-31 | 文档: 更正 learning 泄漏的计数与结果表数量表述 |
| fe26112 | 2026-12-31 | 文档: 数字更正与 docstring 修复后刷新 Git 历史 |
| 30ee1d5 | 2026-12-31 | 文档: 新增逐文件导览 docs/FILES.md 并登记 GitHub 仓库地址 |
| 546009e | 2026-12-31 | 文档: 添加文件导览后刷新 Git 历史快照 |
| 3bd6004 | 2026-12-31 | 文档: 将全部提交信息改为中文并刷新 Git 历史快照 |
| e48a94a | 2026-12-31 | 修复: 运行日志与结果摘要不再写入本机绝对路径 |
| e5771ad | 2026-12-31 | 文档: 修正报告图号引用、图片相对路径与 README 中 C1 规模的描述 |
| 14f1c2c | 2026-12-31 | 文档: 上述修正后再次刷新 Git 历史快照 |
| 3b08125 | 2026-12-31 | 文档: 校对全部中文说明并修正 10 余处表述错误 |
| eee7b11 | 2026-12-31 | 文档: 中文校对后刷新 Git 历史快照（并作为 v1.0 标签指向） |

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
