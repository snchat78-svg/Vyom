VYOM M10.4 TARGET-DEVICE PACKAGE
=================================

This package contains:
- Vyom.exe
- vyom_windows_acceptance.ps1
- M10_4_WINDOWS_ACCEPTANCE.md
- ONE_CLICK_DIAGNOSTICS.md
- package_manifest.json (source commit, workflow run ID, and exact Vyom.exe SHA-256)
- this README

No Python installation is required for the EXE or preflight script.

STEP 1 — EXTRACT
Extract every package file into one normal local folder. Keep Vyom.exe and
vyom_windows_acceptance.ps1 together. Do not run this package from inside the
ZIP viewer.

STEP 2 — CHECK WINDOWS VERSION AND RUN A HARMLESS PREFLIGHT
Open Command Prompt in the extracted folder and run:

powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\vyom_windows_acceptance.ps1 -ExePath .\Vyom.exe -OutputPath .\M10_4_preflight.json -AttemptLaunchSmokeTest -RequirePackageManifest

The script checks OS version, visible RAM, EXE presence/hash/size and, only if
the OS is supported, sends the harmless "exit" command to the EXE. With -RequirePackageManifest it also
checks that package_manifest.json names the source commit and workflow run and
that its expected SHA-256 matches this exact Vyom.exe. A missing or mismatched
manifest blocks launch. It does not record audio, click other apps, or modify
your documents. It creates M10_4_preflight.json in this folder, including the
source commit and expected/actual executable hashes. The smoke report records only its status, exit code, goodbye marker and exception type; raw stdout/stderr text is not saved.

IMPORTANT COMPATIBILITY GATE
The current EXE uses the Python 3.11 runtime baseline, which supports Windows
8.1/version 6.3 and newer. Windows 8.0/version 6.2 is unsupported for this
build. If the report says blocked_unsupported_os or the command returns exit
code 2, stop here; do not mark app tests as passed. Exit code 3 means the
required package manifest is missing; re-extract all files from the same
official artifact and repeat the preflight. A manifest/hash mismatch returns
exit code 1 and also blocks launch. A separately reviewed packaging decision
would be needed to support Windows 8.0. Do not install Python just to run these
checks.

STEP 3 — TEST THE ACTUAL AUDIO OUTPUT
After a supported-device preflight, start Vyom.exe normally. At the main Vyom
console prompt, type:

audio test

Vyom plays three separate outputs through the Windows default audio route:
1. A short local tone.
2. An English SAPI voice phrase.
3. The normal Hindi TTS route.

After playback, tell the console which outputs you actually heard. Use the
result to separate a Windows speaker/output-device problem from an SAPI or
Hindi-TTS route problem. If none is audible, check the Windows default playback
device, master volume, and Vyom application volume in Volume Mixer, then use
the Windows playback-device Test action. Do not mark audio as passed merely
because a playback API returned successfully; the user must actually hear it.

STEP 4 — RUN VYOM'S ONE-CLICK SELF-TEST
At the Vyom prompt, type diagnostics (or 3) and press Enter. The diagnostic
checks core module availability, OS version, RAM, voice/UI dependencies,
microphone device listing, registered Windows SAPI voices, and the paid-provider
override. It then guides you through the same ten M10.4 manual checks. Blank
or invalid statuses remain not_run. A pass/fail/block also requires a short,
non-sensitive observation; a blank, whitespace-only, or credential-redacted
note downgrades the result to not_run. The JSON report is saved under
Documents\\VyomDiagnostics (or the Windows temporary folder if Documents is
not writable). Attach that JSON report for review. It contains no audio
recording, transcript, API key, or document data.

The one-click diagnostic does not launch other applications, click controls,
change settings, install anything, or make network requests. It cannot
independently prove audible Hindi speech, recognition quality, UI grounding,
or task success. Those observations remain user-entered and require review.

STEP 5 — ONLY IF THE OS IS SUPPORTED, COLLECT THE POWERSHELL ACCEPTANCE REPORT
After the first report confirms a supported OS and the EXE starts/exits
successfully, run:

powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\vyom_windows_acceptance.ps1 -ExePath .\Vyom.exe -OutputPath .\M10_4_target_device_evidence.json -AttemptLaunchSmokeTest -CollectManualEvidence -RequirePackageManifest

The collector also enforces the prerequisite: if the harmless launch/clean-exit
smoke is omitted or does not pass, it records all ten manual checks as block
and does not ask for manual pass/fail entries. Resolve the startup/exit problem,
then rerun the complete command above. A preflight-only report is not permission
to mark application behavior as passed.

Answer each checklist prompt based only on a test you actually performed:
pass, fail, block, or not_run. Blank or invalid statuses remain not_run.
For pass/fail/block, provide a short, non-sensitive observation; otherwise
the result is saved as not_run. Credential-like notes are redacted and cannot
support a pass/fail/block result. Do not enter passwords, API keys, private
transcripts, clipboard content, or personal file contents.

STEP 6 — RETURN THE REPORTS
Attach M10_4_preflight.json, the generated Vyom_Diagnostic_*.json, and, if collected,
M10_4_target_device_evidence.json
in the Vyom project chat so the evidence can be reviewed. These are
user-entered reports and are not independently verified until reviewed.
Do not edit not_run entries to pass.

The actual target-device gate remains open until supported-device evidence is
reviewed. GitHub Actions results alone are not proof of your PC's behavior.


REPORT FILE INTEGRITY
The collector writes JSON to a unique temporary file beside the destination, then
atomically replaces an existing report or moves a new report into place. Temporary
files are cleaned after the write attempt. A failed replacement preserves the prior
completed report; it does not create a partial JSON file at the final path. This does
not independently verify user-entered acceptance notes.
