"""Renders a ScanReport to report.json, report.md, and a console summary."""
from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .scan import ScanReport


def to_dict(report: ScanReport) -> dict:
    return {
        "label": report.label,
        "tokens": report.tokens,
        "surfaces": [
            {
                "surface": s.surface,
                "rows_total": s.rows_total,
                "residual_count": s.residual_count,
                "residuals": [asdict(r) for r in s.residuals],
            }
            for s in report.surfaces
        ],
        "total_residuals": report.total_residuals,
    }


def write_json(report: ScanReport, path: Path) -> None:
    path.write_text(json.dumps(to_dict(report), indent=2) + "\n")


def render_markdown(report: ScanReport) -> str:
    lines = [f"# wipecheck report: {report.label}", ""]
    lines.append(f"Tokens: {', '.join(report.tokens)}")
    lines.append("")
    lines.append("| surface | rows scanned | residuals |")
    lines.append("|---|---|---|")
    for s in report.surfaces:
        lines.append(f"| {s.surface} | {s.rows_total} | {s.residual_count} |")
    lines.append("")
    lines.append(f"**Total residuals: {report.total_residuals}**")
    lines.append("")

    for s in report.surfaces:
        if not s.residuals:
            continue
        lines.append(f"## {s.surface}")
        lines.append("")
        lines.append("| ref | tokens | snippet |")
        lines.append("|---|---|---|")
        for r in s.residuals:
            snippet = r.snippet.replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {r.ref} | {', '.join(r.tokens)} | {snippet} |")
        lines.append("")

    return "\n".join(lines)


def write_markdown(report: ScanReport, path: Path) -> None:
    path.write_text(render_markdown(report))


def render_summary(report: ScanReport) -> str:
    lines = [f"wipecheck scan: {report.label}"]
    for s in report.surfaces:
        lines.append(
            f"  {s.surface}: {s.residual_count} residual(s) / {s.rows_total} row(s) scanned"
        )
    lines.append(f"total residuals: {report.total_residuals}")
    return "\n".join(lines)
