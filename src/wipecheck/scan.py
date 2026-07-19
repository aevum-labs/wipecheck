"""Runs surfaces against subject tokens and assembles a ScanReport."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Sequence

from .core import Surface, build_snippet, build_text_blob, match_tokens, trim_meta


@dataclass
class Residual:
    ref: str
    tokens: list[str]
    snippet: str
    meta: dict


@dataclass
class SurfaceResult:
    surface: str
    rows_total: int
    residual_count: int
    residuals: list[Residual] = field(default_factory=list)


@dataclass
class ScanReport:
    label: str
    tokens: list[str]
    surfaces: list[SurfaceResult]
    total_residuals: int


def scan_surface(surface: Surface, tokens: Sequence[str]) -> SurfaceResult:
    residuals: list[Residual] = []
    rows_total = 0
    for ref, document, metadata in surface.iter_records():
        rows_total += 1
        blob = build_text_blob(document, metadata)
        matched = match_tokens(tokens, blob)
        if matched:
            residuals.append(
                Residual(
                    ref=ref,
                    tokens=matched,
                    snippet=build_snippet(blob, matched),
                    meta=trim_meta(metadata),
                )
            )
    return SurfaceResult(
        surface=surface.name(),
        rows_total=rows_total,
        residual_count=len(residuals),
        residuals=residuals,
    )


def run_scan(surfaces: Sequence[Surface], tokens: Sequence[str], label: str) -> ScanReport:
    results = [scan_surface(s, tokens) for s in surfaces]
    total = sum(r.residual_count for r in results)
    return ScanReport(label=label, tokens=list(tokens), surfaces=results, total_residuals=total)
