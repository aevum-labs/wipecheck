"""wipecheck command-line interface.

Exit codes (contract, tested):
  0 - clean, no residuals found
  1 - residuals found
  2 - error (bad config, bad surface, etc.)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .config import load_config
from .report import render_summary, write_json, write_markdown
from .scan import run_scan
from .surfaces import SURFACE_TYPES


def build_surface(cfg):
    factory = SURFACE_TYPES.get(cfg.type)
    if factory is None:
        raise ValueError(f"unknown surface type: {cfg.type!r}")
    return factory(**cfg.options)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="wipecheck")
    parser.add_argument("--version", action="store_true", help="print version and exit")
    parser.add_argument(
        "--list-surfaces", action="store_true", help="list available surface types and exit"
    )

    subparsers = parser.add_subparsers(dest="command")

    scan_parser = subparsers.add_parser(
        "scan", help="scan configured surfaces for residual subject tokens"
    )
    scan_parser.add_argument("-c", "--config", required=True, help="path to YAML config")
    scan_parser.add_argument(
        "-s", "--subject", action="append", help="subject token (repeatable)"
    )
    scan_parser.add_argument("-o", "--output", help="output directory (overrides output_dir)")
    scan_parser.add_argument("--label", default="scan", help="label recorded in the report")

    return parser


def cmd_scan(args: argparse.Namespace) -> int:
    try:
        config = load_config(args.config)
    except FileNotFoundError:
        print(f"error: config file not found: {args.config}", file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"error: failed to load config: {exc}", file=sys.stderr)
        return 2

    tokens = list(config.subjects) + list(args.subject or [])
    if not tokens:
        print("error: no subject tokens provided", file=sys.stderr)
        return 2

    try:
        surfaces = [build_surface(s) for s in config.surfaces]
    except Exception as exc:
        print(f"error: failed to build surfaces: {exc}", file=sys.stderr)
        return 2

    try:
        report = run_scan(surfaces, tokens, args.label)
    except Exception as exc:
        print(f"error: scan failed: {exc}", file=sys.stderr)
        return 2

    output_dir = Path(args.output or config.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    write_json(report, output_dir / "report.json")
    write_markdown(report, output_dir / "report.md")

    print(render_summary(report))
    print(f"report written to {output_dir / 'report.json'} and {output_dir / 'report.md'}")

    return 1 if report.total_residuals else 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.version:
        print(f"wipecheck {__version__}")
        return 0

    if args.list_surfaces:
        for surface_name in sorted(SURFACE_TYPES):
            print(surface_name)
        return 0

    if args.command == "scan":
        return cmd_scan(args)

    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
