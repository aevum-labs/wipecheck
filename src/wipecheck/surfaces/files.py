"""Files surface: glob patterns over a directory tree."""
from __future__ import annotations

from pathlib import Path
from typing import Iterator


class FilesSurface:
    def __init__(self, root: str, glob: str = "**/*"):
        self.root = Path(root)
        self.glob = glob

    def name(self) -> str:
        return f"files:{self.root}"

    def iter_records(self) -> Iterator[tuple[str, str, dict]]:
        for path in sorted(self.root.glob(self.glob)):
            if not path.is_file():
                continue
            try:
                text = path.read_text(errors="replace")
            except OSError:
                continue
            yield str(path), text, {}
