"""Qdrant surface: scans collections via scroll(). Requires the qdrant-client extra.

Integration-tested against a real Qdrant instance is out of scope for this
environment (no Docker pulls available); unit tests mock qdrant_client.
"""
from __future__ import annotations

from typing import Iterator


class QdrantSurface:
    def __init__(self, url: str, collections: list[str]):
        self.url = url
        self.collections = collections

    def name(self) -> str:
        return f"qdrant:{self.url}"

    def iter_records(self) -> Iterator[tuple[str, str, dict]]:
        try:
            from qdrant_client import QdrantClient
        except ImportError as exc:
            raise RuntimeError(
                "The 'qdrant' surface requires the qdrant-client package. "
                "Install it with: pip install wipecheck[qdrant]"
            ) from exc

        client = QdrantClient(url=self.url)
        for cname in self.collections:
            offset = None
            while True:
                points, offset = client.scroll(
                    collection_name=cname,
                    offset=offset,
                    with_payload=True,
                    with_vectors=False,
                    limit=256,
                )
                for point in points:
                    payload = dict(point.payload or {})
                    yield f"{cname}:{point.id}", "", payload
                if offset is None:
                    break
