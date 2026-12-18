"""M10.4 static contract checks for target-device evidence collection.

These checks do not claim that a real Windows device, microphone or UI was tested.
"""
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = (ROOT / "tools" / "vyom_windows_acceptance.ps1").read_text(encoding="utf-8")


def test_m10_4_keeps_preflight_as_default_and_manual_collection_opt_in():
    assert '[switch]$AttemptLaunchSmokeTest' in SCRIPT
    assert '[switch]$CollectManualEvidence' in SCRIPT
    assert 'scope = "preflight_only_not_device_acceptance"' not in SCRIPT  # scope is now explicitly selected by mode
    assert "preflight_only_not_device_acceptance" in SCRIPT
    assert "target_device_manual_evidence_user_entered_not_independently_verified" in SCRIPT


def test_m10_4_manual_evidence_cannot_be_collected_as_github_device_evidence():
    assert '$environmentKind -eq "github_actions_runner"' in SCRIPT
    assert "Manual evidence collection is disabled on GitHub Actions" in SCRIPT
    assert "target_device_blocked_unsupported_os" in SCRIPT
    assert "target_device_blocked_missing_exe" in SCRIPT


def test_m10_4_manual_results_are_explicit_and_invalid_entries_stay_not_run():
    for status in ('"pass"', '"fail"', '"block"', '"not_run"'):
        assert status in SCRIPT
    assert "Unrecognized status; leaving this test not_run." in SCRIPT
    assert "Manual evidence is user-entered and is not independently verified" not in SCRIPT
    assert "not independently verified" in SCRIPT


def test_m10_4_evidence_notes_are_bounded_and_credential_like_text_is_redacted():
    assert "$enteredNote.Length -gt 240" in SCRIPT
    assert "[redacted: note matched a credential-like pattern]" in SCRIPT
    assert "Do not enter passwords, API keys, private transcripts, or personal file contents." in SCRIPT


def test_m10_4_manual_collector_includes_the_documented_screen_observation_gate():
    checklist = (
        ROOT / "docs" / "VYOM_M10_4_WINDOWS_ACCEPTANCE.md"
    ).read_text(encoding="utf-8")

    assert 'id = "screen_observation"' in SCRIPT
    assert "| screen_observation |" in checklist


def test_m10_4_workflow_builds_and_uploads_single_target_device_package():
    workflow = (ROOT / ".github" / "workflows" / "vyom.yml").read_text(encoding="utf-8")
    package_readme = (
        ROOT / "docs" / "VYOM_M10_4_TARGET_DEVICE_PACKAGE_README.txt"
    ).read_text(encoding="utf-8")

    assert "Prepare M10.4 target-device package" in workflow
    assert "Vyom_M10_4_Target_Device_Package.zip" in workflow
    assert "name: Vyom_M10_4_Target_Device_Package" in workflow
    assert 'Copy-Item -LiteralPath "dist/Vyom.exe"' in workflow
    assert 'Copy-Item -LiteralPath "tools/vyom_windows_acceptance.ps1"' in workflow
    assert 'Copy-Item -LiteralPath "docs/VYOM_M10_4_WINDOWS_ACCEPTANCE.md"' in workflow
    assert "README_FIRST.txt" in workflow
    assert "No Python installation is required for the EXE or preflight script." in package_readme
    assert "Windows 8.0/version 6.2 is unsupported" in package_readme
    assert "-CollectManualEvidence" in package_readme
    assert "not_run" in package_readme
    assert "M10_4_preflight.json" in package_readme
    assert "package_manifest.json" in package_readme
    assert "-RequirePackageManifest" in package_readme



def test_m10_4_package_manifest_is_required_for_manual_acceptance_and_binds_the_exe_hash():
    assert '[switch]$RequirePackageManifest' in SCRIPT
    assert '$packageManifestRequired = ($RequirePackageManifest -or $CollectManualEvidence)' in SCRIPT
    assert 'package_manifest.json' in SCRIPT
    assert 'check_id = "package_manifest_match"' in SCRIPT
    assert 'expected_exe_sha256 = $packageManifestExpectedHash' in SCRIPT
    assert 'actual_exe_sha256 = $exeHash' in SCRIPT
    assert 'target_device_blocked_package_manifest' in SCRIPT
    assert 'skipped_package_manifest_unverified' in SCRIPT
    assert 'if ($scriptExitCode -eq 0) { $scriptExitCode = 3 }' in SCRIPT


def test_m10_4_workflow_generates_package_manifest_from_exact_commit_and_executable_hash():
    workflow = (ROOT / ".github" / "workflows" / "vyom.yml").read_text(encoding="utf-8")
    assert '$sourceCommit = [string]$env:GITHUB_SHA' in workflow
    assert '$workflowRunId = [long]$env:GITHUB_RUN_ID' in workflow
    assert 'exe_sha256 = $exeHash' in workflow
    assert 'package_manifest.json' in workflow



def test_m10_4_manual_evidence_requires_a_successful_clean_exit_smoke():
    manual_collection = SCRIPT.split(
        "if ($CollectManualEvidence) {", 1
    )[1].split("$manualStatuses =", 1)[0]

    gate = 'elseif (-not $AttemptLaunchSmokeTest -or $launch.status -ne "pass") {'
    assert gate in manual_collection
    assert '"target_device_blocked_launch_smoke"' in manual_collection
    assert '$item.status = "block"' in manual_collection
    assert "harmless launch/clean-exit smoke test did not pass." in manual_collection
    assert "harmless launch/clean-exit smoke test was not run." in manual_collection
    assert manual_collection.index(gate) < manual_collection.index(
        'Write-Host "TARGET-DEVICE ACCEPTANCE'
    )


def test_m10_4_manual_status_requires_usable_non_sensitive_observation():
    manual_collection = SCRIPT.split(
        "if ($CollectManualEvidence) {", 1
    )[1].split("$manualStatuses =", 1)[0]

    assert "required for pass/fail/block" in manual_collection
    assert "$noteWasRedacted = $false" in manual_collection
    assert "([string]::IsNullOrWhiteSpace($enteredNote) -or $noteWasRedacted)" in manual_collection
    assert '$item.status = "not_run"' in manual_collection
    assert "usable non-sensitive observation is required" in manual_collection



def test_m10_4_launch_smoke_report_does_not_persist_raw_process_output():
    assert "stdout_excerpt" not in SCRIPT
    assert "stderr_excerpt" not in SCRIPT
    assert "error_type = $null" in SCRIPT
    assert "$launch.error_type = $_.Exception.GetType().Name" in SCRIPT
    assert "$null = $stderrTask.Result" in SCRIPT
    assert "goodbye_detected = $false" in SCRIPT

    acceptance = (
        ROOT / "docs" / "VYOM_M10_4_WINDOWS_ACCEPTANCE.md"
    ).read_text(encoding="utf-8")
    assert "Neither stream is copied into the JSON report" in acceptance



def test_m10_4_report_is_staged_and_committed_atomically():
    output_writer = SCRIPT.split(
        "$json = ConvertTo-Json -InputObject $report -Depth 8", 1
    )[1].split('Write-Host ("M10.4 preflight report written: "', 1)[0]

    assert "$temporaryOutputPath = Join-Path $outputDirectory" in output_writer
    assert "[System.IO.Path]::GetFileName($outputFullPath)" in output_writer
    assert "WriteAllText($temporaryOutputPath" in output_writer
    assert "[System.IO.File]::Replace($temporaryOutputPath, $outputFullPath, $null)" in output_writer
    assert "[System.IO.File]::Move($temporaryOutputPath, $outputFullPath)" in output_writer
    assert "finally {" in output_writer
    assert "Remove-Item -LiteralPath $temporaryOutputPath -Force -ErrorAction SilentlyContinue" in output_writer


def test_m10_4_powershell_collector_redacts_quoted_and_platform_credentials():
    pattern_line = next(
        line for line in SCRIPT.splitlines()
        if "$credentialNotePattern =" in line
    )
    for token_family in (
        "passphrase",
        "access[_ -]?token",
        "refresh[_ -]?token",
        "session[_ -]?token",
        "oauth[_ -]?token",
        "private[_ -]?key",
        "authorization",
        "AKIA",
        "gh[pousr]_",
        "xox[baprs]-",
    ):
        assert token_family in pattern_line
    assert "if ($enteredNote -match $credentialNotePattern)" in SCRIPT
    assert '[redacted: note matched a credential-like pattern]' in SCRIPT
    assert '([string]::IsNullOrWhiteSpace($enteredNote) -or $noteWasRedacted)' in SCRIPT


def test_m10_4_powershell_redaction_covers_quoted_values_with_spaces():
    pattern_line = next(
        line for line in SCRIPT.splitlines()
        if "$credentialNotePattern =" in line
    )
    assert '""[^""]{1,}""' in pattern_line
    assert "''[^'']{1,}''" in pattern_line
    assert "noteWasRedacted" in SCRIPT

def test_m10_4_credential_assignment_redaction_covers_short_values():
    pattern = next(
        line for line in SCRIPT.splitlines()
        if "$credentialNotePattern =" in line
    )
    # Keyed secret assignments must redact even 1-character values.
    assert pattern.count("{1,}") == 3
    assert "{4,}" not in pattern



def test_m10_4_powershell_manifest_rejects_duplicate_json_keys_before_conversion():
    assert "function Test-JsonHasDuplicateObjectKeys" in SCRIPT
    assert "System.Collections.Generic.HashSet[string]" in SCRIPT
    assert "ConvertFrom-Json -InputObject $token" in SCRIPT
    duplicate_guard = "if (Test-JsonHasDuplicateObjectKeys -JsonText $manifestJson)"
    assert duplicate_guard in SCRIPT
    assert SCRIPT.index(duplicate_guard) < SCRIPT.index(
        "ConvertFrom-Json -InputObject $manifestJson"
    )
    assert 'throw "duplicate_package_manifest_key"' in SCRIPT
