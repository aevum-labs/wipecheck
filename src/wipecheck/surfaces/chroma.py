"""Chroma surface: scans a PersistentClient directory. Requires the chromadb extra."""
from __future__ import annotations

from typing import Iterator


class ChromaSurface:
    def __init__(self, path: str, collections: list[str] | None = None):
        self.path = path
        self.collections = collections

    def name(self) -> str:
        return f"chroma:{self.path}"

    def iter_records(self) -> Iterator[tuple[str, str, dict]]:
        try:
            import chromadb
        except ImportError as exc:
            raise RuntimeError(
                "The 'chroma' surface requires the chromadb package. "
                "Install it with: pip install wipecheck[chroma]"
            ) from exc

        client = chromadb.PersistentClient(path=self.path)
        if self.collections:
            names = list(self.collections)
        else:
            names = [c.name for c in client.list_collections()]

        for cname in names:
            collection = client.get_collection(cname)
            data = collection.get(include=["documents", "metadatas"])
            ids = data.get("ids") or []
            documents = data.get("documents") or [None] * len(ids)
            metadatas = data.get("metadatas") or [None] * len(ids)
            for record_id, document, metadata in zip(ids, documents, metadatas):
                yield f"{cname}:{record_id}", document or "", dict(metadata or {})
