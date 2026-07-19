import json

from wipecheck import __version__
from wipecheck.cli import main


def write_config(tmp_path, subjects, files_root):
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        f"""
subjects:
{chr(10).join(f'  - {s}' for s in subjects)}
surfaces:
  - type: files
    root: {files_root}
    glob: "*.txt"
output_dir: {tmp_path / "out"}
"""
    )
    return config_path


def test_cli_exit_0_when_clean(tmp_path, capsys):
    (tmp_path / "a.txt").write_text("a note about bob")
    config_path = write_config(tmp_path, ["alice"], tmp_path)

    code = main(["scan", "-c", str(config_path)])

    assert code == 0
    report = json.loads((tmp_path / "out" / "report.json").read_text())
    assert report["total_residuals"] == 0


def test_cli_exit_1_when_residuals_found(tmp_path):
    (tmp_path / "a.txt").write_text("a note about alice")
    config_path = write_config(tmp_path, ["alice"], tmp_path)

    code = main(["scan", "-c", str(config_path)])

    assert code == 1
    report = json.loads((tmp_path / "out" / "report.json").read_text())
    assert report["total_residuals"] == 1
    assert (tmp_path / "out" / "report.md").exists()


def test_cli_exit_2_when_config_missing(tmp_path, capsys):
    code = main(["scan", "-c", str(tmp_path / "nope.yaml")])
    assert code == 2
    assert "error" in capsys.readouterr().err


def test_cli_exit_2_when_no_tokens(tmp_path, capsys):
    config_path = tmp_path / "config.yaml"
    config_path.write_text(f"surfaces: []\noutput_dir: {tmp_path / 'out'}\n")

    code = main(["scan", "-c", str(config_path)])

    assert code == 2
    assert "no subject tokens" in capsys.readouterr().err


def test_cli_subject_flag_appends_tokens(tmp_path):
    (tmp_path / "a.txt").write_text("a note about charlie")
    config_path = tmp_path / "config.yaml"
    config_path.write_text(
        f"surfaces:\n  - type: files\n    root: {tmp_path}\n    glob: \"*.txt\"\n"
        f"output_dir: {tmp_path / 'out'}\n"
    )

    code = main(["scan", "-c", str(config_path), "-s", "charlie"])

    assert code == 1


def test_cli_version(capsys):
    code = main(["--version"])
    assert code == 0
    assert __version__ in capsys.readouterr().out


def test_cli_list_surfaces(capsys):
    code = main(["--list-surfaces"])
    assert code == 0
    out = capsys.readouterr().out
    assert "chroma" in out
    assert "files" in out
    assert "jsonl" in out
    assert "qdrant" in out


def test_cli_no_command_prints_help(capsys):
    code = main([])
    assert code == 2
