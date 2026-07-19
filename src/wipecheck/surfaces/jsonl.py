"""Jsonl surface: line-scanned log files."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator


class JsonlSurface:
    def __init__(self, paths: list[str]):
        self.paths = paths

    def name(self) -> str:
        return "jsonl"

    def iter_records(self) -> Iterator[tuple[str, str, dict]]:
        for raw_path in self.paths:
            path = Path(raw_path)
            with path.open(errors="replace") as f:
                for lineno, line in enumerate(f, start=1):
                    line = line.strip()
                    if not line:
                        continue
                    ref = f"{path}:{lineno}"
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError:
                        yield ref, line, {}
                        continue
                    if isinstance(record, dict):
                        yield ref, "", record
                    else:
                        yield ref, json.dumps(record), {}
