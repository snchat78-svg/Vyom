# Vyom Phase State — Canonical Cross-Chat Handoff

This is the authoritative phase register for continuing work across chats. Read it first before each phase, then verify the branch head, detailed checkpoint, roadmap, and the newest exact-commit GitHub Actions run. Chat history alone is not the source of truth.

## Repository
- Repository: [snchat78-svg/Vyom](https://github.com/snchat78-svg/Vyom)
- Active branch: `updated`
- Detailed phase history: [VYOM_PHASE_CHECKPOINTS.md](VYOM_PHASE_CHECKPOINTS.md)
- Ordered roadmap: [VYOM_MIND_DEVELOPMENT_ROADMAP.md](VYOM_MIND_DEVELOPMENT_ROADMAP.md)
- Reusable cross-project policy: [PHASE_CONTINUITY_STANDARD.md](PHASE_CONTINUITY_STANDARD.md)
- Cross-project navigation index: [CROSS_PROJECT_PHASE_INDEX.md](CROSS_PROJECT_PHASE_INDEX.md)

## Previous verified phase — M8
- **M8 — General reasoning / sourced-answer evaluation**
- Exact tested code/test commit: `0253010a1df4837a926631a63ad27042ce1f0d87`
- Exact-SHA GitHub Actions: [run 39899815866](https://github.com/snchat78-svg/Vyom/actions/runs/39899815866) — **success**.
- CI result: **395 tests passed, 30 subtests passed**; Python syntax, core/voice imports, clean build, Windows EXE build/verification and `Vyom_EXE` artifact upload all passed.
- Behavior: response handling now treats `answer_status` as authoritative over an inconsistent provider `success` flag. `conflicting_sources` remains unresolved; `unknown` and weak evidence do not promote answer text into a fact; source URLs are retained for sourced, inferred, weak, and conflicting results; inferred output is explicitly labelled as inference; provider-reported `known` status is not described as independent verification.
- Regression matrix: Hindi/English conflict responses; deliberately inconsistent success+conflict and success+unknown payloads; weak evidence; citation retention; sourced excerpt; inferred answer; provider outage; deterministic conversational fallback. Existing gateway/Local Qwen tests continue to cover Gemini 429 fallback and offline/configuration cases.
- Limitations: provider status/evidence metadata is not independent proof. Source quality and conflict detection remain bounded heuristics. GitHub CI does not prove live network/TLS quality or actual user-machine microphone/desktop acceptance.

## Previous verified phase — M7.7
- **M7.7 — Source-quality evaluation**
- Exact tested code/test commit: `98d7855c83b35cc37dadc01c4245c3803219394f`
- Exact-SHA CI: [run 39785293786](https://github.com/snchat78-svg/Vyom/actions/runs/39785293786) — **success**.
- CI result: **385 tests passed, 28 subtests passed**; syntax/import checks, clean build, Windows EXE build/verification and `Vyom_EXE` artifact upload all passed.
- Behavior: each retrieved source now exposes a bounded metadata assessment for explicit publication freshness, excerpt sufficiency/boilerplate, attribution, specificity and duplicate/repost signals within the currently retrieved set. Missing or unparsable dates remain `unknown`; the score is not a probability of truth. Quality metadata is returned both per source and under `evidence.source_quality`.
- Safety: a very short/boilerplate or weak-metadata primary excerpt becomes `answer_status=unknown` while retaining the citation. Numeric and semantic conflict outcomes keep precedence; quality scores never select a winner or upgrade source claims into proven facts.
- Limitations: this is a bounded heuristic, not independent publisher verification or broad originality search. Repost detection compares only retrieved excerpts; a fresh date can be incorrect or reflect a page update rather than the claim's original publication. Live external network/TLS, the user's actual Windows desktop and microphone remain outside GitHub CI.

## Previous verified phase — M7.6
- **M7.6 — Broader semantic contradiction detection**
- Exact tested tree: `6d5101f10a2c35d2f2bf2699d2960db861f6dfd9`
- Exact-SHA CI: [run 39757311244](https://github.com/snchat78-svg/Vyom/actions/runs/39757311244) — **success**, 380 tests and 28 subtests.
- Bounded, context-gated polarity/opposition rules identify selected non-numeric contradictions; claims remain unresolved. Implicit, low-overlap, unlisted-antonym and nuanced multilingual contradictions may remain unresolved.

## Previous verified phase — M7 Audit
- **M7.1–M7.7 combined source-grounded answers acceptance audit**
- Exact tested code/test commit: `59b8880d0c63d359c681615a77e53ee5c917d255`
- Exact-SHA CI: [run 39786556563](https://github.com/snchat78-svg/Vyom/actions/runs/39786556563) — **success**.
- CI result: **387 tests passed, 30 subtests passed**; tracked Python syntax checks, core/voice imports, complete test suite, clean build, Windows EXE build/verification, and `Vyom_EXE` artifact upload passed.
- Combined regressions passed: deliberately weak/future-dated source metadata does not override numeric or semantic conflict outcomes; matching excerpts served from separate hostnames remain `independent_corroboration=not_established` and are flagged as potential reposts.
- M7.7 continues to report freshness, evidence sufficiency, attribution, specificity and duplicate/repost metadata. Missing publication dates remain unknown; quality scores are metadata heuristics, not truth probabilities. Very short/boilerplate or weak-metadata primary evidence stays unknown with its citation.
- M7 automated acceptance is complete. Limitations: source quality is a bounded heuristic, duplicate checks cover only excerpts retrieved in the current lookup, publisher independence is not verified, and GitHub CI does not prove live external-network/TLS reliability or real interaction with the user's Windows desktop/microphone.

## Previous verified phase — M9.1
- **M9.1 — Opt-in learning baseline and memory-schema inventory**
- Exact tested code/test commit: `9fa8f8bde39611079e4bce170e77a955d8794432`
- Exact-SHA full CI: [run 39900778509](https://github.com/snchat78-svg/Vyom/actions/runs/39900778509) — **success**.
- CI result: **399 tests passed, 30 subtests passed**; Python syntax/core/voice imports, clean build, Windows EXE build/verification and `Vyom_EXE` artifact upload passed.
- Deliverables: `docs/VYOM_M9_MEMORY_INVENTORY.md`, proposed design-only `docs/schemas/vyom_user_memory.v1.schema.json`, deterministic tests in `tests/test_m9_1_memory_inventory.py`, and .gitignore rules for local skill registry JSON/temp files.
- Findings: `SessionMemory` and conversation history are bounded in-process context; `SkillRegistry` separately persists skill goal/plan JSON, while the recovery journal is already a minimal fail-closed marker that excludes action payloads.
- Limits: this was an inventory/schema gate only. The proposed schema is not wired to runtime storage; no persistent personal memory or automatic learning was enabled. Runtime validation, user consent, deletion verification and OS-level privacy protections remain later acceptance work.

## Previous verified phase — M9.2
- **M9.2 — Explicit opt-in and record-level approval**
- Exact tested code/test commit: `2401889a7efa0248736e196961063db160f09a6c`
- Exact-SHA full CI: [run 39901852967](https://github.com/snchat78-svg/Vyom/actions/runs/39901852967) — **success**.
- CI result: **408 tests passed, 30 subtests passed**; Python syntax/core/voice imports, clean build, Windows EXE build/verification and `Vyom_EXE` upload passed.
- Behavior: typed CLI exposes session-only opt-in/withdrawal, pending review, separate per-record approval and fail-closed write authorization. Consent defaults OFF; withdrawal clears session approvals; restart resets consent.
- Limits: M9.2 implemented consent and approval gates only. No long-term memory file was added in that phase; subsequent storage needs schema validation and lifecycle controls. SkillRegistry capability-goal persistence remains a separate retention boundary.

## Previous verified phase — M9.4
- **M9.4 — Memory review, export and deletion**
- Exact code/test commit: `eb9707498708f1e92bf5ebdf92f491642db95cdf`
- Exact-SHA full CI: [run 39908005080](https://github.com/snchat78-svg/Vyom/actions/runs/39908005080) — **success**.
- CI result: **427 tests passed, 30 subtests passed**; tracked Python syntax, critical/core/voice imports, clean build, Windows EXE build/verification and `Vyom_EXE` artifact upload all passed.
- Deliverables: consent-gated `memory list` and `memory inspect <memory-id>`; export to a new absolute JSON path; delete one or all records with durable-state verification.
- Safety: review/export require current session consent; deletion remains available after opt-out. Export excludes expired/inactive records, validates the stored schema, rejects unsafe paths and never overwrites an existing destination. Corrupt/unsupported stores fail closed.
- Limits: export uses a caller-selected filesystem path; the user remains responsible for protecting that destination. Consent still resets at process restart. Real Windows desktop interaction remains a separate manual check.

## Previous verified phase — M9.5
- **M9.5 — Safe learning integration and M9 exit audit**
- Exact tested code/test commit: `6f9a99e05555c8c25ac6bcb546934aa6f61d1afc`
- Exact-SHA full CI: [run 39912869937](https://github.com/snchat78-svg/Vyom/actions/runs/39912869937) — **success**.
- CI result: **436 tests passed, 30 subtests passed**; tracked Python syntax, core/voice imports, clean build, Windows EXE build/verification and artifact upload succeeded.
- Behavior: only allow-listed presentation preferences (`response_language`, `response_style`, `verbosity`, `explanation_level`, `answer_format`) with enumerated values are projected into reasoning context. Arbitrary memory text, correction records, workflow summaries, expired/revoked/unapproved records and conflicting preferences are ignored.
- Safety: global/application scope filters are conservative; the memory store must allow the current consent state. A store read failure supplies no hints. The current goal is passed unchanged; memory does not create capabilities, alter safety gates, bypass confirmation or assert execution success. Action-risk confirmation remains independently enforced.
- Limitations: the hints are advisory metadata; deterministic local reasoning may ignore presentation preferences. The suite does not replace live Windows microphone/UI/network acceptance.

## Last verified completed phase — M10.1
- **M10.1 — Representative benchmark corpus**
- Exact tested code/test commit: `5841279846599e349dedaadd942ce7736e6c82c2`
- Exact-SHA full CI: [run 39913443550](https://github.com/snchat78-svg/Vyom/actions/runs/39913443550) — **success**.
- CI result: **440 tests passed, 30 subtests passed**; tracked Python syntax, core/voice imports, clean build, Windows EXE build/verification and `Vyom_EXE` artifact upload passed.
- Deliverables: `tests/fixtures/m10_1_vyom_benchmark_corpus.json` (15 synthetic scenarios), `tests/test_m10_1_benchmark_corpus.py` (coverage/contract checks), and `docs/VYOM_M10_BENCHMARK_PROTOCOL.md`.
- Coverage: English, Hindi, Roman Hindi, Hinglish, noisy STT, ambiguity, compound dependencies, web-grounded or unknown answers, conflicting sources, provider outage, uncertain recovery, post-action verification and memory safety.
- Limits: this phase verifies corpus structure and deterministic expected contracts only. It is explicitly `contract_only_not_benchmarked`; no intent accuracy, unsafe-guess rate, latency or real-world completion metric has been measured. Live network and user-machine Windows/audio acceptance remain pending.

## Last verified completed phase — M10.2
- **M10.2 — Reproducible metrics runner and synthetic baseline**
- Exact tested branch commit: `5daeb9c5ec83bccb41a96f362c4141282551640f`
- Exact-SHA full CI: [run 40070421856](https://github.com/snchat78-svg/Vyom/actions/runs/40070421856) — **success**.
- Results: **449 tests passed, 30 subtests passed**; Python syntax/core/voice imports, complete test suite, offline benchmark report validation, clean build, Windows EXE build/verification and both report/EXE artifact uploads passed.
- Artifacts: `Vyom_M10_2_Benchmark_Baseline` (artifact ID `12550488787`) and `Vyom_EXE` (artifact ID `12551071242`).
- Metrics/report disclose scenario labels, counts, sample sizes and metric numerator/denominator. Missing observations count as errors, unselected scenarios stay unrun and are excluded, and product latency remains `not_measured`.
- **Boundary:** fixed synthetic observations validate harness wiring and contract-label conformance only. They are not measurements of actual Vyom accuracy, safety, task completion, or performance.

## Last verified completed phase — M10.3
- **M10.3 — CI regression thresholds**
- Exact tested commit: ec5f4753e6e386cdd50d5cf508de78732939862a
- Exact-SHA full CI: [run 40077787538](https://github.com/snchat78-svg/Vyom/actions/runs/40077787538) — **success**.
- CI result: **459 tests passed, 30 subtests passed**; M10.2 report generation/validation passed; M10.3 threshold gate reported **22 checks passed, 0 failed**; clean build, Windows EXE verification and artifact uploads passed.
- Artifacts: Vyom_EXE (12553818070), Vyom_M10_2_Benchmark_Baseline (12553669304), and Vyom_M10_3_Regression_Gate (12553967403).
- Measurement boundary: thresholds apply only to the fixed synthetic benchmark/harness. They do not measure live product accuracy, safety, completion or latency.

## Current phase — IN PROGRESS (reviewed 2026-11-11)
- **M10.4 — Real Windows integration and release exit gate remains ACTIVE. M10.5 has NOT started.** The user's target PC preflight passed, but the submitted manual acceptance report is `manual_acceptance_failed`; release acceptance is still blocked.
- **Previous code/test SHA before the diagnostic increment:** `22f56d4f3c18a061587540f54340a4b518fcdf7f`; exact-SHA [GitHub Actions run #647](https://github.com/snchat78-svg/Vyom/actions/runs/43008125560) — **success**. The build job and complete workflow succeeded, including the complete test-suite step, M10.2/M10.3 gates, Windows EXE build/verification, CI-host smoke and artifact uploads. Do not invent a numeric test count from the structured run record; the count was not available in the inspected job metadata.
- **New M10.4 collector correction:** the documented acceptance checklist included `screen_observation`, but the PowerShell collector's manual evidence array omitted it. Added the missing prompt to `tools/vyom_windows_acceptance.ps1` and a static contract regression test to `tests/test_m10_4_windows_acceptance.py`. Both are included in SHA `22f56d4...`; run #647 passed that exact SHA.
- **Previous target package (superseded by the diagnostic package below):** `Vyom_M10_4_Target_Device_Package`, artifact ID `13849262991`, from exact-SHA run #647; expires 2026-12-11. [Download from run #647](https://github.com/snchat78-svg/Vyom/actions/runs/43008125560/artifacts/13849262991). The run also uploaded `Vyom_EXE` ID `13849153396`, CI preflight ID `13849222940`, M10.2 baseline ID `13849308091`, and M10.3 report ID `13848768657`.
- **Submitted target preflight:** `M10_4_preflight.json` reports Windows 8.1 Pro `6.3.9600`, x64, 3,558 MB visible memory, EXE present, SHA-256 `b2665167c303b96f9dccb52c53fd19cdbb660255ad23eb4cd01069d15077adf3`, and harmless launch/exit smoke PASS. This OS meets the current Windows 8.1/version 6.3 Python 3.11 baseline. The file scope is explicitly preflight-only, not device acceptance.
- The preflight hash matches the EXE in the previously tested target-device package (run #645, artifact ID `13658205013`). The newly rebuilt run #647 package contains a newly built EXE and must receive its own fresh preflight/hash before its manual evidence is treated as one matching evidence set.
- **Submitted manual evidence:** `M10_4_target_device_evidence.json` is user-entered and not independently verified by the collector. It reports **2 PASS / 7 FAIL**: Hindi/Hinglish text and microphone/STT/TTS were marked PASS; typed startup/exit, UI grounding, multi-step dependencies, postcondition verification, provider-outage unknown answer, memory consent/opt-out and low-memory stability were marked FAIL. Most failure notes are blank. The collector did not ask `screen_observation` in this older package, so that separate gate is absent from the submitted report; the new collector now includes it.
- **Observed log review (user-supplied):** `isamen 25 + 25 joro` reached unknown/mission-blocked instead of a safe calculator workflow; `kailakuletar kloj karo` normalized to a close-app intent but the target process was not found; Hindi SAPI voice and eSpeak NG were both unavailable, so TTS fell back to the Windows-selected SAPI voice; hi-IN/en-IN STT intermittently returned `UnknownValueError`; `tum kaise ho` completed through the local conversational fallback. TTS `runAndWait()` completion is not independent evidence of audible Hindi output.
- **Interpretation boundary:** the log line `RESPONSE MODEL AVAILABLE: False` means the optional conversational response model was unavailable; it does not mean the local semantic brain/reasoner was absent. The inspected source keeps `VYOM_ALLOW_PAID_API=false` by default and `QWEN_LOCAL_ENABLED=false` for untouched installs. Local Qwen/vision remain optional and need deliberate local setup; no paid/cloud API use is inferred from this log.
- **Historical safety observation (2026-11-11; superseded 2026-11-20):** the reviewed source then used substring process-name matching and `taskkill /F /IM`. The 2026-11-20 M10.4 code/test commit `8c4e057a2761a56d693cb9132a4ca9c37827dd98` replaced that fallback with exact executable-name matching, single-PID graceful close and exit verification; it rejects ambiguous multi-instance matches and does not force-kill. This change is CI-verified, but the user's actual target-window close behavior still requires device confirmation.
- **Next work remains inside M10.4:** use the latest run #654 package, regenerate `M10_4_preflight.json` for its EXE hash, then rerun the 10-item manual collector. Record a short, non-sensitive observation for every FAIL/BLOCK, reproduce each failure individually, and fix the first root cause in dependency order with focused regression tests. Recheck screen observation, safe process/window targeting, multi-step dependencies, postcondition verification, offline unknown behavior, memory opt-out, low-memory stability, actual audible Hindi/English output and noisy arithmetic/app-name diction.
- **Release gate:** actual user-entered manual evidence requires review and failure remediation; preflight PASS and CI success do not override manual FAILs. Keep M10.4 **ACTIVE / BLOCKED**. Do not start M10.5.

## M10.4 additive Office capability prototype — CI passed, target-device acceptance pending (2026-11-08)

- Added `windows_agent/office_capability.py`, an optional, independently implemented Office COM provider informed by Microsoft UFO²'s Office WinCOM receiver pattern. The complete UFO runtime/MCP stack was not copied.
- Registered `OfficeCOMCapability` beside the existing `WindowsUICapability` in `ai_core/ui_autonomous_agent.py`, using Vyom's existing `CapabilityExecutor`, `ActionValidator`, `MissionRuntime` and verification contract.
- Initial supported actions: open/create/read/save Word, Excel and PowerPoint documents; bounded Excel range read/write; Word append/replace/insert-table; PowerPoint add-slide. Opening is read-only by default; create/Save As refuses an existing destination; Excel macros and automatic link updates are disabled on the automation instance; writes use COM read-back verification.
- Added mocked COM regression coverage in `tests/test_office_capability.py`, architecture and remaining-work documentation in `docs/VYOM_OFFICE_AUTOMATION_INTEGRATION.md`, and the Microsoft UFO MIT notice in `THIRD_PARTY_NOTICES.md`.
- Exact tested integration commit: `d7d2a6911fb78d6b0c2737a41529fea06b2c38c7`.
- Exact-SHA GitHub Actions: [run 42455456449](https://github.com/snchat78-svg/Vyom/actions/runs/42455456449) — **success**. Complete test suite: **492 passed, 30 subtests passed**; Python syntax, core/voice imports, M10.2 benchmark validation, M10.3 synthetic regression gate, clean build, Windows EXE build/verification, CI-host launch smoke, target-device package and artifacts all passed.
- **Evidence boundary:** tests use fake COM objects. GitHub's Windows runner did not verify Word/Excel/PowerPoint installed or activated on the user's PC, nor actual Office editing. CI-host preflight is not target-device acceptance.
- **Current phase remains M10.4 IN PROGRESS/BLOCKED** until the user's actual supported Windows device preflight and manual evidence are supplied and reviewed. Do not start/mark M10.5 complete on CI alone. The previous M10.4 artifact may have expired; download the latest `Vyom_M10_4_Target_Device_Package` from the exact-SHA run above.
- Platform note: full Microsoft UFO² requires Windows 10+; Vyom only adapted the narrow COM pattern. Vyom's current Python 3.11 package baseline still requires Windows 8.1/version 6.3 or newer; Windows 8.0/version 6.2 remains unsupported.

## M7 automated acceptance — completed
1. M7.1 public-source boundary, URL checks, bounded responses and honest unknown results.
2. M7.2 multi-source excerpt comparison, normalized-host deduplication, numeric/date disagreement handling.
3. M7.3 DNS public-destination preflight and redirect checks.
4. M7.4 DNS-pinned HTTP/HTTPS transport and proxy isolation.
5. M7.5 bounded configurable provider contract, fallthrough and output/fetch caps.
6. M7.6 cautious semantic contradiction signals with unresolved conflict status.
7. M7.7 source-quality metadata and unknown-on-weak-evidence guard.
8. Combined M7 audit: conflict precedence survives weak metadata, and same excerpts on separate hostnames do not establish independence. Full exact-SHA CI passed.

## M7 gate — completed
- M7.1–M7.7 combined source-grounded acceptance and the M7 audit passed on exact-SHA [run 39786556563](https://github.com/snchat78-svg/Vyom/actions/runs/39786556563), with 387 tests and 30 subtests, syntax/import checks, clean build, Windows EXE verification and artifact upload.
- M8 then passed its own full exact-SHA CI on [run 39899815866](https://github.com/snchat78-svg/Vyom/actions/runs/39899815866), with 395 tests and 30 subtests, syntax/import checks, clean build, Windows EXE verification and artifact upload.
- Current status: M7/M8 and M9.1–M9.5 automated gates are complete; M10.1–M10.3 automated gates are complete. M10.4 is active, but the final release gate remains blocked until supported target-device Windows/audio/UI evidence exists.

## Cross-chat and cross-project continuity rules
- This file, the checkpoint and roadmap are durable handoff records. Update them whenever a phase changes status.
- Before work in any repository, read that repository's canonical phase-state file, verify branch/head/latest CI, then choose only the next incomplete phase.
- Never repeat a phase whose exact tested SHA has a successful CI run unless a new requirement or regression explicitly requires a revisit.
- If tests or CI fail, keep the same phase in progress and fix it; do not skip to a later phase.
- Mark complete only when the exact code/test SHA passes the required full CI. Record the SHA, run URL/result, test count, limitations and next phase.
- This repository contains a reusable policy template at `docs/PHASE_CONTINUITY_STANDARD.md`. It does **not** automatically change every other repository; each other project needs its own canonical phase register and an adopted copy of the policy.
- Do not claim local Windows UI, microphone, production network or interactive desktop acceptance based only on GitHub CI.

## Change log
- 2026-10-22: M7.3 DNS preflight passed on `72815257ca2f7deb89a82b86bee17c904536414a` in [run 39741822185](https://github.com/snchat78-svg/Vyom/actions/runs/39741822185).
- 2026-10-22: M7.4 DNS-pinned transport passed on `f417bebeecd902bbfe1111bbad623eaaaeceb4a0` in [run 39746025751](https://github.com/snchat78-svg/Vyom/actions/runs/39746025751).
- 2026-10-22: M7.5 configurable retrieval providers passed on `90ae4ead63c586b8da98191d5266254736c5269d` in [run 39753595589](https://github.com/snchat78-svg/Vyom/actions/runs/39753595589): 373 tests and 28 subtests.
- 2026-10-22: M7.6 semantic contradiction signals passed on `6d5101f10a2c35d2f2bf2699d2960db861f6dfd9` in [run 39757311244](https://github.com/snchat78-svg/Vyom/actions/runs/39757311244): 380 tests and 28 subtests, Windows EXE verification/upload.
- 2026-10-22: M7.7 passed exact-SHA CI on `98d7855c83b35cc37dadc01c4245c3803219394f` in [run 39785293786](https://github.com/snchat78-svg/Vyom/actions/runs/39785293786): 385 tests + 28 subtests, Windows EXE verified/uploaded. Source-quality scoring remains metadata-only, not a probability of truth.
- 2026-10-22: M7 combined acceptance audit passed on `59b8880d0c63d359c681615a77e53ee5c917d255` in [run 39786556563](https://github.com/snchat78-svg/Vyom/actions/runs/39786556563): 387 tests + 30 subtests; syntax/import, clean build, Windows EXE verification and artifact upload passed. Conflicting claims remain unresolved when metadata is weak; duplicate cross-host excerpts do not establish independence. M7 automated acceptance complete; M8 is next and not started.

- 2026-10-23: M8 passed exact-SHA CI on `0253010a1df4837a926631a63ad27042ce1f0d87` in [run 39899815866](https://github.com/snchat78-svg/Vyom/actions/runs/39899815866): 395 tests + 30 subtests, syntax/import checks, clean build, Windows EXE verification and `Vyom_EXE` upload. M9.1 opt-in learning baseline and memory-schema inventory is next.

- 2026-10-23: M9.1 started after M8 passed exact-SHA run 39899815866. Current baseline inventory, design-only schema and tests are in progress; long-term personal-memory runtime remains disabled.

- 2026-10-23: M9.1 passed exact-SHA full CI on `9fa8f8bde39611079e4bce170e77a955d8794432` in [run 39900778509](https://github.com/snchat78-svg/Vyom/actions/runs/39900778509): 399 tests + 30 subtests, syntax/import checks, clean build, Windows EXE verification/upload. M9.2 explicit opt-in and record-level approval is next.

- 2026-10-23: M9.2 started after M9.1 passed exact-SHA run 39900778509. Consent is session-only and default-off; no persistent personal-memory write path is enabled.

- 2026-10-23: M9.2 passed exact-SHA CI on `2401889a7efa0248736e196961063db160f09a6c` in [run 39901852967](https://github.com/snchat78-svg/Vyom/actions/runs/39901852967): 408 tests + 30 subtests, syntax/import checks, clean build, Windows EXE verification/upload. M9.3 implementation followed.

- 2026-10-23: M9.3 code/test commit `e9dde6a8629cdb6e7641c95ad44448e34bcffabb` passed exact-SHA [run 39905813305](https://github.com/snchat78-svg/Vyom/actions/runs/39905813305): 419 tests + 30 subtests, syntax/import checks, clean build, Windows EXE verification/upload.

- 2026-10-23: M9.3 passed exact-SHA full CI on `de32220023fca744089edcd0311a0d2234a4daae` in [run 39906002229](https://github.com/snchat78-svg/Vyom/actions/runs/39906002229): 419 tests + 30 subtests, syntax/import, clean build, Windows EXE verification/upload. M9.4 review/export/deletion is next.

- 2026-10-23: M9.4 passed exact-SHA CI on `eb9707498708f1e92bf5ebdf92f491642db95cdf` in [run 39908005080](https://github.com/snchat78-svg/Vyom/actions/runs/39908005080): 427 tests + 30 subtests, syntax/import checks, clean build, Windows EXE verification/upload. M9.5 safety integration and exit audit is next.

- 2026-10-23: M9.5 passed exact-SHA CI on `6f9a99e05555c8c25ac6bcb546934aa6f61d1afc` in [run 39912869937](https://github.com/snchat78-svg/Vyom/actions/runs/39912869937): 436 tests + 30 subtests; Windows EXE verified/uploaded. M10.1 representative benchmark corpus is in progress.

- 2026-10-23: M10.1 passed exact-SHA CI on `5841279846599e349dedaadd942ce7736e6c82c2` in [run 39913443550](https://github.com/snchat78-svg/Vyom/actions/runs/39913443550): 440 tests + 30 subtests; syntax/import checks, clean build, Windows EXE verification/upload. M10.2 reproducible metrics runner and baseline is next.

- 2026-10-24: M10.2 started on `137a3375892f4945f2213a2df39180b7509139c2`; offline synthetic-adapter runner, report schema, denominator tests and CI artifact integration added. Exact-SHA gate is pending.

- 2026-10-24: M10.2 passed exact-SHA full CI on `5daeb9c5ec83bccb41a96f362c4141282551640f` in [run 40070421856](https://github.com/snchat78-svg/Vyom/actions/runs/40070421856): 449 tests + 30 subtests; benchmark report validation, Windows EXE verification and both artifacts succeeded. M10.3 CI regression thresholds is now in progress.

- 2026-10-24: M10.3 passed exact-SHA CI on ec5f4753e6e386cdd50d5cf508de78732939862a in [run 40077787538](https://github.com/snchat78-svg/Vyom/actions/runs/40077787538): 459 tests + 30 subtests, 22/22 synthetic checks, EXE and gate artifacts uploaded. M10.4 real Windows integration and release evidence is in progress; Python 3.11 makes Windows 8.0 a compatibility blocker.

- 2026-10-24: M10.4 preflight helper passed CI-host smoke on exact commit 806565b798238853e16f611a742104da46df02d9 in [run 40078621691](https://github.com/snchat78-svg/Vyom/actions/runs/40078621691): 459 tests + 30 subtests, 22/22 M10.3 threshold checks, EXE and all benchmark/preflight artifacts uploaded. Device microphone/UI acceptance remains not_run.

- 2026-10-25: M10.4 evidence-collector implementation passed exact-SHA CI on `c025c32b9ae0f4e29339e2c26c8e3d0a589e06fd` in [run 40175621834](https://github.com/snchat78-svg/Vyom/actions/runs/40175621834): 463 tests + 30 subtests, 22/22 synthetic thresholds, EXE verification, CI-host smoke and artifacts. M10.4 remains in progress pending supported target-device evidence.

- 2026-10-25: M10.4 target-device package created on exact code/test commit `50c5a18c75daa2e16f11dd6e455065554996dcfe` in [run 40190738625](https://github.com/snchat78-svg/Vyom/actions/runs/40190738625): 464 tests + 30 subtests, EXE build/verification, M10.2/M10.3 gates, CI-host smoke and artifact `Vyom_M10_4_Target_Device_Package` (ID 12598460548). Device acceptance is still blocked pending the user's actual Windows report.

- 2026-10-28: Reviewed user-provided EXE log and fixed shared STT choice recovery, added Windows WAV playback attempt for Hindi eSpeak, added secret-safe retrieval failure diagnostics, and made unknown/conflicting source outcomes visible in structured turn status. Exact-SHA run [40631719205](https://github.com/snchat78-svg/Vyom/actions/runs/40631719205) passed on 1144c8de227a2a5d344ddf3aa17a7f5792305b3a: 473 tests + 30 subtests, M10.2/M10.3 gates, EXE verification and fresh M10.4 package. M10.4 remains blocked on real supported target-device evidence.

- 2026-10-29: Log regressions fixed on `c4434d45be1bcf472100fc7d2c7b1847c4e0e135`; exact-SHA [run 40817785734](https://github.com/snchat78-svg/Vyom/actions/runs/40817785734) passed 482 tests + 30 subtests, M10.2/M10.3 gates, EXE verification, CI-host preflight and artifacts. M10.4 remains blocked pending real target-device evidence.

- 2026-10-29: Latest M10.4 code/test SHA `93a6be04973bff3854d4c7a6ed2e2b794e2764b2` passed exact-SHA [run 40818579534](https://github.com/snchat78-svg/Vyom/actions/runs/40818579534): **483 tests + 30 subtests**, M10.2 report validation, M10.3 22/22 synthetic checks, Windows EXE verification and refreshed target-device/preflight/report artifacts. M10.4 remains blocked until actual supported-PC evidence is reviewed.


## Latest M10.4 continuation — 2026-11-09 (canonical handoff)

- **Active phase:** M10.4 — Real Windows integration and release exit gate. The target-device gate remains **BLOCKED**; M10.5 has not started.
- **Latest code/test SHA:** \`9dc2d538a3d4b481ae4903a2023454dce89c138c\`.
- **Exact-SHA GitHub Actions:** [run 42579639353](https://github.com/snchat78-svg/Vyom/actions/runs/42579639353) — **success**.
- **CI result:** **512 tests passed, 47 subtests passed**; tracked Python syntax, critical/core/voice imports, full suite, M10.2 baseline validation, M10.3 synthetic regression gate, clean build, Windows EXE build/verification, CI-host executable smoke preflight and artifact uploads all passed.
- **M10.4 diction improvement:** the intent boundary now strips a bounded set of conversational wrappers and polite endings before the existing open/close grammar. Addressed commands such as “Hey Vyom, could you please launch Notepad?” no longer get swallowed by greeting recognition. The compound-goal guard runs before the single-action shortcut. Dynamic targets/extensions remain runtime data.
- **CI regression caught and fixed:** the first implementation attempt let greeting detection capture wake-name-prefixed commands; the follow-up exact-SHA run includes the precedence fix. The runtime-env test now explicitly sets \`VYOM_ALLOW_PAID_API=true\` only inside that isolated compatibility test; production default remains no-paid.
- **Artifacts from run 42579639353:** \`Vyom_M10_4_Target_Device_Package\` ID **13656313986** (expires 2026-12-09); \`Vyom_EXE\` ID **13656497909** (expires 2026-11-16); \`Vyom_M10_4_CI_Preflight\` ID **13657031407**; M10.2 baseline ID **13656842068**; M10.3 regression report ID **13656517888**.
- **Next required action:** download the target-device package from the run's **Artifacts**, extract it, read \`README_FIRST.txt\`, run the preflight on the actual PC and provide \`M10_4_preflight.json\`. If supported, collect the real-device evidence file and audio/UI results.
- **Mind independence requirement:** Vyom remains the owner of its Brain, meaning/intent, planning, capability registry, risk policy and verification. No third-party assistant runtime or cloud API was added by this increment. M10.7 remains the planned local-reasoning/voice evaluation for broader paraphrase and noisy Hindi/Roman-Hindi/Hinglish coverage; it must stay local-first and fail closed when no local model is configured.
- **Limit:** this increment broadens a bounded deterministic request grammar; it does not guarantee every possible sentence or replace a general local language model. CI does not prove actual target-device microphone, speaker, screen, UIA or Office behavior.


## M10.4 decision/action safety increment — 2026-11-09 (CI pending)

- Added coverage for action-risk decision surfaces that previously could be missed when a benign primary target hid a destructive label or a high-impact confirmation reason.
- The risk assessor now independently checks the explicit action target, label, structured target metadata, description and confirmation-reason fields. It still does **not** inspect free-form typed text/query/value payloads, so ordinary content such as a sentence saying "delete the draft" is not treated as a delete command.
- Added regression coverage for a destructive label behind a generic Confirm target, an external send effect expressed only in the confirmation reason, and a benign Save action.
- This is a conservative pre-dispatch safety improvement, not broad natural-language reasoning. M10.4 remains active and the real target-device acceptance gate remains blocked; M10.5 is not started.


### M10.4 safety-increment CI correction — 2026-11-09 (verification pending)

- The first exact-SHA run [42581529285](https://github.com/snchat78-svg/Vyom/actions/runs/42581529285) exposed a valid language gap: the existing effect pattern recognised "send invite" but not the natural phrasing "send an invite". The test suite reported 512 passed + 47 subtests and one new regression failure.
- The follow-up expands only the send-effect phrase boundary to accept optional "a/an/the" and "invitation" forms. The regression remains phrased as natural language; it was not weakened.
- Re-run exact-SHA CI before calling this increment verified. M10.4 actual-device gate remains blocked.


### M10.4 action-risk descriptor improvement — exact-SHA CI passed (2026-11-09)

- **Verified code/test SHA:** `c34e339110c92cf08e46cd040ce8397a77084eab`.
- **Exact-SHA GitHub Actions:** [run 42581734953](https://github.com/snchat78-svg/Vyom/actions/runs/42581734953) — **success**.
- **Full suite:** **513 tests passed + 47 subtests passed**. Python syntax, core/voice imports, clean build, Windows EXE build/verification, CI-host executable smoke preflight, M10.2 benchmark validation and M10.3 **22/22** synthetic threshold checks all passed. Artifacts uploaded successfully.
- **Correction history:** first run [42581529285](https://github.com/snchat78-svg/Vyom/actions/runs/42581529285) passed 512 tests + 47 subtests but failed the new natural-language case "send an invite"; follow-up accepts optional articles and "invitation" wording. The regression was not weakened.
- **Artifacts from successful run:** target-device package ID **13657003664** (expires 2026-12-09); `Vyom_EXE` ID **13657775705** (expires 2026-11-16); CI preflight ID **13657950237**; M10.2 baseline ID **13657876556**; M10.3 regression report ID **13656749281**.
- Risk scanning checks independent target labels/descriptions and confirmation-reason fields. Free-form `args`/typed text/query payloads remain excluded.
- **Still BLOCKED:** the successful GitHub-hosted CI is not proof of the user's actual PC. Run the newly refreshed target-device package and provide `M10_4_preflight.json` plus required manual evidence. M10.5 is not started.


## M10.4 one-click diagnostics increment — exact-SHA CI passed (2026-11-11)

- **Code/test commit:** `d8e2180b6dc776882636d23eaa866e471c232570`.
- **Exact-SHA GitHub Actions:** [run #43015924019](https://github.com/snchat78-svg/Vyom/actions/runs/43015924019) — **success**.
- **Full pytest suite:** **520 passed, 4 warnings, 47 subtests passed**. Python syntax, core/voice imports, M10.2 synthetic baseline (15/15 scenarios), M10.3 synthetic threshold gate (22/22), clean build, Windows EXE build/verification, CI-host smoke preflight and artifact uploads all passed.
- Added `tools/diagnostic_runner.py`; the existing terminal launcher accepts `diagnostics` or `3`. The local-only runner reads OS/version, RAM, runtime/module/dependency availability, microphone device count, SAPI voice registration, paid-provider override and executable SHA-256. It guides the user through the same ten M10.4 checks and writes a timestamped JSON report.
- Privacy/safety boundary: no network requests, application launching, clicks, screen capture, audio recording, document reading, model download, installation or system-setting changes. Microphone enumeration is not recording; SAPI registration is not audible playback. Manual observations remain user-entered and unverified until reviewed.
- **Latest target-device package:** artifact ID **13852587594** from run #43015924019; [download package](https://github.com/snchat78-svg/Vyom/actions/runs/43015924019/artifacts/13852587594). It includes the newly built EXE and one-click diagnostic instructions. EXE artifact ID **13852692750**; CI preflight **13852368165**; M10.2 baseline **13852268509**; M10.3 report **13852847366**.
- **Next:** use this latest package on the actual Windows 8.1 PC; regenerate the package-matched preflight, start Vyom and enter `diagnostics` (or `3`), then share the generated `Vyom_Diagnostic_*.json` report. Keep the manual checks truthful and add brief non-sensitive notes for each fail/block.
- **Phase gate unchanged:** M10.4 remains ACTIVE/BLOCKED until real-device evidence and earlier manual failures are reviewed and remediated. M10.5 has NOT started.


## M10.4 voice, target-resolution and audible-output investigation — exact-SHA CI verified (2026-11-20)
- User supplied two Windows voice-session logs. The first log showed a persistent recovery marker intercepting unrelated commands; after the user typed `cancel recovery`, text-mode `open calculator` returned `success=True stage=verified`. This confirms the fast application-open route remains reachable after safely resolving the recovery lock; it does not prove every later text command succeeded.
- The next voice log showed wake/STT capture operating, Hindi STT returning `कैलकुलेटर खोलो`, the Romanized command `kailakuletar open`, and structured app-open verification. The subsequent `kailakuletar close karo` was routed to `close_app` but the process-name fallback could not find a process by the raw noisy transcript. The existing close-window fast path used a plain substring comparison, which could not recognize the phonetic match.
- **Code correction:** the generic phonetic matcher now treats hard English C and K as equivalent while preserving soft C before e/i/y. The close fast lane reuses the existing runtime-discovered foreground-target matcher before invoking the existing Windows UI close capability. A noisy target is matched against the observed current window, not passed blindly to process termination.
- **Process safety correction:** `windows_agent/process_manager.py` now parses tasklist CSV, requires exact executable image-name equality, rejects multiple same-name PIDs, sends a graceful PID-scoped close request, and checks whether that PID exited. It no longer uses substring matching or `taskkill /F /IM`. This can leave an unresponsive process running rather than force-killing it; that is intentional fail-safe behavior.
- **Recovery language correction:** the recovery parser now accepts `rahane do`, which is the Romanized form produced by the project's own Devanagari romanizer for `रहने दो`. The persistent marker remains fail-closed; no automatic deletion or retry was introduced.
- **TTS investigation:** the user's Windows diagnostic reports Hindi SAPI voice unavailable and English SAPI available. The supplied log shows eSpeak NG WAV rendering and the Windows `PlaySound` call returning, while the user reports no audible output. The previous code treated API return as speech success without validating that the WAV contained non-silent PCM or separating API completion from actual audibility.
- **TTS correction:** the eSpeak WAV route validates PCM structure, duration and non-silent sample data before playback. TTS results/logs now state that the Windows/SAPI playback API returned but physical speaker audibility remains unverified. A new typed console command `audio test` separately plays a local tone, an English SAPI phrase and the normal Hindi TTS route, then asks the user which outputs were actually heard. No cloud/paid provider or new runtime package dependency is introduced.
- **New regression tests:** hard-C/K target matching; Romanized recovery cancellation; exact PID-only graceful close; no substring process match; reject multiple process instances; do not claim exit while PID remains; audio diagnostics never claim physical audibility from API completion.
- **Code/test commit:** `8c4e057a2761a56d693cb9132a4ca9c37827dd98`; exact-SHA [GitHub Actions run #653](https://github.com/snchat78-svg/Vyom/actions/runs/44745310659) — **success**. Documentation/help follow-up HEAD: `ff3a9a22171a86e0f5becc443efb60b3307c0708`; exact-SHA [GitHub Actions run #654](https://github.com/snchat78-svg/Vyom/actions/runs/44745803330) — **success**.
- **Exact CI results on run #654:** **527 tests passed, 4 warnings, 47 subtests passed**. Python syntax, core/voice imports, complete pytest suite, M10.2 synthetic benchmark **15/15**, M10.3 synthetic threshold gate **22/22**, Windows EXE build/verification, CI-host smoke preflight and all artifact uploads passed.
- **Latest target-device package:** [artifact 14632503315 from run #654](https://github.com/snchat78-svg/Vyom/actions/runs/44745803330/artifacts/14632503315), expires 2026-12-20. EXE artifact **14633271119** expires 2026-11-27; use the complete target package rather than the separate EXE.
- **CI boundary:** the successful CI-host smoke preflight is not a run on the user's Windows 8.1 PC. It does not verify audible speaker output, Calculator closing on the actual target window, or manual acceptance.
- **Next single action:** install package #654 on the actual target PC; at the Vyom console run `audio test`, report which of tone/English/Hindi were physically audible, then test `open calculator` followed by `kailakuletar close karo`. Collect the matching preflight, diagnostic and manual-evidence reports.
- **M10.4 remains ACTIVE / BLOCKED. M10.5 has NOT started.**


## M10.4 latest hand-off synchronization — 2026-11-20
- Current branch HEAD: `ff3a9a22171a86e0f5becc443efb60b3307c0708`; exact-SHA [GitHub Actions run #654](https://github.com/snchat78-svg/Vyom/actions/runs/44745803330) — **success**.
- Exact workflow results: **527 tests passed, 4 warnings, 47 subtests passed**; M10.2 **15/15**, M10.3 **22/22**, Windows EXE build/verification, CI-host smoke and all uploads passed.
- Current target package: [artifact 14632503315 from run #654](https://github.com/snchat78-svg/Vyom/actions/runs/44745803330/artifacts/14632503315). Run #654 EXE artifact: **14633271119**.
- Package README and startup help now document `audio test`, which separates local tone, English SAPI and Hindi TTS playback routes and asks the user to confirm actual audible output.
- The code-level recovery/target-resolution/TTS/process-safety fixes are CI-verified. Actual audible output, Calculator close behavior and all remaining manual acceptance checks are not yet verified on the user's Windows device.
- **M10.4 ACTIVE / BLOCKED; M10.5 NOT STARTED.**

## M10.4 second voice-log investigation — 2026-11-22 (implementation committed; exact-SHA acceptance pending)

- The new voice logs show intermittent wake/command UnknownValueError and network timeouts, but the microphone capture/release loop remains active and later recognizes Hindi commands. This is intermittent speech-recognition quality/latency, not evidence that the microphone session permanently stopped.
- Notepad and Calculator opened with success=True stage=verified. Google Chrome also opened with success=True stage=verified in the second attempt, so this particular log does not support the claim that only Notepad and Calculator can ever open. Excel was different: the launcher path ended in success=False stage=launch_unverified; the launch request was not proven by an observed matching window.
- Chrome close reached the close_app intent, but the UI close did not complete and the fallback attempted to find an executable literally named from the raw transcript (gugal krom.exe). Fuzzy process termination is deliberately prohibited. This is a window-close/recognition integration defect, not a reason to relax process-name safety.
- The existing shared phonetic matcher treated soft-C / hard-C and the x spelling in words such as Excel inconsistently. It now normalizes sound patterns generically (including eksel ↔ Excel, gugal krom ↔ Google Chrome and the already-covered kailakuletar ↔ Calculator) before matching runtime-discovered application/window names. It does not add an app-name alias table.
- **64-bit window close correction:** WindowManager now declares PostMessageW with pointer-sized HWND, WPARAM and LPARAM types, and WindowsUICapability checks the API's return value before polling the exact observed window handle for disappearance. A rejected message is never reported as a successful close.
- **No unsafe process fallback:** when the live foreground window was matched and its UI close was attempted, the command executor preserves that UI result (including close_not_verified) instead of falling through to a process-name operation based on noisy speech. The user may need to resolve a save-confirmation dialog; Vyom will not force-kill the process.
- **Folder-root correction:** UniversalResolver now checks the actual existing standard Windows user-folder roots as well as their contents. It recognizes runtime Desktop, Documents, Downloads, Pictures, Videos, and Music locations, with bounded English/Hinglish/Hindi name forms for the Pictures/Photos folder. It does not invent a directory when that standard folder does not exist and does not turn a generic failed app-name into arbitrary photo matches.
- The logs also show RESPONSE MODEL AVAILABLE: False. A local deterministic response still answered “तुम कौन हो”; the knowledge lookup for the states question ended with status=sourced_excerpt, but the supplied extract does not include the final answer. This means some local reasoning/retrieval paths work, while a general model provider was not available during that session.
- The log reports Hindi SAPI unavailable and eSpeak NG missing; Vyom fell back to the selected Windows SAPI voice. The SAPI API call completed, but the log correctly does not claim that physical audio was heard or that an English voice pronounces Hindi naturally.
- **Regression coverage added:** generic Hinglish target scores, known-folder root resolution/absence/anti-guessing, Win32 PostMessageW signature, exact observed-HWND close and the rejected-message failure case. New file: tests/test_m10_4_voice_windows_log_fixes.py.
- **Implementation commits:** generic phonetic matcher aee57f28330aa1435f1969ed934f4eaa13dc538b, e150e6c261db21c3cc7882b4a8e719c206a02891 and source-format correction 7583fd96cdd588787516ef2ad49a58ffa2372977; pointer-safe Win32 API 838ec3cad9591d10156cf3ce90ff761c9ea0abab; close result fa2dc5949212d9c49429785e97a8eacc3d0f66f8; standard-folder resolver 27bfe5be23a4412916477b911155300b9517d8bb, 606de0c6f743f22fbc5ac558178985dc851c0bc9, 1d4ca50872e1aa62342c7eb33b330f3fe0cf8c9d, 5e961f0f021148affa212f53804e5927c4232026; observed-close no-fallback guard b3693bd45bcec1cad96e8dbea88bf821db000a6c; regression test f5209d1d606d891a52432e5d3c634d894d6738bd.
- **Source-review correction:** a malformed newline escape in the first matcher patch was caught before acceptance, corrected in commit 7583fd96cdd588787516ef2ad49a58ffa2372977, and retained in the exact-SHA CI gate; no pass is claimed for an untested intermediate commit.
- **Verification boundary at the time of this entry:** run #673 had not yet completed. That pending status was superseded by the exact-SHA run #680 record below; no actual-device pass is implied. No paid API, cloud TTS or forced process termination was added.
- **Phase gate unchanged:** M10.4 remains ACTIVE/BLOCKED until exact-SHA CI and actual-device evidence are reviewed. M10.5 remains NOT STARTED.

## M10.4 voice-log regression acceptance — exact-SHA CI passed (2026-11-22)

- **Exact code/test SHA:** 0f702b5d2b6f945cf82d9044daf2ecd46956740f. **GitHub Actions:** [run #680](https://github.com/snchat78-svg/Vyom/actions/runs/45009816529) completed SUCCESS on that exact SHA.
- **Full suite:** 536 passed, 4 warnings, 47 subtests passed in 311.87 seconds. The two failures reported by the previous #679 run did not reproduce; no regression test was deleted or skipped.
- **Transcript-recovery root cause:** the previous generic phonetic key folded ordinary “ch” into hard C/K. That made the noisy ending “kolo” sound identical to both “kholo” (open) and “chalu” (start), collapsing the confidence margin. Commit 0f702b5 preserves ordinary “ch” as a distinct sound. The existing test for “notepad kolo” now passes while the wider voice/brain suite remains green.
- **Other CI gates:** M10.2 benchmark/report generation and validation, M10.3 synthetic regression threshold gate, clean build, Windows EXE build and verification, CI-host executable smoke preflight, target-device package preparation and every artifact upload all passed.
- **Artifacts from run #680:** target package `Vyom_M10_4_Target_Device_Package` ID 14749029978 (51,386,597 bytes; expires 2026-12-22); EXE ID 14749950655 (51,383,874 bytes; expires 2026-11-29); M10.2 baseline ID 14749865988; M10.3 gate report ID 14749786301; CI-host preflight ID 14749622070. All are available under the Artifacts section of [run #680](https://github.com/snchat78-svg/Vyom/actions/runs/45009816529).
- **Acceptance boundary:** the workflow's executable smoke check ran on GitHub's Windows Server 2025 host, not the user's older Windows PC. A green CI result does not prove actual Excel/Chrome/Pictures launches, Hindi speaker audibility, local model availability, microphone quality or Office COM availability on the target device.
- **Phase decision:** M10.4 remains ACTIVE / BLOCKED pending target-device preflight and manual evidence. M10.5 remains NOT STARTED. No paid API or cloud TTS was enabled; no forced process termination was added.
- **Next target-device evidence:** use the run #680 target package, read `README_FIRST.txt`, run its preflight, then exercise Excel open/close, Chrome open/close, Photos/Pictures root, an actual image/PDF file, noisy Hindi/Hinglish open/close commands, and `audio test`. Return `M10_4_preflight.json`, `M10_4_target_device_evidence.json`, and the new diagnostic JSON files for review.



## Current hand-off — 2026-11-30

- Live branch: `updated`; branch HEAD before this hand-off update: `edc47f3e9e95b030acea43db8bee087b2fad070f` ([commit](https://github.com/snchat78-svg/Vyom/commit/edc47f3e9e95b030acea43db8bee087b2fad070f)).
- Exact-HEAD GitHub Actions run [#702](https://github.com/snchat78-svg/Vyom/actions/runs/45127503373) failed in `tests/test_voice_conversation_integration.py::test_executor_fast_paths_keep_open_search_on_tool_manager_and_close_on_live_hwnd`: 546 passed, 1 failed, 4 warnings and 54 subtests. The single failure compared `Notepad` with `notepad`; syntax/import checks passed. The resolver remains case-insensitive and the close capability uses the live observed HWND/title. Correct only the test's case-sensitive assertion; do not weaken window identity, HWND grounding or process-safety behavior.
- Previous accepted baseline: [run #680](https://github.com/snchat78-svg/Vyom/actions/runs/45009816529) on `0f702b5d2b6f945cf82d9044daf2ecd46956740f`: 536 passed, 4 warnings, 47 subtests. This is not the current HEAD.
- **Current phase remains M10.4 ACTIVE/BLOCKED.** The canonical reviewed target-device gate still requires a fresh package-matched preflight plus complete, reviewed manual evidence; the earlier submitted manual report recorded 2 PASS / 7 FAIL. CI-host smoke is not real-device acceptance. M10.5 remains NOT STARTED.
- Next repository task: correct the case-only test expectation, run the exact focused test and full CI on the new commit, inspect any failures and record the verified result. Do not report phase completion from this fix.
- New user requirement: continuous local live-screen observation with Hindi/Hinglish screen-grounded voice control. It is recorded as a planned M10.6 extension in `docs/VYOM_CONTINUOUS_SCREEN_SESSION_SPEC.md` and the ordered roadmap. M10.6 is NOT STARTED and cannot bypass M10.4/M10.5.
- Preserve the no-paid-by-default rule, current local-first settings, single WorldState/ScreenObserver ownership, explicit user control of capture, and action verification. If the target PC is still Windows 8.1 / low-memory, keep UIA-only as its baseline; do not require a large vision model there.


## Current hand-off — 2026-12-01 (M10.4 package binding)

- Active branch remains `updated`. Latest implementation commit reviewed: `dc8af07c2c2f82eaf2d58bdb3821ecf62a36ed3a` ([commit](https://github.com/snchat78-svg/Vyom/commit/dc8af07c2c2f82eaf2d58bdb3821ecf62a36ed3a)).
- Exact-SHA [GitHub Actions run #704](https://github.com/snchat78-svg/Vyom/actions/runs/46573723337) completed SUCCESS on that exact SHA. Complete suite: 549 passed, 4 warnings, 54 subtests in 411.43s. M10.2: 15/15 synthetic scenarios; M10.3: 22/22 synthetic checks; syntax/import checks, clean build, Windows EXE verification, CI-host smoke and every artifact upload succeeded.
- Bounded M10.4 improvement: the target package now includes `package_manifest.json` generated from the exact workflow SHA/run ID and packaged EXE SHA-256. The preflight validates the manifest against the actual EXE; missing/mismatched manifests block launch, and manual collection requires the manifest. Focused static regression tests were added in `tests/test_m10_4_windows_acceptance.py` and ran within the 549-test suite. The README/checklist document the command and limitations.
- Target package artifact [15452227159](https://github.com/snchat78-svg/Vyom/actions/runs/46573723337/artifacts/15452227159), 51,413,423 bytes, expires 2026-12-31. CI preflight artifact 15452227171; EXE artifact 15452152260. The downloaded package manifest was inspected and its EXE SHA-256 independently recomputed; both match the exact SHA/run. The manifest is an accidental-mixup guard, not a digital signature.
- **M10.4 remains ACTIVE / BLOCKED.** The CI-host report is not target-PC acceptance. The supported target Windows PC still needs a fresh package-matched preflight and complete manual evidence reviewed. Earlier manual evidence remains 2 PASS / 7 FAIL with most failure notes blank.
- M10.5 remains NOT STARTED. M10.6 continuous live-screen observation remains a planned requirement only and NOT STARTED. Preserve explicit user-controlled capture, visible indicator, OFF default, local-only optional vision, no cloud/paid fallback, and existing safe action/postcondition pipeline when its phase is reached.
- No `WORK_LOG.md` exists at repository root; the canonical phase state, checkpoint ledger, roadmap and M10.4 acceptance document were updated instead.
- Next single action: use the run #704 target package on the actual supported Windows PC and return the fresh preflight, diagnostic and manual-evidence JSON reports for review.



## Current hand-off — 2026-12-01 (exact package verification run #705)

- Working branch remains `updated`; latest implementation SHA reviewed: `959cd69d9a3f61557e2c4201b45690621c17d797` ([commit](https://github.com/snchat78-svg/Vyom/commit/959cd69d9a3f61557e2c4201b45690621c17d797)).
- Exact-SHA [GitHub Actions run #705](https://github.com/snchat78-svg/Vyom/actions/runs/46575050541) completed SUCCESS on that exact SHA. Complete suite: 549 passed, 4 warnings, 54 subtests in 187.28s. M10.2: 15/15 synthetic scenarios; M10.3: 22/22 synthetic checks; syntax/import checks, clean build, EXE verification, CI-host smoke and all uploads passed.
- The M10.4 package manifest now reports a distinct exit code 3 when required metadata is missing; exit code 2 remains the unsupported-OS gate and exit code 1 covers inspection/manifest mismatch or launch failures. The README and acceptance guide now match this contract.
- Target package artifact [15452492768](https://github.com/snchat78-svg/Vyom/actions/runs/46575050541/artifacts/15452492768), 51,415,566 bytes, expires 2026-12-31. CI preflight artifact 15452592246; EXE artifact 15452109154.
- Downloaded package manifest: source SHA `959cd69d9a3f61557e2c4201b45690621c17d797`, workflow run `46575050541`, EXE SHA-256 `7d6a4607a29e392f975b9e300fca4585ed4fb9db9cf7a8284b99898be3dc2dc3`. The packaged EXE hash was independently recomputed and matched. This is internal package binding, not a digital signature or target-device evidence.
- **M10.4 remains ACTIVE / BLOCKED** pending a fresh package-matched preflight and complete reviewed manual acceptance on the actual supported Windows PC. The prior manual report remains 2 PASS / 7 FAIL with most notes blank.
- M10.5 remains NOT STARTED; M10.6 continuous live-screen session remains NOT STARTED and must not be implemented before M10.4 and M10.5 exit gates.
- Next single action: run the run #705 package on the actual supported Windows PC and return its preflight, diagnostic and manual-evidence JSON reports for review.



## Current hand-off — 2026-12-01 (M10.4 manual-evidence launch prerequisite)

- The 2026-11-30 hand-off commit `846ce49556c4199b3d3b2ba1675f8e830bb90bcb` was verified on `updated`; exact-SHA [run #703](https://github.com/snchat78-svg/Vyom/actions/runs/46406596120) completed SUCCESS.
- Before this code increment, the live documentation HEAD `d36444d5ef89f0b3569fbff66ad5181f62b0e390` also passed exact-SHA [run #706](https://github.com/snchat78-svg/Vyom/actions/runs/46575719725): 549 tests, 4 warnings and 54 subtests.
- **Implementation commit:** [`746e4edbf6fbafc504b7075f512748082765dd1d`](https://github.com/snchat78-svg/Vyom/commit/746e4edbf6fbafc504b7075f512748082765dd1d). A focused assertion wording correction is in current tested HEAD [`e1021da8cec772c89ea5af10fc447632a84317db`](https://github.com/snchat78-svg/Vyom/commit/e1021da8cec772c89ea5af10fc447632a84317db).
- Exact-HEAD [GitHub Actions run #708](https://github.com/snchat78-svg/Vyom/actions/runs/46576603098) completed SUCCESS on that exact SHA. Full suite: **550 passed, 4 warnings, 54 subtests** in 243.82 seconds. M10.2 synthetic benchmark: 15/15 scenarios; M10.3 synthetic regression gate: 22/22 checks. Python syntax, core/voice imports, clean build, Windows EXE build/verification, CI-host clean-exit smoke, package preparation and all artifact uploads passed.
- **Bounded M10.4 improvement:** the manual-evidence collector now requires both a verified package manifest and a successful harmless EXE launch/clean-exit smoke before asking any manual questions. If the smoke is omitted or fails, all ten manual checks become `block`, the report records `target_device_blocked_launch_smoke`, and the collector exits non-zero. It cannot collect apparent application PASS results from a preflight-only or unlaunchable package.
- Verified target package: [artifact 15453665692 from run #708](https://github.com/snchat78-svg/Vyom/actions/runs/46576603098/artifacts/15453665692), 51,416,231 bytes, expires 2026-12-31. Downloaded the nested package and verified its manifest source SHA `e1021da8cec772c89ea5af10fc447632a84317db`, workflow run ID `46576603098`, and EXE SHA-256 `a2a96b70b852dc90172aa898b485e4a5fc6c73d614a83cfb46d7876d25e9fe3a`; the independently recomputed EXE hash matches. Outer artifact ZIP SHA-256: `0749fb6e30ee1540bd43e6fe2e84f9b7baa02537ae5f9b2e39175869af093ac9`. This is package identity binding, not a digital signature.
- **Acceptance boundary:** CI and the package smoke ran on GitHub-hosted Windows, not the user's physical Windows PC. M10.4 remains **ACTIVE / BLOCKED** until the current package receives a fresh package-matched preflight and complete manual evidence on the supported target PC, then those reports are reviewed. The earlier manual report remains 2 PASS / 7 FAIL with most failure notes blank.
- M10.5 remains NOT STARTED. M10.6 continuous local screen sharing remains NOT STARTED and strictly downstream of M10.4 and M10.5.
- No root `WORK_LOG.md` exists; this canonical state, checkpoint ledger, roadmap and M10.4 acceptance record are the progress log.
- **Next single action:** run the run #708 target-device package on the actual supported Windows PC and return `M10_4_preflight.json`, the `Vyom_Diagnostic_*.json` report, and `M10_4_target_device_evidence.json`.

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



## M10.4 launch-smoke report privacy hardening — CI checkpoint pending (2026-12-02)

- Implementation commit [468d3ae32c2ba1e02be94aa40c8ad5ff6de26864](https://github.com/snchat78-svg/Vyom/commit/468d3ae32c2ba1e02be94aa40c8ad5ff6de26864) on the canonical `updated` branch; documentation wording correction [d8e40dbbe203280156c9895c69d0d1c3c898dfd2](https://github.com/snchat78-svg/Vyom/commit/d8e40dbbe203280156c9895c69d0d1c3c898dfd2).
- The M10.4 PowerShell launch-smoke JSON no longer stores arbitrary stdout/stderr excerpts. It retains only smoke status, process exit code, whether the expected goodbye marker was observed, and the exception type. Stderr is still drained to avoid a full-pipe stall; raw stream text remains transient and is not written to the report.
- Added a focused static regression in `tests/test_m10_4_windows_acceptance.py`; updated the acceptance guide and target-package README. This is a privacy/evidence-quality improvement only; it does not claim a target-device pass.
- Exact-SHA run [#714](https://github.com/snchat78-svg/Vyom/actions/runs/46808641102) was observed on documentation HEAD `d8e40dbbe203280156c9895c69d0d1c3c898dfd2`, but remained in progress at `Run Complete Test Suite` during this checkpoint. No test count or green result is claimed. Run #713 was cancelled by the workflow's newer-push concurrency after the test wording correction; it is not recorded as a test failure.
- The latest actual-device reports currently in the Library are dated 2026-11-11: Windows 8.1 Pro x64, 3,558 MB visible RAM; preflight/harmless-exit smoke passed, but manual acceptance remains 2 PASS / 7 FAIL with blank observations on most failures. No newer M10.4 target-device report was found in the Library search.
- **Phase gate unchanged:** M10.4 remains ACTIVE / BLOCKED until a fresh package-matched preflight and complete reviewed manual evidence are supplied from the supported physical Windows PC. M10.5 remains NOT STARTED; M10.6 remains NOT STARTED and downstream of M10.5.
- No root `WORK_LOG.md` exists; this canonical state, checkpoint ledger, roadmap and acceptance guide are the repository progress record.
- **Next single action:** after the exact-HEAD workflow produces the refreshed target-device package, run that package on the actual supported Windows PC and return `M10_4_preflight.json`, `Vyom_Diagnostic_*.json`, and `M10_4_target_device_evidence.json`.


## M10.4 — Atomic preflight/evidence report persistence (2026-12-02; exact-SHA CI pending)

- The Windows acceptance collector now stages completed JSON beside the destination and commits it with a same-directory `File.Replace` (existing report) or `File.Move` (new report). Temporary files are cleaned in `finally`; a failed stage/replace leaves the previous completed report intact instead of truncating the final path.
- Added a focused static regression in `tests/test_m10_4_windows_acceptance.py`; updated the target-device acceptance guide and package README. The scope is report-file integrity only; it does not change manual evidence or the phase gate.
- Parent HEAD `74d8e3a92abbac16dc14063f484dd32d59d7c741` was checked against exact-SHA Actions run [#715](https://github.com/snchat78-svg/Vyom/actions/runs/46808988926): branch `updated`, run `in_progress` at `Run Complete Test Suite`; no failed step or result was reported at the last inspection. Run #714 was cancelled by the subsequent push before full-suite completion and is not treated as a failure or pass. The new checkpoint commit triggers a fresh exact-HEAD workflow; no test count or green status is claimed yet.
- **M10.4 remains ACTIVE / BLOCKED** until the supported physical Windows PC returns a fresh package-matched preflight, diagnostics, and complete manual evidence with all FAIL/BLOCK notes reviewed. The earlier report still records 2 PASS / 7 FAIL, with most failure notes blank.
- **Strict sequence unchanged:** M10.5 files/folders/Office remains NOT STARTED; M10.6 continuous local screen observation remains NOT STARTED and downstream of both M10.4 and M10.5. No device acceptance is inferred from CI.
- No root `WORK_LOG.md` exists; the canonical state, checkpoints, roadmap, and acceptance guides remain the progress record.
- **Next single action:** after the exact-HEAD workflow completes successfully and produces its package, run that package on the actual supported Windows PC and return `M10_4_preflight.json`, `Vyom_Diagnostic_*.json`, and `M10_4_target_device_evidence.json` for review.


## M10.4 — Collision-safe diagnostic report-directory probe (2026-12-02; exact-SHA CI pending)

- Fixed a data-loss/race risk in `tools/diagnostic_runner.py`: the writable-directory check previously wrote to and deleted the fixed path `.vyom_diagnostic_write_test`. If a user already had that filename, the probe could overwrite and delete it; simultaneous diagnostics runs also shared the same path.
- The probe now uses `tempfile.NamedTemporaryFile(delete=False)` with exclusive, collision-resistant creation inside the candidate directory, closes it before unlinking (Windows-compatible), and only attempts cleanup of its own generated path.
- Added a regression test that pre-creates the old fixed-name file and asserts its contents survive, while no generated probe files remain. Updated the one-click diagnostics guide.
- Parent HEAD `a47b3ebf7c9b4fa1d791510f566aebdaf0249c40` exact-SHA [Actions run #716](https://github.com/snchat78-svg/Vyom/actions/runs/46810051524) completed **SUCCESS** on `updated`: **554 passed, 4 warnings, 54 subtests**; M10.2 synthetic report **15/15**; M10.3 regression threshold gate passed; syntax/import, clean build, EXE verification, CI-host harmless launch smoke and all five artifact uploads passed. Target package artifact [15570567104](https://github.com/snchat78-svg/Vyom/actions/runs/46810051524/artifacts/15570567104) was uploaded. CI-host success is not physical-device acceptance.
- The new change is limited to diagnostics report-directory selection. It does not change runtime action policy, paid/cloud settings, screen observation, or release criteria.
- **M10.4 remains ACTIVE / BLOCKED** until a fresh package-matched preflight, diagnostics and complete manual evidence from the supported physical Windows PC are returned and reviewed; the older report remains 2 PASS / 7 FAIL with most failure notes blank. M10.5 remains NOT STARTED; M10.6 remains NOT STARTED.
- **Next single action:** after this new exact-HEAD workflow succeeds and its target package is produced, run that package on the supported Windows PC and return `M10_4_preflight.json`, `Vyom_Diagnostic_*.json`, and `M10_4_target_device_evidence.json`.


## M10.4 — Atomic Python diagnostics report persistence (2026-12-02; exact-SHA CI pending)

- Extended report-integrity protection to the separate Python one-click diagnostics path in `tools/diagnostic_runner.py`. The completed JSON is serialized before staging, written to a same-directory unique temporary file, flushed/synced, then committed with `os.replace`; failed writes clean up only their own temporary file and preserve any previous completed destination.
- Diagnostic filenames now include microseconds, avoiding collisions when two diagnostics runs begin in the same second.
- Added regressions for replacement failure (old complete report remains, staging file removed), serialization failure before staging, and no leftover temporary files on successful report creation. This is a distinct writer from the PowerShell preflight collector fixed in the preceding commit.
- Parent HEAD `38861af5278ed08cb26d1f72e1018cdbe2b80673` exact-SHA [GitHub Actions run #717](https://github.com/snchat78-svg/Vyom/actions/runs/46811988056) completed **SUCCESS** on `updated`: **555 passed, 4 warnings, 54 subtests**; M10.2 synthetic benchmark **15/15** and M10.3 synthetic regression checks **22/22**. Syntax/import, clean build, EXE verification, CI-host harmless smoke and target package upload passed. Target package artifact [15572126941](https://github.com/snchat78-svg/Vyom/actions/runs/46811988056/artifacts/15572126941). These are CI-host results, not real-device acceptance.
- **M10.4 remains ACTIVE / BLOCKED:** the latest target-device evidence found in the Library is still dated 2026-11-11 (Windows 8.1 Pro x64, 3,558 MB RAM) and records 2 PASS / 7 FAIL with most failure observations blank. No newer package-matched device reports were found in this run. M10.5 remains NOT STARTED; M10.6 remains NOT STARTED.
- **Next single action:** after the new exact-HEAD workflow completes and uploads its package, run that exact package on the supported Windows PC and return fresh `M10_4_preflight.json`, `Vyom_Diagnostic_*.json`, and `M10_4_target_device_evidence.json` for review.


- Pre-CI source review of the first atomic-writer draft caught over-escaped newline literals in the helper and test fixture. Corrected the literals and added an assertion that saved reports end with a real newline; no exact-SHA run or test result is claimed for the malformed draft.


## M10.4 — Restore existing diagnostics regressions and retain new atomic-write coverage (2026-12-02; exact-SHA CI pending)

- Final source review found that the preceding newline-literal correction commit had overwritten the existing `tests/test_m10_4_diagnostic_runner.py` content instead of appending to it. The eight pre-existing diagnostics regressions are restored intact; the new two atomic-write failure-path regressions are appended, and the success-path regression now checks the microsecond filename, real trailing newline and absence of leftover staging files.
- Run [#719](https://github.com/snchat78-svg/Vyom/actions/runs/46815034613) was triggered on `7ae885cace2574dd7f48644dcab66c3a0aa1d8d0`, but its full test suite was still running when this coverage defect was found. That run is not accepted as validation; the new push supersedes it and its status will be treated as cancelled/obsolete if concurrency cancels it.
- The corrected test module preserves all previous manual-note, evidence, checklist, diagnostics and directory-probe coverage, then adds only the two new report-writer failure tests. No release gate is weakened.
- **M10.4 remains ACTIVE / BLOCKED** pending fresh package-matched preflight, diagnostics and complete reviewed actual-device evidence. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** verify the exact-SHA workflow for the restored-test commit; after it passes and produces the target package, run that package on the supported Windows PC and return the three M10.4 JSON reports.


## M10.4 — Persist diagnostics report-write status in exported JSON (2026-12-02; exact-SHA CI pending)

- Fixed a reporting-contract defect in `tools/diagnostic_runner.py`: previously `report_write_status="saved"` was added only after the JSON had already been written, so the returned object said “saved” while the shareable file did not carry that status field.
- The status is now set to `saved` before atomic persistence. If the write raises `OSError`, the in-memory result changes to `failed` and the user sees an explicit error; a success label is no longer omitted from the saved report.
- Added success-path assertions against both the persisted JSON and returned object, plus a simulated disk-write failure regression that verifies `failed` status and no misleading JSON file.
- Parent HEAD `f8be40c8729855d405da92e6bd3592eea163b131` exact-SHA [GitHub Actions run #720](https://github.com/snchat78-svg/Vyom/actions/runs/46815324671) completed **SUCCESS** on `updated`: **557 passed, 4 warnings, 54 subtests**; M10.2 synthetic benchmark **15/15**, M10.3 synthetic regression checks **22/22**, Python syntax/import, clean build, Windows EXE verification, CI-host harmless smoke and all five artifacts passed. Target package artifact [15572068859](https://github.com/snchat78-svg/Vyom/actions/runs/46815324671/artifacts/15572068859). CI success is not actual-device acceptance.
- Existing diagnostics coverage was preserved: the test module contains the original 8 regressions plus the previously added 2 atomic-write failure regressions; this change adds 1 write-status regression (11 tests total).
- **M10.4 remains ACTIVE / BLOCKED** until the freshly packaged executable is run on the supported physical Windows PC and package-matched preflight, diagnostics and complete manual evidence are reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** verify this exact commit's full CI/package, then use its target-device package on the supported Windows PC and return `M10_4_preflight.json`, `Vyom_Diagnostic_*.json`, and `M10_4_target_device_evidence.json`.


## M10.4 — Handle report serialization failures in the one-click runner (2026-12-02; exact-SHA CI pending)

- Source review found that `_write_report_atomically` correctly serializes before creating a staging file, but `run_diagnostics` caught only `OSError`. A serialization `TypeError` or `ValueError` could therefore escape the runner instead of returning the documented `report_write_status="failed"` result.
- The runner now handles `OSError`, `TypeError`, and `ValueError` through the same explicit failure path. The existing atomic writer still raises on direct use, preserving its testable contract and old-report protection.
- Added a separate end-to-end regression that simulates a serialization failure and verifies the diagnostic flow returns `failed`, prints the save error, and does not claim a final JSON report.
- Parent HEAD `1d1116f8438099eb319bc4e27d061409d8a2d0e9` exact-SHA [Actions run #721](https://github.com/snchat78-svg/Vyom/actions/runs/46816430726) completed **SUCCESS**: **558 passed, 4 warnings, 54 subtests**; M10.2 benchmark 15/15, M10.3 synthetic gate passed, syntax/import, clean build, EXE verification, CI-host smoke, and all five artifacts passed. Target package [15574111703](https://github.com/actions/runs/46816430726/artifacts/15574111703). CI-host success is not target-device acceptance.
- The diagnostics test module retains all 11 previous regressions and adds this new case (12 tests total).
- **M10.4 remains ACTIVE / BLOCKED** until the exact-package preflight, one-click diagnostics and complete manual evidence from the supported physical Windows PC are returned and reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate this exact commit on CI, then execute its package on the target PC and review the three package-matched JSON reports.


## M10.4 — Voice output, wake recognition and stale recovery UX correction (2026-12-02; exact-SHA CI pending)

- User-supplied physical Windows voice logs showed two software-path issues: the Hindi eSpeak WAV route raised `RuntimeError`, after which a direct eSpeak process exit was treated as TTS success and prevented the Windows SAPI backup from running; and wake recognition tried `en-IN` first, accepting wrong non-empty transcripts such as “new” as a reason not to try `hi-IN`.
- Windows TTS now reports the WAV failure reason and returns control to the existing SAPI fallback instead of claiming success from an unverified direct eSpeak process. The voice controller logs the actual TTS stage/output status; physical audibility is still not claimed.
- Wake recognition now tries `hi-IN` first and `en-IN` second on the same captured utterance until a strict wake match is found. A non-wake transcript in the first language no longer suppresses the second language; wrong alternatives such as “Vivo” remain rejected.
- The recovery response now explains that all new computer actions remain paused until the user resolves the previous uncertain mission. The lock is **not** auto-cleared: `rahane do` / `रहने दो` cancels the old mission without replay; `ho gaya` / `हो गया` is only for an action the user independently confirmed already happened.
- The logs show Chrome/Calculator commands reached the executor but were intercepted by the restored recovery lock **before intent routing and app-launch dispatch**. Therefore they do not yet prove an application-launcher defect. After recovery is explicitly cancelled, the same app-open commands must be rerun and the actual windows verified.
- Parent HEAD `d9c3c174508037e22086550a496b981c889d2acf` exact-SHA [Actions run #722](https://github.com/actions/runs/46818496761) completed **SUCCESS**: **559 passed, 4 warnings, 54 subtests**; M10.2 synthetic report 15/15, M10.3 regression threshold gate 22/22, syntax/import, clean build, EXE verification, CI-host harmless smoke and five artifacts passed. Target package [15575381179](https://github.com/snchat78-svg/Vyom/actions/runs/46818496761/artifacts/15575381179). These results validate the parent SHA only, not this new voice correction or physical audibility.
- Focused regressions added for Hindi-first wake recognition, English fallback after a wrong Hindi transcript, rejection of wrong-language wake candidates, and Windows TTS fallback after WAV playback failure.
- **M10.4 remains ACTIVE / BLOCKED** pending exact-SHA CI plus fresh package-matched preflight, one-click diagnostics and complete physical-device manual evidence. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** verify this voice-correction commit's exact-SHA CI/package, then run it on the target Windows PC; resolve the old recovery lock explicitly and retest audible startup/response, wake activation, Chrome, Calculator and a file/folder action before submitting all three M10.4 JSON reports.


## M10.4 — Fair per-provider web lookup deadlines (2026-12-02; exact-SHA CI pending)

- The user's spoken capital-of-India query returned an honest `unknown` after a Wikipedia `TimeoutError`. The safe default retrieval chain already includes DuckDuckGo, but providers shared one aggregate deadline; a slow first provider could consume the complete budget before the second provider was invoked.
- `WebKnowledge.answer` now apportions the remaining aggregate lookup time across the providers not yet attempted. Each provider's existing bounded HTTP/DNS fetches use its slice; the overall lookup deadline and total fetch/result caps remain unchanged. A provider that times out no longer automatically starves the configured fallback while time remains.
- Added a deterministic clock-controlled regression that simulates a slow first provider and verifies the next provider receives the remaining deadline and can return a validated cited excerpt.
- The change does not turn network failures into guesses: if all providers fail or return no acceptable source, the result remains `unknown`.
- The preceding voice-fix commit `98e3caba405047eb2a3bca89d48f115618fe5d2d` has exact-SHA workflow [#723](https://github.com/snchat78-svg/Vyom/actions/runs/46867961625) running; its outcome is superseded for final acceptance by the next exact-HEAD run after this follow-up. No result is claimed for this change until its own exact-SHA CI completes.
- **M10.4 remains ACTIVE / BLOCKED** pending exact-SHA CI and fresh package-matched actual-device preflight, diagnostics and full manual evidence. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate the combined exact-HEAD voice and provider-fallback changes on CI, then use its exact package on the supported Windows PC to test audible output, wake activation, recovery cancellation and actual app/file operations.


## M10.4 — Make the eSpeak direct-process unit test platform-deterministic (2026-12-03; exact-SHA CI pending)

- Live `updated` HEAD at start: `f271561b5cd6534c9d93c6b3b29cb288e985013a`; exact-SHA [Actions run #724](https://github.com/snchat78-svg/Vyom/actions/runs/46868782065) failed in the complete suite: **562 passed, 1 failed, 4 warnings, 54 subtests**. Syntax, core imports and voice imports passed; later benchmark/build/package steps were skipped.
- The only failure was `tests/test_tts_voice_selection.py::test_local_espeak_fallback_uses_hindi_voice`. The test assumed the non-Windows direct eSpeak subprocess path, but the Windows runner correctly entered the safer WAV-render-and-play path; its fake subprocess returned `None` instead of WAV bytes. This was a platform-dependent test setup defect, not evidence to weaken the Windows WAV validation or SAPI fallback.
- Fix: explicitly isolate that unit test to the non-Windows direct-process branch by replacing the module's OS-name view with `posix`. Dedicated Windows tests continue to cover valid WAV playback, invalid WAV rejection, and SAPI fallback after WAV playback failure. Runtime code and safety behavior are unchanged.
- Focused and exact-HEAD full CI are pending for this correction. M10.4 remains **ACTIVE / BLOCKED** pending fresh package-matched preflight, diagnostics and complete reviewed evidence from the supported physical Windows PC. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** verify the focused TTS tests and exact-HEAD Actions run for this test-only correction; if green, run that exact package on the supported Windows PC and return the three M10.4 JSON reports.


## M10.4 — Bind one-click diagnostics to the exact packaged executable (2026-12-03)

- Live updated HEAD verified as 33236b3e34c42f9b9182b668808f1c3e44f99b7c; its exact-SHA Actions run [#726](https://github.com/snchat78-svg/Vyom/actions/runs/47030544472) completed SUCCESS. The build, full test suite, M10.2/M10.3 gates, EXE verification, CI-host smoke and target-package upload all passed. This is CI-host evidence only, not target-device acceptance.
- Added package-provenance metadata to the one-click diagnostics JSON. When running as a frozen EXE, it reads only the adjacent package_manifest.json, validates the M10.4 schema/source SHA/run ID/name/hash fields, and compares the manifest hash with the already-computed running EXE SHA-256. Missing, malformed or mismatched manifests remain explicitly unavailable/mismatch; source mode reports not_applicable.
- The report labels the manifest unsigned and explicitly says it is not a digital signature. No network, app launch, click, audio capture, extra observer, or paid provider was added.
- Added regressions for matching package, hash mismatch, missing manifest, and source-mode behavior. Focused tests and the new exact-HEAD CI are pending.
- **M10.4 remains ACTIVE / BLOCKED** until the supported physical Windows PC runs the exact package and returns package-matched preflight, diagnostic and complete manual evidence for review. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate these focused regressions and the exact-HEAD workflow, then run the exact artifact on the supported Windows PC and return the three M10.4 JSON reports.


## M10.4 — Surface package provenance and fail fast on M10.4 regressions (2026-12-03)

- Follow-up starts from live `updated` HEAD `3417d705b0a2c0b6c65cab35f3378897d2281087`. Exact-SHA [Actions run #727](https://github.com/snchat78-svg/Vyom/actions/runs/47032527975) was still running its full test suite when this follow-up was prepared; no pass/fail result is claimed for that SHA. The new push supersedes it under the workflow's newest-commit concurrency policy.
- The one-click diagnostics now exposes package provenance as an explicit automated check as well as JSON metadata: `pass` only when the running EXE SHA-256 matches the adjacent package manifest, `info` for source-mode runs, and `fail` for missing, invalid, or mismatched packaged metadata. Matched status text explicitly says the manifest is unsigned and not a digital signature.
- Hardened manifest parsing: schema version must be an actual integer (not Python's `true == 1` case), and workflow run IDs are bounded to 1–20 decimal digits before integer conversion. Malformed or oversized metadata returns an unavailable result instead of escaping into diagnostics.
- Added regressions for ambiguous/oversized metadata and for the visible `pass/info/fail` diagnostic status. Updated report test fixtures to include the expanded diagnostics result contract.
- Added a focused M10.4 test step before the full pytest suite in GitHub Actions. A focused failure now stops before the longer full-suite and EXE build stages; the full suite remains required and has not been removed.
- **M10.4 remains ACTIVE / BLOCKED** until the supported physical Windows PC runs an exact-HEAD package and supplies package-matched preflight, diagnostics and complete manual evidence for review. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate the focused M10.4 tests and full exact-HEAD workflow, then use that exact artifact on the supported Windows PC and return the three M10.4 JSON reports.


## M10.4 — Correct package-provenance diagnostic test facts (2026-12-03)

- Live `updated` HEAD was `247919c19bc504417ec08f716582781e473fb0e8`; exact-SHA [Actions run #728](https://github.com/snchat78-svg/Vyom/actions/runs/47033244537) completed **FAILURE** at the new focused M10.4 step: **63 passed, 4 failed, 4 warnings, 24 subtests**. Syntax, core imports and voice imports passed. Full suite, benchmarks, EXE build and artifacts were correctly skipped after the focused gate failed.
- All four failures had the same test-fixture cause: the mocked `_system_facts()` result in the package-provenance status test omitted required `python_implementation` and `python_version` fields read by `collect_automated_diagnostics()`. No runtime safety or package-matching failure was shown.
- Corrected the fixture to provide the complete system-facts contract, including OS/version, architecture, Python implementation/version, frozen-executable flag and memory data. Runtime behavior is unchanged.
- **M10.4 remains ACTIVE / BLOCKED** pending a new exact-SHA focused/full CI and fresh package-matched evidence from the supported physical Windows PC. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate the corrected focused regression and full exact-HEAD workflow, then use only its exact package for target-device preflight and acceptance evidence.


## M10.4 — Bound local package-manifest parsing and verify the exact build (2026-12-03)

- Starting from live `updated` HEAD `d4ec783a291f491fd17873008250b84474b945c2`. Exact-SHA [Actions run #729](https://github.com/snchat78-svg/Vyom/actions/runs/47034339844) completed SUCCESS: focused M10.4 tests **67 passed, 4 warnings, 24 subtests**; complete suite **573 passed, 4 warnings, 54 subtests**. M10.2/M10.3 gates, EXE verification, CI-host smoke, and target-device package upload also passed.
- Added a strict 16 KiB maximum for the adjacent `package_manifest.json` read in one-click diagnostics. The reader consumes at most the configured limit plus one byte, reports an oversized manifest as unavailable, and does not parse unbounded local metadata. This is a local-only defensive bound; the manifest remains unsigned and is not a digital signature.
- Added a regression proving oversized manifest data is rejected with `package_manifest_too_large`. No network, app launch, click, audio capture, new observer, paid provider, or phase transition was introduced.
- The exact build produced `Vyom_M10_4_Target_Device_Package` (about 49 MiB) and `Vyom_EXE`; both artifacts belong to run #729 and source SHA `d4ec783a291f491fd17873008250b84474b945c2`. CI-host preflight explicitly recorded all 10 manual checks as `not_run`; this is not target-device evidence.
- **M10.4 remains ACTIVE / BLOCKED** until the exact package is run on the supported physical Windows PC and its package-matched preflight, diagnostic and complete manual reports are reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** use the exact run #729 target-device package on the supported Windows PC and attach the three generated M10.4 JSON reports for review.


## M10.4 — Resolve spoken restart recovery without unsafe replay; trace factual answer handoff (2026-12-03)

- User-device log showed Hindi/Roman-Hindi commands were recognized, but a restored replay lock with no saved mission plan returned recovery_confirmation_required for every new computer action. The spoken reply nahin hua hai was classified as unclear because the parser required an additional retry phrase for every no-effect statement. Thus Notepad/Chrome commands correctly remained blocked; the log does not show an app-launch attempt.
- Updated recovery classification to distinguish a no-effect statement from a retry request. When the original plan is unavailable after restart, a clear nahi hua / nahin hua / नहीं हुआ statement now dismisses the old marker without replaying anything and records the user-confirmed, non-verified resolution. A live in-memory recoverable plan is not cleared by a bare no-effect statement; retry still requires explicit retry wording and fresh observation. ho gaya and rahane do retain their existing meaning.
- Added tests for Devanagari/Roman-Hindi no-effect phrases, no-replay cleanup after restart, and the live-plan guard. Added a voice-metadata regression confirming a Devanagari Hindi factual question is sent to the knowledge layer as Hindi and returns a cited sourced answer. Added privacy-safe logging for answer status, answer length and source count (never answer text).
- The supplied log reaches [KNOWLEDGE] LOOKUP END: status=sourced_excerpt but stops before response formatting / voice handoff. That indicates a source excerpt was retrieved; it does not establish whether the final answer was printed or audible. The new response-check log distinguishes retrieval from answer preparation.
- Hindi eSpeak WAV playback still fails on the device with a duration-validation error; Windows SAPI call completion is not proof of audible Hindi output. The duration guard is intentionally unchanged until a measured WAV duration and physical playback result are available.
- **M10.4 remains ACTIVE / BLOCKED** until this exact new package passes CI and the supported physical Windows PC supplies the fresh package-matched preflight, diagnostics and full manual evidence. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate this exact-HEAD recovery/knowledge regression set in CI, then test the resulting package on the Windows PC: nahin hua hai must clear only the stale no-plan marker, Notepad/Chrome must execute as fresh commands, and the capital question must produce a visible and audible cited reply.


## M10.4 — Broaden diagnostic-note credential redaction (2026-12-04)

- Hardened the local manual-evidence note sanitizer to redact common access/refresh tokens, client and secret keys, authorization headers, bearer credentials, AWS access-key IDs, GitHub token prefixes and Slack token prefixes in addition to the existing password/API-key/private-key patterns.
- Redaction remains fail-closed for the entire note; no credential value is copied into the JSON evidence report. Added parameterized regressions for each newly covered credential family.
- This is a local-only privacy hardening change. It does not alter runtime action behavior, network access, screen observation, paid-provider settings or phase order.
- M10.4 remains ACTIVE / BLOCKED: exact-package target-PC preflight and all ten manual acceptance observations still require user-device execution and review. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** run the latest exact-HEAD package on the supported Windows PC and return its package-matched preflight, diagnostic and complete manual evidence JSON reports.

## M10.4 — Structured diagnostic-note credential redaction (2026-12-04)

- Verified starting point: active branch `updated` was at `7537a657a50fc01955bb65a8ebf5d75620591dbc`. Exact-HEAD Actions [run #737](https://github.com/snchat78-svg/Vyom/actions/runs/47262507001) completed successfully: focused M10.4 **75 passed, 4 warnings, 24 subtests**; complete suite **588 passed, 4 warnings, 54 subtests**. Syntax/import checks, M10.2/M10.3 gates, clean build, EXE verification, CI-host smoke and artifact uploads all passed.
- That run produced `Vyom_M10_4_Target_Device_Package` (artifact `15806558867`) and `Vyom_EXE` for `7537a657a50fc01955bb65a8ebf5d75620591dbc`. It is a CI-built package only; no new target-PC preflight or manual acceptance is inferred from it.
- Extended the diagnostic note sanitizer to recognize credential assignments whose key/value are quoted in JSON or configuration snippets, including camel-case session tokens, private-key fields and authorization values. Matching notes continue to be replaced as a whole, so the secret itself is not copied into the evidence report.
- Added six focused regressions for JSON, quoted YAML/configuration, camel-case token, Basic authorization and exported private-key forms. This is local-only diagnostic privacy hardening; runtime action routing, network behavior, paid-provider defaults and phase order are unchanged.
- **M10.4 remains ACTIVE / BLOCKED.** The older submitted target-device report still records 2 PASS / 7 FAIL and incomplete failure notes. The fresh package-matched preflight and all ten manual observations from the supported Windows PC remain outstanding. M10.5 and M10.6 remain NOT STARTED.
- The GitHub workflow is responsible for CI/build validation; the user does not need to rerun CI manually. The target-device work should be one coordinated acceptance session using one exact-SHA package and the one-pass collector, not repeated ad-hoc launches.
- **Next single action:** use the newest successful exact-SHA target-device package for one Windows acceptance session and return its matching preflight, diagnostic and complete manual-evidence JSON reports.


## M10.4 — Align PowerShell manual-note redaction with diagnostic privacy controls (2026-12-05)

- Live starting branch updated HEAD: fe775eae92fbc02b5448947a90d69774ad4d6d9e. Its exact-SHA [Actions run #738](https://github.com/snchat78-svg/Vyom/actions/runs/47264310632) completed successfully; all listed build, focused-test, full-suite, benchmark, EXE verification, CI-host smoke and artifact-upload steps passed. The run has no failed job steps. Its success is CI evidence only, not target-PC acceptance.
- Found a remaining privacy gap: the Python diagnostic runner redacted quoted JSON/config credentials and common cloud/source-control token families, while the interactive PowerShell acceptance collector still used a narrower inline expression. A user-entered manual note could therefore be copied into the evidence JSON without matching the stronger Python rules.
- Replaced that narrow check with a bounded case-insensitive pattern covering quoted/unquoted credential assignments, session/OAuth/auth tokens, private keys, Basic/Bearer authorization, AWS access-key IDs, GitHub token prefixes and Slack token prefixes. A match still replaces the entire note; a redacted or empty note cannot retain a pass/fail/block result.
- Added a focused static regression that guards the PowerShell collector's pattern families and fail-closed result handling. No runtime screen capture, action execution, provider/network behavior or paid API setting changed.
- M10.4 remains ACTIVE / BLOCKED pending a fresh package-matched preflight and complete manual evidence from the supported physical Windows PC. M10.5 and M10.6 remain NOT STARTED.
- Next single action: validate this exact commit in GitHub Actions, then run its target-device package once on the supported Windows PC and return the matching preflight, diagnostic and ten-item manual evidence reports.


## M10.4 — Redact quoted multi-word credentials in acceptance notes (2026-12-06)

- Extended the PowerShell target-device collector and Python diagnostic-note sanitizer so quoted credential values containing spaces are treated as sensitive and the complete note is replaced, rather than allowing a multi-word secret to evade a token-without-spaces matcher.
- Added focused regressions for quoted JSON/YAML-style multi-word password, client-secret and refresh-token values, plus a collector contract check for both quote styles. No runtime action, screen observer, network provider, paid API setting or phase transition changed.
- Exact-HEAD focused/full CI is pending for this change; no test or build result is claimed yet.
- M10.4 remains ACTIVE / BLOCKED until the exact new package receives fresh package-matched preflight and complete ten-item manual evidence from the supported physical Windows PC, and those reports are reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** after exact-SHA CI succeeds, run that exact target-device package once and return its matching preflight, diagnostic and ten-item manual-evidence JSON reports.

## Latest M10.4 incremental record — redact short credential values (2026-12-06)

- Verified start: live `updated` HEAD `b30968c4fe4a27de6a31b6dda433d4ced6b81f45`; exact-SHA Actions [run #746](https://github.com/snchat78-svg/Vyom/actions/runs/47607829027) is SUCCESS for that exact SHA.
- Run #746 test results: focused M10.4 **86 passed, 4 warnings, 24 subtests**; complete suite **599 passed, 4 warnings, 54 subtests**. The M10.3 synthetic gate passed **22/22**. Python syntax/core/voice imports, clean build, Windows EXE verification, CI-host smoke and artifact uploads passed; the job had no failed steps.
- Exact-SHA CI artifacts include target-device package `Vyom_M10_4_Target_Device_Package` (artifact `15970800601`, 51,426,769 bytes), EXE artifact `15970676010`, and CI-only preflight `15970586229`. They are CI outputs, not physical-device acceptance.
- Further review found that both note sanitizers required at least four characters in credential assignment values. A short value such as `password=x` could therefore escape the credential-key matcher. The next bounded change lowers only the assignment-value minimum to one non-empty character in Python and PowerShell; dedicated bearer/provider-token length checks remain unchanged. Matching notes continue to be wholly replaced and pass/fail/block remains downgraded to not_run.
- Added Python behavior regressions for one-to-three-character values and a collector fail-closed regression, plus a PowerShell contract regression. This change does not touch runtime actions, screen observation, network access, audio, provider configuration, memory, or phase ordering.
- Exact-SHA CI for this new increment is pending; no result is claimed until the run for the new HEAD is inspected.
- **Current phase remains M10.4 ACTIVE / BLOCKED.** The user's Windows 8.1 / approximately 3.5 GB PC still needs a fresh preflight matching the exact new package, the diagnostic report, and all ten manual observations with useful non-sensitive notes. The old 2 PASS / 7 FAIL submission is not replaced by CI results. M10.5 and M10.6 remain NOT STARTED.
- The repository root has no `WORK_LOG.md`; this update is recorded in the canonical state, roadmap and checkpoint files.
- **Next single action:** once the new exact-SHA Actions run succeeds, run that exact target-device package on the supported Windows PC and provide its package-matched preflight, diagnostic and ten-item manual-evidence JSON reports for review.
- Verified immediately preceding exact-SHA baseline: live \`updated\` HEAD \`a627f5f88d645f43fd3dce75d3a418154f698d97\`; exact-HEAD [Actions run #748](https://github.com/snchat78-svg/Vyom/actions/runs/47638279154) completed **SUCCESS** for that SHA.
- Run #748: focused M10.4 **92 passed, 4 warnings, 24 subtests**; complete suite **605 passed, 4 warnings, 54 subtests**; M10.3 synthetic threshold gate **22/22**. Python syntax/tracked-file checks, core and voice imports, clean build, Windows EXE verification, CI-host harmless launch/clean-exit smoke, target-package creation and all artifact uploads passed; no job step failed.
- Exact-SHA #748 artifacts: target-device package \`15982689932\` (51,427,027 bytes), \`Vyom_EXE\` \`15983067259\`, and CI-only preflight \`15982933384\`. Package source SHA is \`a627f5f88d645f43fd3dce75d3a418154f698d97\`; these remain CI build outputs, not target-PC acceptance.

## M10.4 — Remove duplicate manual acceptance prompts (2026-12-06)

- Review of the target-device workflow showed that \`diagnostics\` in the packaged Vyom EXE and \`vyom_windows_acceptance.ps1 -CollectManualEvidence\` both asked the user for the same ten application checks. This forced duplicate testing and could create two different manual status reports for one device session.
- Consolidate manual evidence ownership in the existing package-matched PowerShell collector. It remains gated by supported Windows version, a verified package manifest/executable SHA-256 match, and successful harmless launch/clean-exit smoke. It still collects all ten manual observations once and keeps existing note redaction and fail-closed status rules.
- The Python one-click diagnostic now performs automated/read-only checks only. It does not call input(), ask manual questions, or record user-entered statuses. Its JSON explicitly sets \`manual_evidence_status=not_collected\`, \`manual_acceptance=[]\`, zero per-status counts, and identifies \`vyom_windows_acceptance.ps1\` as the manual evidence owner.
- Updated the packaged README, diagnostic guide and M10.4 acceptance guide so the user performs diagnostics once and the interactive ten-item checklist once, after the preflight/clean-exit gate. Added regression coverage that diagnostics never prompts and that its saved report labels manual evidence as not collected.
- This improves evidence consistency and reduces duplicated work; it does not weaken the preflight, package identity, launch smoke, action safety, privacy, or manual review requirements.
- Run #748 confirmed the immediately preceding HEAD \`a627f5f88d645f43fd3dce75d3a418154f698d97\`: **92 focused M10.4 tests**, **605 full-suite tests**, 4 warnings, 24 / 54 subtests, and M10.3 22/22; EXE verification and target package uploads passed.
- Exact-SHA CI for this single-owner workflow change remains pending until the new HEAD's own run completes. No new test count or device acceptance is claimed.
- **M10.4 remains ACTIVE / BLOCKED** until fresh package-matched preflight, automated diagnostic and the one complete ten-item manual evidence report from the supported physical Windows PC are returned and reviewed. The old 2 PASS / 7 FAIL report remains unresolved. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** after the new exact-SHA workflow succeeds, run its target-device package once on the supported Windows PC and return the three matching JSON reports.



## Latest exact-HEAD CI finding — 2026-12-09
- Live `updated` HEAD at inspection: `1481e9cfd97dab6f0d40e51b767e2fdb5b8a4fd2`; exact push workflow [run #749](https://github.com/snchat78-svg/Vyom/actions/runs/47641328421) failed in focused M10.4 tests.
- Failure: removing the diagnostics module's manual-note sanitizer also removed its `re` import, while the same module's package-provenance validator still calls `re.fullmatch`. Three provenance tests failed with `NameError: name 're' is not defined`; 64 focused tests passed, 4 warnings and 24 subtests passed. Full suite/build stages were skipped by workflow fail-fast.
- Narrow correction restores the standard-library import only; no validation rule or runtime behavior is relaxed. New exact-SHA CI is required before acceptance claims.
- M10.4 remains ACTIVE/BLOCKED pending exact-package physical Windows preflight and complete ten-item manual evidence. M10.5/M10.6 remain NOT STARTED.
- Next single action: validate the import correction on its exact SHA in Actions.


## M10.4 — Reject duplicate package-manifest keys (2026-12-10)

- Starting `updated` HEAD: `6df88a338aa2b827a5af8e60d86afd0e3ff22622`. Exact-SHA Actions [run #750](https://github.com/snchat78-svg/Vyom/actions/runs/48224390995) succeeded: focused M10.4 **67 passed, 4 warnings, 24 subtests**; complete suite **580 passed, 4 warnings, 54 subtests**; M10.2 benchmark **15/15**; M10.3 threshold gate passed; EXE verification, CI-host smoke and package uploads passed. CI-host preflight is not target-device acceptance.
- Review found that Python JSON decoding silently accepts duplicate object keys and keeps the last value. An ambiguous adjacent package manifest could therefore be interpreted differently by another tool.
- Add an `object_pairs_hook` that rejects duplicate keys at every JSON object depth. The existing provenance handler reports the manifest as unavailable/invalid JSON; no metadata is trusted and no validation is weakened.
- Add a focused regression with a duplicate `schema_version` key and a valid executable hash to prove the manifest fails closed. No runtime action, screen observer, network behavior, paid-provider setting or phase pointer changes.
- Exact-SHA CI for this new work unit is pending. Physical Windows acceptance remains outstanding; old 2 PASS / 7 FAIL evidence is unresolved. M10.4 ACTIVE/BLOCKED; M10.5 and M10.6 NOT STARTED.
- **Next single action:** inspect the exact-SHA CI for this commit, then use its matching package for the single supported-Windows acceptance session.


## M10.4 — Treat duplicate manifest keys as invalid package metadata (2026-12-11)
- Live `updated` HEAD `0be27a42af68abcbd439ba171ea35bb04b8224e4`; exact-SHA [Actions run #751](https://github.com/snchat78-svg/Vyom/actions/runs/48465821900) failed at the focused M10.4 gate: **67 passed, 1 failed, 4 warnings, 24 subtests**. The duplicate-key guard raised `ValueError`, but `_package_provenance` did not convert that parser rejection into its documented fail-closed `unavailable` result. Full suite, benchmarks, EXE build and artifacts were skipped by the focused gate.
- Corrected only the parser exception boundary: duplicate keys now produce `status=unavailable` and `reason=package_manifest_unreadable_or_invalid_json`; validation rules remain strict. Existing regression `test_package_provenance_rejects_duplicate_manifest_keys` covers the expected result.
- Exact-SHA CI for this correction is pending. Physical Windows acceptance remains outstanding; the earlier 2 PASS / 7 FAIL evidence is unresolved. M10.4 ACTIVE/BLOCKED; M10.5 and M10.6 NOT STARTED.


## M10.4 — Reject duplicate keys in the Windows PowerShell package collector (2026-12-18)

- Audit of the exact-SHA #752 package found a parser-consistency gap: Python diagnostics reject duplicate JSON object keys, but Windows PowerShell's `ConvertFrom-Json` can retain a duplicate property value. The manual acceptance collector could therefore mark a manifest verified even when Python diagnostics would reject the same package metadata.
- Added a bounded, string-aware JSON token scan to the existing PowerShell collector. It tracks property names separately for each object scope, decodes escaped property-name strings, and rejects a repeated key before `ConvertFrom-Json` is allowed to produce package identity fields. Case-sensitive JSON property names remain distinct.
- Added a focused static contract regression proving the duplicate-key guard runs before manifest conversion. This is a fail-closed M10.4 package-evidence consistency fix; no runtime action, screen observer, audio, network, or paid-provider behavior changed.
- Exact-SHA CI and Windows PowerShell 3 execution validation are pending. M10.4 remains ACTIVE/BLOCKED until a fresh package-matched preflight and all ten target-device manual checks are reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate this commit on its exact-SHA Windows Actions run, including the focused collector contract test, before using its package for the physical-device acceptance session.
