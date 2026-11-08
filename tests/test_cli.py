"""CLI round trips preserve contrary episodes and reject invalid transports."""

import json
import runpy
import sys

import pytest

from iron_line import Declaration, canonical_json, content_digest
from iron_line.cli import main
from test_recovery import scenario, exercise


def test_cli_report_archive_replay_envelope(tmp_path, capsys):
    selected = scenario()
    declaration = Declaration(
        selected.subject_id,
        (selected,),
        (
            exercise(selected, exercise_id="miss", restore_seconds=2400),
            exercise(selected, exercise_id="later-good"),
        ),
    )
    source = tmp_path / "input.json"
    source.write_text(canonical_json(declaration.canonical()))
    common = [str(source), "--as-of", "2026-10-20"]
    assert main(["report", *common]) == 0
    report = json.loads(capsys.readouterr().out)
    assert [e["status"] for e in report["scenarios"][0]["episodes"]] == [
        "IRON_TARGET_MISSED",
        "IRON_WITHIN_DECLARED_TARGETS",
    ]
    archive = tmp_path / "archive.json"
    assert main(["archive", *common, "--output", str(archive)]) == 0
    assert main(["replay", str(archive)]) == 0
    assert json.loads(capsys.readouterr().out) == report
    envelope = tmp_path / "envelope.json"
    assert (
        main(
            [
                "envelope",
                *common,
                "--source-snapshot-ref",
                "synthetic:fixture",
                "--output",
                str(envelope),
            ]
        )
        == 0
    )
    value = json.loads(envelope.read_text())
    assert value["report_ref"] == content_digest(report).removeprefix("sha256:")
    assert value["source_snapshot_refs"] == ["synthetic:fixture"]
    assert value["native_status"]["scenarios"] == report["scenarios"]


@pytest.mark.parametrize("text", ['{"x":1,"x":2}', "{", '"\\ud800"'])
def test_cli_rejects_invalid_json_without_result(tmp_path, capsys, text):
    source = tmp_path / "bad.json"
    source.write_text(text)
    assert main(["report", str(source), "--as-of", "2026-10-20"]) == 2
    captured = capsys.readouterr()
    assert not captured.out
    assert captured.err.startswith("iron-line:")


def test_cli_io_errors_and_required_date(tmp_path, capsys):
    with pytest.raises(SystemExit) as error:
        main(["report", str(tmp_path / "missing")])
    assert error.value.code == 2
    capsys.readouterr()
    assert main(["report", str(tmp_path / "missing"), "--as-of", "2026-10-20"]) == 2
    assert not capsys.readouterr().out


def test_module_entrypoint_version(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["iron-line", "--version"])
    with pytest.raises(SystemExit) as error:
        runpy.run_module("iron_line", run_name="__main__")
    assert error.value.code == 0
    assert capsys.readouterr().out.strip() == "0.1.0"
