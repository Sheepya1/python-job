"""Command-line entry point: ``python -m genaiedu run --config config.example.yaml``."""

from __future__ import annotations

import argparse
from typing import Sequence

from . import __version__
from .pipeline import run_pipeline


def build_parser() -> argparse.ArgumentParser:
    """Create the argparse parser for the ``genaiedu`` CLI."""
    parser = argparse.ArgumentParser(
        prog="genaiedu",
        description="Reproducible bibliometric analysis of generative AI in education research (2023-2026).",
    )
    parser.add_argument("--version", action="version", version=f"genaiedu {__version__}")
    subparsers = parser.add_subparsers(dest="command", required=True)
    run_parser = subparsers.add_parser("run", help="run the full pipeline from the snapshot to figures and tables")
    run_parser.add_argument("--config", required=True, help="path to a YAML configuration file")
    run_parser.add_argument(
        "--output",
        default=None,
        help="optional output directory override (default: paths.outputs in the config)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "run":
        summary = run_pipeline(args.config, output_root=args.output)
        print(
            f"run complete: {summary['corpus']['n_papers']} papers, "
            f"{summary['network']['nodes']} network concepts, "
            f"{summary['network']['communities']} communities; "
            f"summary -> {summary['outputs']['tables_dir']}/run_summary.json"
        )
        return 0
    parser.error(f"unknown command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
