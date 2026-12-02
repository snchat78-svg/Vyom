import json
from pathlib import Path

import pytest

from tools import diagnostic_runner



def test_atomic_diagnostic_write_preserves_previous_report_if_replace_fails(
    monkeypatch, tmp_path
):
    report_path = tmp_path / "Vyom_Diagnostic_existing.json"
    report_path.write_text('{"previous":"complete"}\\n', encoding="utf-8")

    def reject_replace(_source, _destination):
        raise OSError("simulated replacement failure")

    monkeypatch.setattr(diagnostic_runner.os, "replace", reject_replace)

    with pytest.raises(OSError, match="simulated replacement failure"):
        diagnostic_runner._write_report_atomically(
            report_path, {"new": "report"}
        )

    assert json.loads(report_path.read_text(encoding="utf-8")) == {
        "previous": "complete"
    }
    assert list(tmp_path.glob(".Vyom_Diagnostic_existing.json.*.tmp")) == []


def test_atomic_diagnostic_write_serializes_before_staging_and_cleans_up(
    tmp_path
):
    report_path = tmp_path / "Vyom_Diagnostic_existing.json"
    report_path.write_text('{"previous":"complete"}\\n', encoding="utf-8")

    with pytest.raises(TypeError):
        diagnostic_runner._write_report_atomically(
            report_path, {"not_json_serializable": object()}
        )

    assert json.loads(report_path.read_text(encoding="utf-8")) == {
        "previous": "complete"
    }
    assert list(tmp_path.glob(".Vyom_Diagnostic_existing.json.*.tmp")) == []
