"""Generate docs/GIT_HISTORY.md from the current git history.

Run this after all implementation commits have been made and before the final
commit + ``v1.0`` tag are created:

    python scripts/write_git_history.py
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def _run(args: list[str], cwd: Path) -> str:
    completed = subprocess.run(
        ["git", *args],
        cwd=cwd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or f"git {' '.join(args)} failed")
    return completed.stdout.strip()


def build_report(repo_root: Path) -> str:
    try:
        _run(["rev-parse", "--is-inside-work-tree"], repo_root)
    except RuntimeError as exc:
        raise SystemExit("Not a git repository. Run 'git init' and make your commits first.") from exc

    graph = _run(["log", "--oneline", "--graph", "--decorate", "--all"], repo_root)
    commit_count = _run(["rev-list", "--count", "HEAD"], repo_root)
    head = _run(["rev-parse", "--short", "HEAD"], repo_root)
    branches = _run(["branch", "-vv"], repo_root)
    tags = _run(["tag", "-n"], repo_root) or "(no tags yet — v1.0 is created right after this file is committed)"
    describe = _run(["describe", "--tags", "--always"], repo_root)
    log_table = _run(
        ["log", "--reverse", "--date=short", "--pretty=format:%h | %ad | %s"],
        repo_root,
    )
    table_rows = "\n".join(f"| {line} |" for line in log_table.splitlines())

    return f"""# GIT_HISTORY.md — Git 过程记录

- 项目：`genai-edu-biblio`（方向 B：生成式 AI 教育研究的文献计量分析）
- 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}（本地时间）
- 生成时 HEAD：`{head}`；提交总数（不含本文件对应的提交）：**{commit_count}**
- 当前 `git describe --tags --always`：`{describe}`

> 本文件由 `scripts/write_git_history.py` 在 `v1.0` 标签创建**之前**生成；因此在下面的历史里还看不到
> 本文件自身的提交和 `v1.0` 标签。提交本文件后执行 `git tag -a v1.0 ...`，在仓库中运行
> `git log --oneline --graph --decorate --all` 即可看到 `(HEAD -> main, tag: v1.0)`。

## 1. `git log --oneline --graph --decorate --all`

```text
{graph}
```

## 2. 分支状态（`git branch -vv`）

```text
{branches}
```

## 3. 标签（`git tag -n`）

```text
{tags}
```

## 4. 提交清单（时间正序）

| commit | 日期 | 提交信息 |
|---|---|---|
{table_rows}

## 5. 工作流说明

- 分支策略：`main` 仅接收通过 `--no-ff` 合并的提交；功能分支 `feat/analysis-pipeline`（分析、图表、CLI）、`feat/tests-results`（测试与全量结果）、`feat/docs-report`（文档与报告）分别开发后合并，历史中保留分叉与合并拓扑。
- 提交粒度：每条提交只做一件事（配置/数据/模型/清洗/关键词/分析/绘图/CLI/测试/结果/文档），提交信息说明“改了什么、为什么改”。
- `.gitignore` 排除了 `.venv/`、`__pycache__/`、`*.egg-info/`、`.pytest_cache/`、`.env`、`kaggle.json` 等；原始快照以 3.9 MB 的 `.csv.gz` 形式入库，未提交 14.83 MB 未压缩 CSV 与虚拟环境。

## 6. 干净目录复现检查

```bash
git clone <仓库地址> genai-edu-biblio
cd genai-edu-biblio
python -m venv .venv
# Windows: .venv\\Scripts\\python.exe ；Linux/macOS: .venv/bin/python
.venv/Scripts/python.exe -m pip install -e ".[dev]"
.venv/Scripts/python.exe -m genaiedu run --config config.example.yaml
.venv/Scripts/python.exe -m pytest -q
```

预期：约 12 秒完成；`results/tables/run_summary.json` 显示 1,404 篇、47 个网络节点、101 条边、9 个社区、Q=0.463；
测试 28 项全部通过。
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", default="docs/GIT_HISTORY.md", help="output markdown path (repo-relative)")
    args = parser.parse_args(argv)
    repo_root = Path(__file__).resolve().parents[1]
    content = build_report(repo_root)
    target = repo_root / args.output
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print(f"wrote {target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
