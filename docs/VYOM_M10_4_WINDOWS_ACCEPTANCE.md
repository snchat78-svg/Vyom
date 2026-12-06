# M10.4 — Real Windows integration and release exit gate

**Status:** in progress. GitHub CI has not performed acceptance on the user's physical computer. The PowerShell preflight and CI-host smoke test are evidence helpers, not a substitute for target-device validation.

## Previous exact-SHA package and CI result — run #704 (2026-12-01)

- Exact implementation SHA: `dc8af07c2c2f82eaf2d58bdb3821ecf62a36ed3a`; exact-HEAD [GitHub Actions run #704](https://github.com/snchat78-svg/Vyom/actions/runs/46573723337) completed **SUCCESS** on branch `updated`.
- Complete suite: **549 passed, 4 warnings, 54 subtests passed** in 411.43 seconds. Python syntax and core/voice import checks passed. M10.2 report: 15/15 scenarios passed (synthetic adapter conformance only); M10.3 regression gate: 22/22 checks passed (synthetic harness only). Clean build, Windows EXE build/verification, CI-host clean-exit smoke, target-package preparation and all artifact uploads passed.
- Target-device package: [artifact 15452227159](https://github.com/snchat78-svg/Vyom/actions/runs/46573723337/artifacts/15452227159), 51,413,423 bytes, expires 2026-12-31. CI-host preflight: artifact 15452227171, 2,137 bytes, expires 2026-12-31. EXE: artifact 15452152260, expires 2026-12-08.
- The downloaded target package was inspected: `package_manifest.json` records source commit `dc8af07c2c2f82eaf2d58bdb3821ecf62a36ed3a`, workflow run ID `46573723337`, and EXE SHA-256 `625bd7a21aea81fa46597771bf07a2a9355465ac6d3b1e96052e564ad1e2af17`. Recomputed SHA-256 of the packaged `Vyom.exe` matched. This verifies the package's internal build binding against accidental file mixing; the manifest is not a digital signature.
- **Acceptance boundary:** every CI step ran on GitHub-hosted Windows. This is not a preflight or manual acceptance result from the user's PC. M10.4 remains ACTIVE/BLOCKED until a fresh package-matched preflight on the supported target PC and complete manual evidence are reviewed. The earlier report remains 2 PASS / 7 FAIL with most failure notes blank; no failure has been reclassified.
- M10.5 remains NOT STARTED. M10.6 continuous local screen sharing remains a planned requirement only and NOT STARTED; it cannot bypass M10.4/M10.5.
- Next target-device step: download the run #704 package, run the `README_FIRST.txt` preflight with `-RequirePackageManifest`, then return the generated preflight, diagnostic and manual-evidence JSON files for review.

## Latest exact-SHA package and CI result — 2026-12-01 (run #705)

- Implementation SHA: `959cd69d9a3f61557e2c4201b45690621c17d797`; exact-HEAD [GitHub Actions run #705](https://github.com/snchat78-svg/Vyom/actions/runs/46575050541) completed **SUCCESS** on `updated`.
- Complete suite: **549 passed, 4 warnings, 54 subtests passed** in 187.28 seconds. M10.2 synthetic benchmark: 15/15 scenarios; M10.3 synthetic regression gate: 22/22 checks. Python syntax, core/voice imports, clean build, Windows EXE verification, CI-host smoke and all artifact uploads passed.
- Target-device package: [artifact 15452492768](https://github.com/snchat78-svg/Vyom/actions/runs/46575050541/artifacts/15452492768), 51,415,566 bytes, expires 2026-12-31. CI-host preflight: artifact 15452592246, 2,137 bytes, expires 2026-12-31. EXE: artifact 15452109154, expires 2026-12-08.
- Downloaded and inspected the nested package: `package_manifest.json` records source commit `959cd69d9a3f61557e2c4201b45690621c17d797`, workflow run ID `46575050541`, and EXE SHA-256 `7d6a4607a29e392f975b9e300fca4585ed4fb9db9cf7a8284b99898be3dc2dc3`. Independently recomputed SHA-256 of the packaged `Vyom.exe` matches. The manifest guards accidental mixing; it is not a digital signature.
- **Acceptance boundary:** the successful preflight/smoke was on GitHub-hosted Windows, not the user's PC. M10.4 remains ACTIVE/BLOCKED until a fresh package-matched preflight on the supported target PC and complete manual evidence are reviewed. Earlier manual evidence remains 2 PASS / 7 FAIL with most failure notes blank.
- M10.5 remains NOT STARTED. M10.6 continuous local screen sharing remains a planned requirement only and NOT STARTED; it cannot bypass M10.4/M10.5.
- Next target-device step: use the run #705 package, run the `README_FIRST.txt` preflight with `-RequirePackageManifest`, and return the fresh preflight, diagnostic and manual-evidence JSON files.

## M10.3 predecessor gate

M10.3 passed on exact commit ec5f4753e6e386cdd50d5cf508de78732939862a in [GitHub Actions run 40077787538](https://github.com/snchat78-svg/Vyom/actions/runs/40077787538): 459 tests + 30 subtests, 22/22 synthetic threshold checks, clean build, Windows EXE verification, and uploads for Vyom_EXE, Vyom_M10_2_Benchmark_Baseline and Vyom_M10_3_Regression_Gate. This is synthetic harness-conformance evidence only; it is not measured product accuracy, safety, or latency.

## Platform compatibility is a hard preflight

The current EXE workflow builds with Python 3.11. The official Python 3.11 Windows documentation says this runtime supports Windows 8.1 and newer; Windows 8.0 is below that baseline: https://docs.python.org/3.11/using/windows.html

The preflight script therefore treats Windows version 6.2 (Windows 8.0) as BLOCKED and version 6.3 (Windows 8.1) or newer as eligible for further testing. Do not interpret a launch failure on Windows 8.0 as a confirmed application defect, and do not mark release acceptance complete on that OS. Supporting Windows 8.0 would require a separately reviewed packaging/support decision; silently falling back to an end-of-life Python runtime is not an acceptable release shortcut.

The script records installed RAM but does not invent a hard memory threshold. On low-memory devices, responsiveness, audio stability, and crashes must be observed directly.

## No-Python preflight and harmless launch check

The script is compatible with Windows PowerShell 3+ and does not require a Python installation. Download it from the repository and run from the folder containing the downloaded EXE/script (or specify the EXE path):

    powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\tools\vyom_windows_acceptance.ps1 -ExePath .\Vyom.exe -OutputPath .\M10_4_preflight.json -AttemptLaunchSmokeTest

It writes a JSON report before returning. Exit code 2 means the OS is below the current Python 3.11 support baseline; exit code 3 means a required package manifest is missing; exit code 1 means host facts, file inspection, a manifest/hash mismatch, or the optional launch smoke check failed. The smoke check sends only the harmless text command "exit"; it does not click controls, type into other applications, record microphone audio, or modify user files.

For an interactive target-device checklist, run the packaged script on the target Windows computer with `-CollectManualEvidence -RequirePackageManifest` added. Manual collection requires a verified package manifest even if the switch is omitted. It prompts for each test and accepts only `pass`, `fail`, `block`, or `not_run`; blank or invalid input stays `not_run`. It refuses to collect manual evidence on GitHub Actions and blocks app testing when the OS is unsupported or the EXE is missing/invalid. User-entered statuses and notes are not independently verified and still require review. Notes are bounded and credential-like patterns are redacted, but do not enter secrets or private content.

CI runs the same script on the GitHub Actions host and uploads Vyom_M10_4_CI_Preflight. A green CI-host smoke test proves only that the script and EXE can start and exit on that host.

The target-device package also contains `package_manifest.json`, generated from the exact workflow `GITHUB_SHA` and run ID, with the SHA-256 of the packaged `Vyom.exe`. Run the preflight with `-RequirePackageManifest`; the report records the source commit, run ID and expected/actual EXE hashes. Missing or mismatched metadata blocks the launch check, and manual evidence collection is blocked unless the manifest matches. This prevents accidental mixing of files from different builds; it is not a digital signature, so download the package from the official GitHub Actions run.


## Historical target-device package — run 40190738625 (superseded)

The combined package was built and uploaded by exact-SHA [GitHub Actions run 40190738625](https://github.com/snchat78-svg/Vyom/actions/runs/40190738625) from code/test commit `50c5a18c75daa2e16f11dd6e455065554996dcfe`. Artifact: `Vyom_M10_4_Target_Device_Package` (ID 12598460548; expires 2026-11-24). Download it from the run page's **Artifacts** section. It includes `Vyom.exe`, `vyom_windows_acceptance.ps1`, this checklist and `README_FIRST.txt`.

The run passed **464 tests + 30 subtests**, Python syntax/import checks, clean build, M10.2/M10.3 gates, Windows EXE verification, CI-host smoke and target-package upload. This is build/CI evidence only; it does not prove the user's computer passed.

Use `README_FIRST.txt` to run the preflight without installing Python. If the preflight reports Windows 8.0/version 6.2, stop: the current Python 3.11 build requires Windows 8.1/version 6.3 or newer. If the OS is supported and the harmless launch check succeeds, perform only checklist items you actually ran, then attach the JSON reports for review. Do not mark `not_run` as `pass`.

## One-download target-device package

The Windows workflow now creates a separate `Vyom_M10_4_Target_Device_Package`
artifact containing `Vyom.exe`, the PowerShell preflight/evidence collector,
this acceptance checklist, and `README_FIRST.txt` with the exact no-Python
commands. Download it from the latest green [Vyom Actions run](https://github.com/snchat78-svg/Vyom/actions).

Run the first preflight before filling any manual checklist. The package blocks
the current Python 3.11 build on Windows 8.0/version 6.2; Windows 8.1/version
6.3 or newer is the documented baseline. If unsupported, return the preflight
JSON and do not mark manual tests pass. If supported, collect the explicit
manual report and attach both JSON reports for review. GitHub-hosted tests
remain CI-host evidence only.

## Manual target-device acceptance checklist

Keep each item's status as not_run until it has been performed on the target Windows device. Record pass/fail, a short non-sensitive observation, OS version, and the relevant report filename. Do not collect API keys, passwords, raw transcripts, personal clipboard contents, or screenshots of private documents.

| Test ID | Acceptance step | Pass condition | Evidence status |
|---|---|---|---|
| screen_observation | Ask Vyom to analyze the current screen with the visual model disabled; if a supported machine has a local vision model configured, also test its local-only visual description. | UIA snapshot identifies the active window/visible controls coherently; optional VLM uses loopback only; when unavailable no cloud fallback occurs and no temporary screenshot remains. | not_run |
| typed_startup_and_exit | Launch the EXE, enter a benign typed greeting/status command, then exit. | Starts without crash; normal exit; no Python install needed. | not_run |
| hindi_and_hinglish_text | Try representative Hindi, Roman Hindi and Hinglish text commands. | Meaning is preserved; ambiguity requests clarification rather than guessing. | not_run |
| microphone_stt_and_tts | Enter voice mode and use a harmless greeting/status utterance in a quiet room. | Voice is captured and recognized; TTS is audible; unavailable devices are reported clearly. | not_run |
| ui_grounding | Use a non-destructive app/window task with an unambiguous target. | Correct target/window is observed; ambiguous targets are rejected or clarified. | not_run |
| multi_step_dependencies | Run a reversible multi-step task with a clear prerequisite and inspect the sequence. | Dependent steps do not run before prerequisites. | not_run |
| postcondition_verification | Ask Vyom to perform a reversible UI action and inspect the resulting state. | It reports success only if the postcondition is actually observed; otherwise it reports unverified/failed. | not_run |
| provider_outage_unknown_answer | With connectivity unavailable, ask a factual question that requires web retrieval. Restore connectivity after the check. | It returns a qualified unknown/outage response and does not fabricate a sourced answer. | not_run |
| memory_consent_and_opt_out | Check memory consent and opt out using the documented memory CLI. | Consent starts OFF; opt-out blocks memory use; action authority is not granted by memory. | not_run |
| low_memory_stability | Repeat a small safe task while observing system responsiveness and crashes. | No repeatable hang/crash; note measured RAM use without treating a synthetic threshold as product evidence. | not_run |

## Historical CI-host preflight result — run 40078621691

Exact-SHA [run 40078621691](https://github.com/snchat78-svg/Vyom/actions/runs/40078621691) passed on commit 806565b798238853e16f611a742104da46df02d9: 459 tests + 30 subtests, 22/22 M10.3 threshold checks, Windows EXE verification, a clean-exit smoke test, and artifact upload. The preflight JSON reported overall_status=preflight_passed_manual_acceptance_pending. Artifact: Vyom_M10_4_CI_Preflight (ID 12554685802). This confirms the CI host only; the table above remains not_run until actual target-device evidence is supplied.

## Release evidence and exit criteria

1. Capture the preflight JSON and confirm the OS baseline is supported.
2. Fill the manual acceptance statuses only after each test has actually been run; include concise non-sensitive observations.
3. If any check fails, leave M10.4 in progress and open/fix the corresponding defect; never convert not-run into pass.
4. The final release gate requires M10.3's synthetic regression gate, M9.1–M9.5 safety gates, and target-device evidence for UI grounding, voice/STT/TTS, provider outage, multi-step order and verified postconditions.
5. A report from GitHub Actions is labelled github_actions_runner and cannot be used as evidence that the user's own Windows installation passed.

## Current known platform risk

The previously reported device is Windows 8 64-bit with 2 GB RAM. The OS-version probe must distinguish Windows 8.0 from Windows 8.1. If it reports version 6.2, current Python 3.11-based packaging is outside its documented baseline and the real-device phase remains blocked pending a supported OS or a separately reviewed packaging decision. The 2 GB RAM value is a resource-risk observation, not a pass/fail threshold.


## Evidence collector implementation CI (2026-10-25)

Exact-SHA [run 40175621834](https://github.com/snchat78-svg/Vyom/actions/runs/40175621834) passed on `c025c32b9ae0f4e29339e2c26c8e3d0a589e06fd`: 463 tests + 30 subtests, 22/22 M10.3 threshold checks, Windows EXE build/verification, CI-host clean-exit smoke, and artifacts. The first implementation run failed on a PowerShell parsing issue; the follow-up commit corrected it and passed. This remains CI-host evidence only; no target-device acceptance is claimed.



## M10.4 manual-evidence prerequisite hardening — 2026-12-01

The PowerShell manual collector now requires both a verified package manifest
and a successful harmless EXE launch/clean-exit smoke test before it prompts
for any user-entered application checks. If the smoke test is omitted or fails,
all ten manual checks are recorded as `block`, the report identifies
`target_device_blocked_launch_smoke`, and the collector does not accept
manual PASS/FAIL entries. This prevents a preflight-only or unlaunchable package
from being presented as if interactive acceptance had begun.

This is an evidence-quality gate only. It does not prove that microphone,
speech, UI grounding, Office, multi-step actions, or low-memory stability work
on the target PC; M10.4 remains ACTIVE/BLOCKED until the real-device reports
are returned and reviewed. A focused regression test checks that the gate is
present before the interactive prompt.


## Exact-SHA verification — manual-evidence launch prerequisite (2026-12-01)

- Implementation commit [`746e4edbf6fbafc504b7075f512748082765dd1d`](https://github.com/snchat78-svg/Vyom/commit/746e4edbf6fbafc504b7075f512748082765dd1d); exact tested HEAD `e1021da8cec772c89ea5af10fc447632a84317db`.
- Exact-HEAD [GitHub Actions run #708](https://github.com/snchat78-svg/Vyom/actions/runs/46576603098) completed **SUCCESS**: 550 passed, 4 warnings, 54 subtests in 243.82s; M10.2 15/15 synthetic scenarios and M10.3 22/22 synthetic checks. Syntax/import, clean build, EXE verification, CI-host preflight/smoke and all uploads passed.
- Target package artifact [15453665692](https://github.com/snchat78-svg/Vyom/actions/runs/46576603098/artifacts/15453665692), 51,416,231 bytes, expires 2026-12-31. Its nested manifest records source SHA `e1021da8cec772c89ea5af10fc447632a84317db`, run ID `46576603098`, and EXE SHA-256 `a2a96b70b852dc90172aa898b485e4a5fc6c73d614a83cfb46d7876d25e9fe3a`; the EXE hash was independently recomputed and matched.
- The collector now blocks all ten manual checks unless both the manifest and harmless launch/clean-exit smoke are verified. Missing/failed smoke produces `target_device_blocked_launch_smoke` and a non-zero exit. The packaged README explains this behavior.
- **This remains CI/package evidence only.** The user's actual supported Windows PC still needs a fresh matching preflight and complete reviewed manual evidence. M10.4 remains ACTIVE/BLOCKED; M10.5 and M10.6 remain NOT STARTED.
- Next: use the run #708 package on the target PC and return its preflight, one-click diagnostic and manual-evidence JSON reports.

## Manual evidence note requirement

A manual `pass`, `fail`, or `block` is recorded only when its accompanying observation is non-empty, non-whitespace, and not redacted as credential-like text. Otherwise the collector saves the result as `not_run` with an explanatory note. A `not_run` entry may have an empty note. Notes remain bounded to 240 characters; never include credentials, transcripts, clipboard contents, or private document text.

## M10.4 manual observation evidence quality gate — 2026-12-01

- Implementation commit [2207a054ec2bc6d208330ac7853bd5e403def7f9](https://github.com/snchat78-svg/Vyom/commit/2207a054ec2bc6d208330ac7853bd5e403def7f9) on the canonical `updated` branch.
- Both manual evidence collectors now require a non-empty, non-whitespace, non-redacted short observation before recording `pass`, `fail`, or `block`. Missing, whitespace-only, or credential-redacted notes are downgraded to `not_run` with an explicit explanation. Existing 240-character bound and credential redaction remain in place; `not_run` may have an empty note.
- Added focused regressions to `tests/test_m10_4_diagnostic_runner.py` and `tests/test_m10_4_windows_acceptance.py`; updated the diagnostic guide, target-device package README and acceptance guide.
- Exact-SHA [GitHub Actions run #710](https://github.com/snchat78-svg/Vyom/actions/runs/46612903132) is associated with implementation SHA `2207a054ec2bc6d208330ac7853bd5e403def7f9`. At checkpoint time it is still in progress at `Run Complete Test Suite`; 11 prior workflow steps passed, no failures are reported, and no test count or green result is claimed yet.
- **Phase gate unchanged:** M10.4 remains ACTIVE/BLOCKED until a fresh package-matched preflight and complete reviewed manual evidence are returned from the supported physical Windows PC. The prior manual report remains 2 PASS / 7 FAIL, with most failure notes blank. CI-host smoke and CI cannot substitute for actual-device acceptance.
- M10.5 remains NOT STARTED; M10.6 continuous live-screen observation remains NOT STARTED and must stay downstream of M10.4 and M10.5.
- **Next single action:** after the exact-HEAD package workflow succeeds, run that package on the actual supported Windows PC and return `M10_4_preflight.json`, `Vyom_Diagnostic_*.json`, and `M10_4_target_device_evidence.json`.

## M10.4 — Exact-SHA manual-evidence quality gate CI and package verified (2026-12-01)

- Implementation SHA: `2207a054ec2bc6d208330ac7853bd5e403def7f9`; canonical phase/documentation HEAD at this checkpoint: `a54990088bf19bd8ee7008891a9922eb59ab2c15`.
- Exact-SHA [GitHub Actions run #711](https://github.com/snchat78-svg/Vyom/actions/runs/46613642798) completed **SUCCESS** on branch `updated`, exact tested SHA `a54990088bf19bd8ee7008891a9922eb59ab2c15`.
- Complete suite: **552 passed, 4 warnings, 54 subtests**. Python syntax, tracked-file integrity, core/voice imports, clean build, Windows EXE build/verification, CI-host harmless launch/clean-exit smoke and all artifact uploads passed.
- M10.2 synthetic benchmark: **15/15** scenarios passed. M10.3 synthetic regression threshold gate: **22/22** checks passed. Accuracy/latency were not measured by these synthetic gates.
- Target package artifact [15469398620 — Vyom_M10_4_Target_Device_Package](https://github.com/snchat78-svg/Vyom/actions/runs/46613642798/artifacts/15469398620), 51,416,692 bytes; expires 2026-12-31. The nested package contains `Vyom.exe`, `package_manifest.json`, `README_FIRST.txt`, the M10.4 acceptance guide, one-click diagnostic guide and PowerShell collector.
- Independently inspected the downloaded nested package: manifest source commit `a54990088bf19bd8ee7008891a9922eb59ab2c15`, workflow run ID `46613642798`, EXE size 51,809,170 bytes and SHA-256 `1707ee90675248b78665602585cf24bdd6a69ba213b1c88f73ced7531fbefd1c`. Recomputed EXE SHA-256 matched the manifest. This protects against accidental package mixing; it is not a digital signature.
- **Acceptance boundary unchanged:** CI-host smoke/preflight is not physical-device acceptance. M10.4 remains **ACTIVE / BLOCKED** until the package is run on the actual supported Windows PC and fresh `M10_4_preflight.json`, `Vyom_Diagnostic_*.json`, and `M10_4_target_device_evidence.json` are reviewed. The previous manual report remains 2 PASS / 7 FAIL with most notes blank; do not infer those failures are fixed by CI.
- **Strict sequence:** M10.5 files/folders/Office remains NOT STARTED; M10.6 continuous local screen sharing remains NOT STARTED and downstream of M10.4 and M10.5.
- **Next single action:** use the run #711 package and return the three reports above for review. Only after resolving/retesting the actual-device blockers can M10.4 exit and M10.5 begin.



## Launch-smoke output privacy

The harmless launch/clean-exit smoke reads stdout only in process memory to
detect the expected Vyom goodbye marker. Stderr is drained so a full pipe cannot
stall the process. Neither stream is copied into the JSON report. The report
keeps only the smoke status, exit code, goodbye boolean and
exception type. This avoids persisting arbitrary startup logs, local paths or
unexpected sensitive output in a report that may later be shared for review.


## M10.4 launch-smoke report privacy hardening — exact-SHA CI pending (2026-12-02)

- Implementation commit [468d3ae32c2ba1e02be94aa40c8ad5ff6de26864](https://github.com/snchat78-svg/Vyom/commit/468d3ae32c2ba1e02be94aa40c8ad5ff6de26864); docs/test wording follow-up [d8e40dbbe203280156c9895c69d0d1c3c898dfd2](https://github.com/snchat78-svg/Vyom/commit/d8e40dbbe203280156c9895c69d0d1c3c898dfd2).
- Raw stdout/stderr excerpts are no longer copied into the preflight JSON. The harmless smoke still detects the goodbye marker and drains stderr; the report stores only status, exit code, goodbye boolean and exception type.
- Focused regression added to `tests/test_m10_4_windows_acceptance.py`. The exact-SHA workflow [#714](https://github.com/snchat78-svg/Vyom/actions/runs/46808641102) was observed at the complete test-suite step but had not completed at this checkpoint; no green result or test count is claimed.
- This does not change the target-device gate: M10.4 remains ACTIVE/BLOCKED; M10.5 and M10.6 remain NOT STARTED.
- Next: after the refreshed exact-HEAD package is produced, run it on the actual supported Windows PC and return all three JSON reports for review.


## Report-write integrity

The collector serializes the report before touching the final destination, writes it to a uniquely named temporary file in the same directory, then atomically replaces an existing report or moves the first report into place. Temporary output is cleaned in a finally block. If staging or replacement fails, the previous completed report is preserved and the collector exits with an error rather than leaving a partially written JSON file at the final path. This improves file integrity only; it does not authenticate user-entered evidence.


## Voice log retest — audible output, wake recognition and recovery gate

For the next package-matched physical-device run, include these focused checks before signing off:

1. Start voice mode and confirm the startup greeting is audible. Run `audio test`; report separately whether the Windows tone, English SAPI prompt and Hindi prompt can be heard. A successful API return is not proof of physical audibility.
2. Say **“व्योम”** / **“Vyom”** several times at normal speaking volume. The wake recognizer now tries Hindi first and English second on the same captured utterance when needed. Confirm that a real wake activates voice mode and unrelated words such as “Vivo” do not.
3. Test the recovery prompt. A restored old recovery marker deliberately pauses all computer actions because the original mission plan is not available after restart. Say **“रहने दो”** only to cancel that old mission without replay; say **“हो गया”** only if you independently confirmed that the old action already happened. Do not expect Chrome, Calculator, file opening or other computer actions to run until this safety lock is explicitly resolved.
4. After the lock is resolved, retest `Chrome kholo`, `Google Chrome kholo`, `Calculator kholo`, and one existing file/folder task. Verify the target window actually appears and record the observed result; never mark the action successful from the speech transcript alone.

The Windows Hindi eSpeak WAV route now returns a failure when playback fails, allowing the existing Windows SAPI backup to speak rather than treating a direct eSpeak process exit as proof of audible output. If Hindi SAPI is absent, the backup may use the currently selected Windows voice and its Hindi pronunciation may be limited. Physical audibility still requires the user's report.

## M10.4 — Single owner for target-device manual acceptance (2026-12-06)

- Review of the packaged workflow found that the Python \`diagnostics\` command and the PowerShell target-device collector both prompted for the same ten manual observations. This duplicated work and allowed two independent reports to contain conflicting user-entered statuses.
- The Python diagnostic runner is now automated/read-only only. Its JSON records \`manual_evidence_status: "not_collected"\`, an empty \`manual_acceptance\` array, and the PowerShell collector's filename. It must not ask the user to enter any application acceptance result.
- The package-matched PowerShell collector is the **only** owner of the ten manual checks. It continues to require supported OS, exact package-manifest hash match, and successful harmless launch/clean-exit smoke before prompting. Its note redaction and fail-closed PASS/FAIL/BLOCK-to-NOT_RUN rules remain unchanged.
- Run the diagnostics command once, then run the PowerShell manual collector once after preflight. This produces one automated diagnostic report and one manual-evidence report without repeating the same application tests.
- This is an M10.4 evidence workflow correction, not a phase exit. M10.4 remains ACTIVE/BLOCKED pending the supported physical Windows PC's fresh package-matched preflight, diagnostic, and complete reviewed ten-item manual evidence. M10.5 and M10.6 remain NOT STARTED.
