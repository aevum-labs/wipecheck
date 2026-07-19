from wipecheck.scan import scan_surface
from wipecheck.surfaces.files import FilesSurface


def test_files_surface_iter_records(tmp_path):
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "a.txt").write_text("alice was here")
    (tmp_path / "notes" / "b.txt").write_text("bob was here")
    (tmp_path / "notes" / "c.md").write_text("alice again, but not a .txt")

    surface = FilesSurface(root=str(tmp_path), glob="**/*.txt")
    records = list(surface.iter_records())

    refs = {ref for ref, _, _ in records}
    assert len(records) == 2
    assert any(str(tmp_path / "notes" / "a.txt") == ref for ref in refs)
    assert not any(ref.endswith("c.md") for ref in refs)


def test_files_surface_detects_residual(tmp_path):
    (tmp_path / "a.txt").write_text("a note about alice")
    (tmp_path / "b.txt").write_text("a note about bob")

    surface = FilesSurface(root=str(tmp_path), glob="*.txt")
    result = scan_surface(surface, ["alice"])

    assert result.rows_total == 2
    assert result.residual_count == 1
    assert result.residuals[0].tokens == ["alice"]
