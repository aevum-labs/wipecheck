from wipecheck.report import to_dict
from wipecheck.scan import Residual, ScanReport, SurfaceResult


def test_report_schema_shape():
    report = ScanReport(
        label="demo",
        tokens=["alice", "charlie"],
        surfaces=[
            SurfaceResult(
                surface="files:/tmp/demo",
                rows_total=2,
                residual_count=1,
                residuals=[
                    Residual(
                        ref="/tmp/demo/a.txt",
                        tokens=["alice"],
                        snippet="a note about alice",
                        meta={},
                    )
                ],
            ),
            SurfaceResult(surface="jsonl", rows_total=0, residual_count=0, residuals=[]),
        ],
        total_residuals=1,
    )

    data = to_dict(report)

    assert set(data.keys()) == {"label", "tokens", "surfaces", "total_residuals"}
    assert data["label"] == "demo"
    assert data["tokens"] == ["alice", "charlie"]
    assert data["total_residuals"] == 1

    surface_entry = data["surfaces"][0]
    assert set(surface_entry.keys()) == {"surface", "rows_total", "residual_count", "residuals"}
    assert surface_entry["rows_total"] == 2
    assert surface_entry["residual_count"] == 1

    residual_entry = surface_entry["residuals"][0]
    assert set(residual_entry.keys()) == {"ref", "tokens", "snippet", "meta"}
    assert residual_entry["ref"] == "/tmp/demo/a.txt"
    assert residual_entry["tokens"] == ["alice"]

    empty_surface = data["surfaces"][1]
    assert empty_surface["residuals"] == []
