"""Qdrant surface tests are mocked: this sandbox cannot pull the qdrant
Docker image, so there is no real integration test against a live Qdrant
instance. See README limitations for the honest status of this surface.
"""
import sys
import types
from dataclasses import dataclass
from unittest.mock import patch

import pytest

from wipecheck.scan import scan_surface
from wipecheck.surfaces.qdrant import QdrantSurface


@dataclass
class FakePoint:
    id: str
    payload: dict


class FakeQdrantClient:
    """Mimics qdrant_client.QdrantClient.scroll() with two pages of results."""

    def __init__(self, url):
        self.url = url
        self._pages = {
            "memories": [
                (
                    [
                        FakePoint(id="1", payload={"user": "alice", "text": "hi"}),
                        FakePoint(id="2", payload={"user": "bob", "text": "hi"}),
                    ],
                    "page-2",
                ),
                (
                    [
                        FakePoint(id="3", payload={"user": "charlie", "text": "hi"}),
                    ],
                    None,
                ),
            ]
        }
        self._call_count = {}

    def scroll(self, collection_name, offset, with_payload, with_vectors, limit):
        calls = self._call_count.get(collection_name, 0)
        self._call_count[collection_name] = calls + 1
        points, next_offset = self._pages[collection_name][calls]
        return points, next_offset


@pytest.fixture
def fake_qdrant_client_module():
    fake_module = types.ModuleType("qdrant_client")
    fake_module.QdrantClient = FakeQdrantClient
    with patch.dict(sys.modules, {"qdrant_client": fake_module}):
        yield


def test_qdrant_surface_paginates_and_detects_residual(fake_qdrant_client_module):
    surface = QdrantSurface(url="http://localhost:6333", collections=["memories"])
    result = scan_surface(surface, ["alice"])

    assert result.rows_total == 3
    assert result.residual_count == 1
    assert result.residuals[0].ref == "memories:1"


def test_qdrant_surface_missing_dependency_message():
    with patch.dict(sys.modules, {"qdrant_client": None}):
        surface = QdrantSurface(url="http://localhost:6333", collections=["memories"])
        with pytest.raises(RuntimeError, match="pip install wipecheck\\[qdrant\\]"):
            list(surface.iter_records())


@pytest.mark.skip(reason="requires a live Qdrant instance; no Docker pulls in this sandbox")
def test_qdrant_surface_against_real_qdrant():
    pass
