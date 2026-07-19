import json

from wipecheck.scan import scan_surface
from wipecheck.surfaces.jsonl import JsonlSurface


def test_jsonl_surface_parses_dict_lines(tmp_path):
    path = tmp_path / "log.jsonl"
    with path.open("w") as f:
        f.write(json.dumps({"actor": "alice", "event": "login"}) + "\n")
        f.write(json.dumps({"actor": "bob", "event": "login"}) + "\n")
        f.write("\n")  # blank lines are skipped

    surface = JsonlSurface(paths=[str(path)])
    records = list(surface.iter_records())

    assert len(records) == 2
    ref, document, metadata = records[0]
    assert ref == f"{path}:1"
    assert document == ""
    assert metadata == {"actor": "alice", "event": "login"}


def test_jsonl_surface_detects_metadata_only_residual(tmp_path):
    path = tmp_path / "log.jsonl"
    with path.open("w") as f:
        f.write(json.dumps({"actor": "charlie", "event": "delete_request"}) + "\n")
        f.write(json.dumps({"actor": "dana", "event": "delete_request"}) + "\n")

    surface = JsonlSurface(paths=[str(path)])
    result = scan_surface(surface, ["charlie"])

    assert result.rows_total == 2
    assert result.residual_count == 1
    assert result.residuals[0].ref == f"{path}:1"


def test_jsonl_surface_handles_malformed_line(tmp_path):
    path = tmp_path / "log.jsonl"
    path.write_text("not json\n" + json.dumps({"actor": "alice"}) + "\n")

    surface = JsonlSurface(paths=[str(path)])
    records = list(surface.iter_records())

    assert len(records) == 2
    assert records[0][1] == "not json"
