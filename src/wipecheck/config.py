"""Loads the wipecheck YAML config."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import yaml


@dataclass
class SurfaceConfig:
    type: str
    options: dict


@dataclass
class Config:
    subjects: list[str] = field(default_factory=list)
    surfaces: list[SurfaceConfig] = field(default_factory=list)
    output_dir: str = "wipecheck-output"


def load_config(path: str) -> Config:
    data = yaml.safe_load(Path(path).read_text()) or {}

    subjects = list(data.get("subjects") or [])

    surfaces = []
    for raw in data.get("surfaces") or []:
        raw = dict(raw)
        stype = raw.pop("type")
        surfaces.append(SurfaceConfig(type=stype, options=raw))

    output_dir = data.get("output_dir", "wipecheck-output")

    return Config(subjects=subjects, surfaces=surfaces, output_dir=output_dir)
