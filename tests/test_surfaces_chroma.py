import pytest

chromadb = pytest.importorskip("chromadb")

from wipecheck.scan import scan_surface  # noqa: E402
from wipecheck.surfaces.chroma import ChromaSurface  # noqa: E402


@pytest.fixture
def golden_chroma_dir(tmp_path):
    path = tmp_path / "chroma_db"
    client = chromadb.PersistentClient(path=str(path))
    collection = client.get_or_create_collection("memories")
    collection.upsert(
        ids=["1", "2", "3"],
        documents=[
            "note about alice's preferences",
            "note about bob's preferences",
            "generic note with no names",
        ],
        metadatas=[
            {"user": "alice"},
            {"user": "bob"},
            {"user": "charlie"},
        ],
    )
    return path


def test_chroma_surface_iter_records(golden_chroma_dir):
    surface = ChromaSurface(path=str(golden_chroma_dir))
    records = list(surface.iter_records())
    assert len(records) == 3


def test_chroma_surface_detects_document_residual(golden_chroma_dir):
    surface = ChromaSurface(path=str(golden_chroma_dir), collections=["memories"])
    result = scan_surface(surface, ["alice"])
    assert result.rows_total == 3
    assert result.residual_count == 1
    assert result.residuals[0].ref == "memories:1"


def test_chroma_surface_detects_metadata_only_residual(golden_chroma_dir):
    surface = ChromaSurface(path=str(golden_chroma_dir), collections=["memories"])
    result = scan_surface(surface, ["charlie"])
    assert result.residual_count == 1
    assert result.residuals[0].ref == "memories:3"


def test_chroma_surface_missing_dependency_message(monkeypatch):
    import builtins

    real_import = builtins.__import__

    def fake_import(name, *args, **kwargs):
        if name == "chromadb":
            raise ImportError("no module named chromadb")
        return real_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", fake_import)

    surface = ChromaSurface(path="/nonexistent")
    with pytest.raises(RuntimeError, match="pip install wipecheck\\[chroma\\]"):
        list(surface.iter_records())
