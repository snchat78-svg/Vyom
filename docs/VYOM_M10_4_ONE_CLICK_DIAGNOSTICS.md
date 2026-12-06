# Vyom M10.4 — One-Click Device Diagnostics

**Status:** automated diagnostics are implemented. Exact-SHA run #748 verified the preceding baseline; this single-owner manual-evidence correction still requires its own exact-SHA CI and target-device review.

## Run it

Start the packaged **Vyom.exe** on a supported Windows PC. At the normal Vyom prompt, enter **diagnostics** or **3**. No separate Python installation, paid API, model download, or network connection is needed.

The runner writes a timestamped JSON report to **Documents\VyomDiagnostics**. If that location is not writable, it tries the Windows temporary directory. The report prints its exact location.

## Automated, read-only checks

- Windows version against the current Windows 8.1 / version 6.3 Python 3.11 baseline.
- Total and currently available physical RAM, without inventing a pass/fail RAM threshold.
- Presence of the core reasoning, action, UI, and voice module paths.
- SpeechRecognition, PyAudio, pyttsx3, and pywinauto dependency availability.
- Microphone device enumeration count only; no audio is recorded.
- Count of registered Windows SAPI voices only; no speech is played.
- Whether the paid-provider environment override is enabled.
- Running executable filename and SHA-256, without storing its full path.

## Manual acceptance is collected once

The diagnostics command does **not** ask manual application questions. It writes a
read-only report with \`manual_evidence_status: "not_collected"\`,
\`manual_acceptance: []\`, and identifies
\`vyom_windows_acceptance.ps1\` as the only manual evidence collector.

After the package-matched preflight and harmless clean-exit smoke both pass,
run the packaged PowerShell collector once with
\`-CollectManualEvidence -RequirePackageManifest\`. It owns the ten manual
acceptance checks and saves their user-entered observations in
\`M10_4_target_device_evidence.json\`. This avoids repeating the same tests in
two different reports and prevents conflicting manual status sets.

Pass, fail, block, and not_run are accepted by that collector. A pass, fail, or
block requires a short non-sensitive observation; blank or redacted notes remain
not_run. Never enter passwords, API keys, transcripts, clipboard contents, or
private document text.

## Safety and evidence limits

This is an automated environment diagnostic, not an independent examiner. It does not launch or close applications, click, type into other apps, capture the screen, record audio, change system settings, install packages, download models, or make network requests. It does not prove that speech was audible, that Hindi STT understood a sentence, or that a UI/task workflow succeeded.

Manual observations are collected separately by the package-matched PowerShell collector, are user-entered, and are not independently verified. The automated diagnostic report does not contain manual acceptance results. Device compatibility and automated check results do not clear the M10.4 release gate. Share both reports for review; do not change a not_run or fail result to pass without rerunning the actual test.

M10.4 remains active until supported-device evidence and manual failures are reviewed and remediated. M10.5 must not start based on a green CI run or diagnostic report alone.


## Safe writable-folder probe

Before saving diagnostics, Vyom verifies the report directory using a uniquely named, exclusively created temporary file inside that directory. It closes and removes only the file created by that check. A pre-existing file named `.vyom_diagnostic_write_test` is left untouched, and concurrent diagnostics runs do not share a fixed probe filename.


## Diagnostic JSON write integrity

The diagnostics report filename includes microseconds to avoid same-second name collisions. The complete JSON is serialized first, then written to a uniquely named temporary file in the report directory, flushed and synced, and committed with `os.replace`. The temporary file is always cleaned after a failed write/replace. If serialization or replacement fails, a previous completed destination remains intact; no partially written JSON is published under the final filename. This protects report-file integrity.


## Saved-report status field

Each successfully saved `Vyom_Diagnostic_*.json` now contains `report_write_status: "saved"` in the JSON itself, not only in the in-memory return value. If report persistence fails, the returned diagnostic result is marked `report_write_status: "failed"` and the runner prints a clear failure message; it does not claim that an unsaved report exists.


## Report serialization failure handling

The one-click runner now treats expected report serialization errors (`TypeError` and `ValueError`) the same as filesystem write errors. It returns `report_write_status: "failed"` and displays the save failure instead of allowing the diagnostics flow to terminate with an unhandled exception. No final JSON is claimed or created on this path.
