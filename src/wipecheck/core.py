"""Core matching primitives shared by every surface and by report building.

This is the single place where subject-token matching happens. Surfaces
never do their own substring matching; they only yield records.
"""
from __future__ import annotations

import json
from typing import Iterator, Protocol, Sequence

SNIPPET_LIMIT = 100
META_VALUE_LIMIT = 80


class Surface(Protocol):
    """A storage surface that can be scanned for residual subject tokens."""

    def name(self) -> str:
        ...

    def iter_records(self) -> Iterator[tuple[str, str, dict]]:
        """Yield (record_ref, document, metadata) for every record.

        `document` and `metadata` are combined into one text blob for
        matching purposes (see `build_text_blob`); `metadata` is also kept
        separately so reports can show trimmed metadata values.
        """
        ...


def build_text_blob(document: str, metadata: dict) -> str:
    """The single text blob a record is matched against: document + JSON metadata."""
    meta_json = json.dumps(metadata, sort_keys=True, default=str)
    return f"{document}\n{meta_json}"


def match_tokens(tokens: Sequence[str], blob: str) -> list[str]:
    """Return the subset of `tokens` present in `blob` as a case-insensitive substring."""
    lowered = blob.lower()
    return [t for t in tokens if t.lower() in lowered]


def build_snippet(blob: str, tokens: Sequence[str], limit: int = SNIPPET_LIMIT) -> str:
    """Return up to `limit` characters of `blob` centered on the first token match."""
    lowered = blob.lower()
    idx = -1
    for t in tokens:
        i = lowered.find(t.lower())
        if i != -1:
            idx = i
            break
    if idx == -1:
        return blob[:limit]
    start = max(0, idx - limit // 2)
    return blob[start:start + limit]


def trim_meta(metadata: dict, limit: int = META_VALUE_LIMIT) -> dict:
    """Return a copy of `metadata` with string values trimmed to `limit` characters."""
    trimmed = {}
    for key, value in metadata.items():
        if isinstance(value, str) and len(value) > limit:
            trimmed[key] = value[:limit]
        else:
            trimmed[key] = value
    return trimmed
