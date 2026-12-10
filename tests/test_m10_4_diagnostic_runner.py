"""M10.4 regression tests for the low-resource one-click diagnostic runner."""
import json
from pathlib import Path

import pytest

from tools import diagnostic_runner


def test_automated_diagnostic_has_no_network_or_audio_capture_claims():
    facts, checks = diagnostic_runner.collect_automated_diagnostics()
    assert "device" in facts
    assert "executable" in facts
    assert checks
    assert any(check["id"] == "package_provenance" for check in checks)
    assert all(check["status"] in {"pass", "warn", "fail", "info"} for check in checks)
    microphone = next(check for check in checks if check["id"] == "microphone_device_enumeration")
    assert "recording" in microphone["detail"].lower() or microphone["status"] == "warn"


def test_runner_uses_single_owner_manual_evidence_and_explicit_limitations():
    source = Path(diagnostic_runner.__file__).read_text(encoding="utf-8")
    assert "one_click_diagnostics_not_release_acceptance" in source
    assert "No network requests" in source
    assert "Manual acceptance is not collected here" in source
    assert "vyom_windows_acceptance.ps1" in source
    assert "M10.4 release acceptance" in source


def test_run_diagnostics_saves_a_shareable_json_report(monkeypatch, tmp_path):
    import json

    monkeypatch.setattr(
        diagnostic_runner,
        "collect_automated_diagnostics",
        lambda: (
            {"device": {"os_name": "Windows", "physical_memory_mb": {"total_mb": 3500}},
             "executable": {"file_name": "Vyom.exe", "sha256": "abc"},
             "package_provenance": {"status": "not_applicable", "reason": "test_source_mode"}},
            [{"id": "runtime", "status": "pass", "detail": "runtime available"}],
        ),
    )
    monkeypatch.setattr(diagnostic_runner, "_report_directory", lambda: tmp_path)
    monkeypatch.setattr(
        "builtins.input",
        lambda *_args, **_kwargs: pytest.fail(
            "diagnostics must not prompt for manual acceptance"
        ),
    )
    result = diagnostic_runner.run_diagnostics(
        output_func=lambda _message: None,
    )
    files = list(tmp_path.glob("Vyom_Diagnostic_*.json"))
    assert len(files) == 1
    saved = json.loads(files[0].read_text(encoding="utf-8"))
    assert saved["report_type"] == "one_click_diagnostics_not_release_acceptance"
    assert saved["manual_evidence_status"] == "not_collected"
    assert saved["manual_evidence_collector"] == "vyom_windows_acceptance.ps1"
    assert saved["manual_acceptance"] == []
    assert result["manual_status_counts"] == {
        "pass": 0, "fail": 0, "block": 0, "not_run": 0
    }
    assert len(files[0].stem.rsplit("_", 1)[-1]) == 6
    assert files[0].read_text(encoding="utf-8").endswith("\n")
    assert list(tmp_path.glob(".*.tmp")) == []
    assert saved["report_write_status"] == "saved"
    assert result["report_write_status"] == "saved"


def test_report_directory_probe_does_not_overwrite_a_preexisting_user_file(
    monkeypatch, tmp_path
):
    home = tmp_path / "home"
    report_directory = home / "Documents" / "VyomDiagnostics"
    report_directory.mkdir(parents=True)
    preexisting_probe_name = report_directory / ".vyom_diagnostic_write_test"
    preexisting_probe_name.write_text("keep this user's file", encoding="utf-8")

    monkeypatch.setattr(diagnostic_runner.Path, "home", lambda: home)
    monkeypatch.setattr(
        diagnostic_runner.tempfile, "gettempdir", lambda: str(tmp_path / "fallback")
    )

    selected = diagnostic_runner._report_directory()

    assert selected == report_directory
    assert preexisting_probe_name.read_text(encoding="utf-8") == "keep this user's file"
    assert list(report_directory.glob(".vyom_diagnostic_write_test_*")) == []


def test_atomic_diagnostic_write_preserves_previous_report_if_replace_fails(
    monkeypatch, tmp_path
):
    report_path = tmp_path / "Vyom_Diagnostic_existing.json"
    report_path.write_text('{"previous":"complete"}\n', encoding="utf-8")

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
    report_path.write_text('{"previous":"complete"}\n', encoding="utf-8")

    with pytest.raises(TypeError):
        diagnostic_runner._write_report_atomically(
            report_path, {"not_json_serializable": object()}
        )

    assert json.loads(report_path.read_text(encoding="utf-8")) == {
        "previous": "complete"
    }
    assert list(tmp_path.glob(".Vyom_Diagnostic_existing.json.*.tmp")) == []


def test_run_diagnostics_returns_failed_status_when_report_write_fails(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(
        diagnostic_runner,
        "collect_automated_diagnostics",
        lambda: (
            {"device": {"os_name": "Windows"}, "executable": {"file_name": "Vyom.exe"},
             "package_provenance": {"status": "not_applicable", "reason": "test_source_mode"}},
            [{"id": "runtime", "status": "pass", "detail": "runtime available"}],
        ),
    )
    monkeypatch.setattr(diagnostic_runner, "_report_directory", lambda: tmp_path)

    def fail_write(_path, _report):
        raise OSError("simulated disk write failure")

    monkeypatch.setattr(diagnostic_runner, "_write_report_atomically", fail_write)
    messages = []
    result = diagnostic_runner.run_diagnostics(
        output_func=messages.append,
    )

    assert result["report_write_status"] == "failed"
    assert any("Could not save the diagnostic report" in message for message in messages)
    assert list(tmp_path.glob("Vyom_Diagnostic_*.json")) == []


def test_run_diagnostics_handles_report_serialization_failure_without_crashing(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(
        diagnostic_runner,
        "collect_automated_diagnostics",
        lambda: (
            {"device": {"os_name": "Windows"}, "executable": {"file_name": "Vyom.exe"},
             "package_provenance": {"status": "not_applicable", "reason": "test_source_mode"}},
            [{"id": "runtime", "status": "pass", "detail": "runtime available"}],
        ),
    )
    monkeypatch.setattr(diagnostic_runner, "_report_directory", lambda: tmp_path)

    def fail_serialization(_path, _report):
        raise TypeError("simulated non-serializable diagnostic value")

    monkeypatch.setattr(
        diagnostic_runner, "_write_report_atomically", fail_serialization
    )
    messages = []
    result = diagnostic_runner.run_diagnostics(
        output_func=messages.append,
    )

    assert result["report_write_status"] == "failed"
    assert any("Could not save the diagnostic report" in message for message in messages)
    assert list(tmp_path.glob("Vyom_Diagnostic_*.json")) == []


def test_package_provenance_matches_adjacent_manifest_to_running_executable(
    monkeypatch, tmp_path
):
    import hashlib
    executable = tmp_path / "Vyom.exe"
    executable.write_bytes(b"packaged executable bytes")
    digest = hashlib.sha256(executable.read_bytes()).hexdigest()
    manifest = {
        "schema_version": 1, "phase_id": "M10.4",
        "source_commit": "a" * 40, "workflow_run_id": 47030544472,
        "exe_file": "Vyom.exe", "exe_sha256": digest,
    }
    (tmp_path / "package_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(diagnostic_runner.sys, "frozen", True, raising=False)
    monkeypatch.setattr(diagnostic_runner.sys, "executable", str(executable))
    result = diagnostic_runner._package_provenance({"sha256": digest})
    assert result["status"] == "matched"
    assert result["source_commit"] == "a" * 40
    assert result["workflow_run_id"] == 47030544472
    assert result["authenticity"] == "unsigned_manifest_not_a_digital_signature"


def test_package_provenance_rejects_executable_hash_mismatch(monkeypatch, tmp_path):
    executable = tmp_path / "Vyom.exe"
    executable.write_bytes(b"actual executable")
    manifest = {
        "schema_version": 1, "phase_id": "M10.4",
        "source_commit": "b" * 40, "workflow_run_id": 42,
        "exe_file": "Vyom.exe", "exe_sha256": "0" * 64,
    }
    (tmp_path / "package_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    monkeypatch.setattr(diagnostic_runner.sys, "frozen", True, raising=False)
    monkeypatch.setattr(diagnostic_runner.sys, "executable", str(executable))
    result = diagnostic_runner._package_provenance({"sha256": "1" * 64})
    assert result["status"] == "mismatch"
    assert "source_commit" not in result


def test_package_provenance_is_not_applicable_to_source_mode(monkeypatch):
    monkeypatch.setattr(diagnostic_runner.sys, "frozen", False, raising=False)
    result = diagnostic_runner._package_provenance({"sha256": "a" * 64})
    assert result == {
        "status": "not_applicable",
        "reason": "not_running_as_packaged_executable",
    }


def test_package_provenance_reports_missing_manifest_without_guessing(monkeypatch, tmp_path):
    executable = tmp_path / "Vyom.exe"
    executable.write_bytes(b"exe")
    monkeypatch.setattr(diagnostic_runner.sys, "frozen", True, raising=False)
    monkeypatch.setattr(diagnostic_runner.sys, "executable", str(executable))
    result = diagnostic_runner._package_provenance({"sha256": "a" * 64})
    assert result["status"] == "unavailable"
    assert result["reason"] == "package_manifest_missing"


def test_package_provenance_rejects_manifest_larger_than_bounded_read(
    monkeypatch, tmp_path
):
    executable = tmp_path / "Vyom.exe"
    executable.write_bytes(b"exe")
    manifest_path = tmp_path / "package_manifest.json"
    manifest_path.write_bytes(
        b" " * (diagnostic_runner.MAX_PACKAGE_MANIFEST_BYTES + 1)
    )
    monkeypatch.setattr(diagnostic_runner.sys, "frozen", True, raising=False)
    monkeypatch.setattr(diagnostic_runner.sys, "executable", str(executable))
    result = diagnostic_runner._package_provenance({"sha256": "a" * 64})
    assert result["status"] == "unavailable"
    assert result["reason"] == "package_manifest_too_large"


@pytest.mark.parametrize(
    ("schema_version", "workflow_run_id"),
    [(True, 7), (1, "9" * 5000)],
)
def test_package_provenance_rejects_ambiguous_or_unbounded_manifest_metadata(
    monkeypatch, tmp_path, schema_version, workflow_run_id
):
    import hashlib
    executable = tmp_path / "Vyom.exe"
    executable.write_bytes(b"exe bytes")
    digest = hashlib.sha256(executable.read_bytes()).hexdigest()
    manifest = {
        "schema_version": schema_version,
        "phase_id": "M10.4",
        "source_commit": "c" * 40,
        "workflow_run_id": workflow_run_id,
        "exe_file": "Vyom.exe",
        "exe_sha256": digest,
    }
    (tmp_path / "package_manifest.json").write_text(
        json.dumps(manifest), encoding="utf-8"
    )
    monkeypatch.setattr(diagnostic_runner.sys, "frozen", True, raising=False)
    monkeypatch.setattr(diagnostic_runner.sys, "executable", str(executable))
    result = diagnostic_runner._package_provenance({"sha256": digest})
    assert result["status"] == "unavailable"
    assert result["reason"] == "package_manifest_metadata_invalid_or_exe_hash_unavailable"


@pytest.mark.parametrize(
    ("provenance", "expected_status"),
    [
        (
            {"status": "matched", "source_commit": "d" * 40,
             "workflow_run_id": 12345, "exe_sha256": "e" * 64},
            "pass",
        ),
        ({"status": "not_applicable"}, "info"),
        ({"status": "mismatch", "reason": "hash_mismatch"}, "fail"),
        ({"status": "unavailable", "reason": "package_manifest_missing"}, "fail"),
    ],
)
def test_diagnostics_expose_package_provenance_as_an_automated_check(
    monkeypatch, provenance, expected_status
):
    monkeypatch.setattr(
        diagnostic_runner,
        "_system_facts",
        lambda: {
            "os_name": "Linux",
            "os_release": "test",
            "os_version": "test",
            "architecture": "x86_64",
            "python_version": "3.11.0",
            "python_implementation": "CPython",
            "is_frozen_executable": False,
            "physical_memory_mb": {
                "total_mb": 3500, "available_mb": 1800, "load_percent": None
            },
        },
    )
    monkeypatch.setattr(diagnostic_runner, "_module_available", lambda _name: True)
    monkeypatch.setattr(
        diagnostic_runner, "_microphone_device_count", lambda: (1, None)
    )
    monkeypatch.setattr(diagnostic_runner, "_sapi_voice_count", lambda: None)
    monkeypatch.setattr(
        diagnostic_runner, "_package_provenance", lambda _executable: provenance
    )
    monkeypatch.setenv("VYOM_ALLOW_PAID_API", "false")

    facts, checks = diagnostic_runner.collect_automated_diagnostics()
    check = next(item for item in checks if item["id"] == "package_provenance")

    assert facts["package_provenance"] == provenance
    assert check["status"] == expected_status
    if expected_status == "pass":
        assert "unsigned" in check["detail"].lower()
        assert "12345" in check["detail"]
    elif expected_status == "fail":
        assert "could not be verified" in check["detail"].lower()



def test_package_provenance_rejects_duplicate_manifest_keys(monkeypatch, tmp_path):
    import hashlib
    executable = tmp_path / "Vyom.exe"
    executable.write_bytes(b"exe bytes")
    digest = hashlib.sha256(executable.read_bytes()).hexdigest()
    manifest = (
        '{"schema_version":1,"schema_version":1,"phase_id":"M10.4",'
        '"source_commit":"' + "a" * 40 + '","workflow_run_id":7,'
        '"exe_file":"Vyom.exe","exe_sha256":"' + digest + '"}'
    )
    (tmp_path / "package_manifest.json").write_text(manifest, encoding="utf-8")
    monkeypatch.setattr(diagnostic_runner.sys, "frozen", True, raising=False)
    monkeypatch.setattr(diagnostic_runner.sys, "executable", str(executable))

    result = diagnostic_runner._package_provenance({"sha256": digest})

    assert result["status"] == "unavailable"
    assert result["reason"] == "package_manifest_unreadable_or_invalid_json"
    assert "source_commit" not in result
    assert "exe_sha256" not in result
