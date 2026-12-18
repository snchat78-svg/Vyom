# Vyom Phase Checkpoint Ledger

This file is the hand-off record across conversations. The repository code and CI are authoritative; this ledger points to the evidence and the next uncompleted task. Never restart a phase just because a new chat begins.

## Re-entry protocol (mandatory)

1. Read this ledger and `docs/VYOM_MIND_DEVELOPMENT_ROADMAP.md`.
2. Inspect the current `updated` branch head and newest GitHub Actions run for that exact SHA.
3. Read the target module and relevant tests; compare them with the phase checklist below.
4. Mark each acceptance item `implemented + tested`, `partial`, or `missing`. Search existing code/tests and commit history before proposing any change.
5. Implement only the first unmet acceptance item in dependency order. Do not recreate completed functionality in another module.
6. Update this ledger and roadmap in the same commit as the phase change. A phase is CI-verified only when the workflow for the same commit succeeds. A green CI does not claim real Windows/microphone validation unless that validation was actually performed.

## Checkpoint snapshot

- Branch: `updated`
- Verified M0.3 implementation: `3feb985aad0fe5c6c31c1be6189b7363f6a0d616`, [CI run 39399731304](https://github.com/snchat78-svg/Vyom/actions/runs/39399731304) succeeded with 299 passed and 12 subtests; EXE build/upload succeeded.
- Verified M0.4 implementation: `a499f3e61a30b7a5afb4ed3aacba47406c7fe06b`, [CI run 39400224264](https://github.com/snchat78-svg/Vyom/actions/runs/39400224264) succeeded with 300 passed and 12 subtests; Windows `Vyom.exe` built, verified and uploaded.
- M0.3 reuses existing M4 WorldState history and M5/M6 verification output; do not rebuild observers/verifiers.
- M0.4 routes typed and spoken turns through the same `ConversationManager` instance. The former direct text-to-executor bypass is covered by `tests/test_m0_4_shared_frontend.py`.
- M0 exit-gate audit implementation: `b92d277ebdb5a9bb49469612e4388b1979ff044c`, [CI run 39401980752](https://github.com/snchat78-svg/Vyom/actions/runs/39401980752) succeeded for the exact SHA. The full suite passed; Windows EXE build, verification, and artifact upload succeeded. The change added bounded payload-free mission plan topology and tested text/voice executor and verification parity.
- M0.1–M0.4 and the M0 automated exit gate are implemented and CI-tested. Real Windows, microphone, and cross-app interaction checks remain external validation.
- M1 payload-preservation repair `144909deaf50575b3b999337c895ab237d355c23` passed exact-SHA [CI run 39403055826](https://github.com/snchat78-svg/Vyom/actions/runs/39403055826).
- M1 confidence-margin guard `c87d406f3057a0497e6943301fe849b41ea6bf68` passed exact-SHA [CI run 39404026850](https://github.com/snchat78-svg/Vyom/actions/runs/39404026850).
- Direct AppsFolder ambiguity and tab-delimited parser correction `3f0b172edc5f3d69737da0eff4ad2ed97521b3f0` passed exact-SHA [CI run 39404982337](https://github.com/snchat78-svg/Vyom/actions/runs/39404982337).
- M1 final acceptance suite `6a7054de0828949f1f1bcade33a06cb9438fa192` passed exact-SHA [CI run 39405455918](https://github.com/snchat78-svg/Vyom/actions/runs/39405455918), including the full suite and Windows EXE build/verification/upload. Real audio/desktop acceptance remains external.
- Current M2 patch fixes target suppression in the semantic frame and adds target/payload separation, ambiguity alternatives and same-plan paraphrase tests. Exact-SHA CI pending.

## Current verified handoff — M10.4 target-device preflight passed; manual acceptance failed (reviewed 2026-11-11)
- **Current branch code/test SHA:** `22f56d4f3c18a061587540f54340a4b518fcdf7f`; exact-SHA [GitHub Actions run #647](https://github.com/snchat78-svg/Vyom/actions/runs/43008125560) succeeded. Build job, complete test-suite step, M10.2/M10.3 gates, Windows EXE build/verification, CI-host smoke and target artifacts succeeded. A numeric test count was not available in the inspected structured job result; do not infer one.
- **M10.4 remains ACTIVE/BLOCKED. M10.5 has not started.**
- User preflight: Windows 8.1 Pro `6.3.9600`, x64, 3,558 MB visible RAM, executable presence and harmless exit smoke PASS. Preflight scope is not manual device acceptance. The submitted EXE SHA-256 is `b2665167c303b96f9dccb52c53fd19cdbb660255ad23eb4cd01069d15077adf3`, matching the earlier run #645 device package.
- User manual evidence: status `manual_acceptance_failed`, with 2 PASS / 7 FAIL. PASS: Hindi/Hinglish text, microphone/STT/TTS (user-entered; audible Hindi output is not independently proven). FAIL: typed startup/exit, UI grounding, multi-step dependencies, postcondition verification, provider-outage unknown response, memory consent/opt-out, low-memory stability. Most notes are blank, so reproduce before assigning root cause.
- Supplied console logs: `isamen 25 + 25 joro` becomes unknown/mission-blocked; `kailakuletar kloj karo` becomes close-app but no matching process is found; no Hindi SAPI or eSpeak NG, so Windows-selected SAPI fallback is used; intermittent hi-IN/en-IN `UnknownValueError`; `tum kaise ho` local deterministic conversation succeeds.
- **Collector defect fixed:** the checklist's `screen_observation` item was missing from the PowerShell collector. Added it and a static contract test in SHA `22f56d4...`; exact-SHA run #647 passed.
- **Latest target package:** `Vyom_M10_4_Target_Device_Package` artifact ID `13849262991`, from run #647, expires 2026-12-11. Download via [run #647 Artifacts](https://github.com/snchat78-svg/Vyom/actions/runs/43008125560/artifacts/13849262991).
- **Next:** re-extract the run #647 package into a fresh folder; run preflight again against its rebuilt `Vyom.exe` to generate a matching `M10_4_preflight.json`; then run manual collection and record non-sensitive notes for every fail/block. Work on the first reproducible root cause inside M10.4; preserve the no-paid default and safety gates.
- Review note (2026-11-11): `RESPONSE MODEL AVAILABLE: False` is consistent with no configured optional local response model; it is not proof that the local semantic brain is absent. `VYOM_ALLOW_PAID_API=false` and `QWEN_LOCAL_ENABLED=false` are runtime defaults; optional local models are not guaranteed functionality until configured. The process closer's substring match plus `taskkill /F /IM` was a source-level concern at that review date, not a proven cause of the device failure. **Superseded 2026-11-20:** commit `8c4e057a2761a56d693cb9132a4ca9c37827dd98` now requires exact executable-name matching, rejects ambiguous instances, uses a PID-scoped graceful close and verifies exit without force-killing. Actual device verification remains pending.
- **Do not mark M10.4 complete or start M10.5.** CI success and a preflight PASS cannot override the target's seven manual FAIL statuses.

## Current phase hand-off## Current phase hand-off

- **Authoritative cross-chat tracker:** [`docs/VYOM_PHASE_STATE.md`](VYOM_PHASE_STATE.md). Read this file first before starting a phase; update it whenever phase status changes. Completed phases must be backed by an exact-commit CI run. Never restart a completed phase; resume the recorded in-progress phase or select the next explicitly listed incomplete item.

- M2 target-preservation patch `d40edb47ebc0be055c7a3b337661e70dcf80f11a` passed exact-SHA [CI run 39405929075](https://github.com/snchat78-svg/Vyom/actions/runs/39405929075); explicit generic UI targets such as `click Save` remain in the meaning frame.
- M2 confidence/hypothesis increment `d0dd7910c32169f1884759254e47b969c38429c8` passed exact-SHA [CI run 39415383368](https://github.com/snchat78-svg/Vyom/actions/runs/39415383368), including complete tests and Windows EXE build/verification/upload. Low/invalid-confidence action hypotheses stay unresolved.
- M2 local-semantic dispatch gate `74c6ec0c5f0baafd40272bf32342ee00d0dbc268` passed exact-SHA [CI run 39416145129](https://github.com/snchat78-svg/Vyom/actions/runs/39416145129): low-confidence executable plans and tied target candidates return terminal clarification with an empty plan.
- Stateless-normalization regression `7a92d936ab84322610bb7f6ab15725ea90fc36ed` passed exact-SHA [CI run 39416613583](https://github.com/snchat78-svg/Vyom/actions/runs/39416613583); unknown targets do not become learned aliases across turns. Persistent user-approved learning remains opt-in M9 work.
- Terminal-route precedence and no-plan guard `d1001544bd50dd308fe7293132aa4c72be2b0e2e` passed exact-SHA [CI run 39417115798](https://github.com/snchat78-svg/Vyom/actions/runs/39417115798), including complete tests and Windows EXE build/verification/upload. Terminal semantic clarification now outranks any stale model/contextual plan and yields no execution steps. M2 automated confidence, target-preservation, correction-state and route-precedence gates are green; noisy-voice benchmark and actual Windows desktop/microphone validation remain external. M3 audit follows without claiming M2 platform validation.
- M3 first increment `7e7cdd4aa604b6e71b3fdc0532f8a336ce5781d2` passed exact-SHA [CI run 39418664644](https://github.com/snchat78-svg/Vyom/actions/runs/39418664644), including 330+ passing tests and Windows EXE build/verification/upload. High-impact plans are held before MissionRuntime starts; unrelated commands cannot bypass pending confirmation; explicit confirm reuses the stored plan and cancel discards it. Risk heuristics remain conservative and app-specific risk coverage plus real desktop acceptance remain incomplete.
- Shared-front-end integration commit `20ef8416e82b6095ad7a91a345db4ad0bcd65e75` passed exact-SHA [CI run 39419318845](https://github.com/snchat78-svg/Vyom/actions/runs/39419318845). `command_engine.executor.execute("confirm action")` resumes the stored pending plan; `execute("cancel action")` discards it without starting the runtime. Complete tests and Windows EXE build/verification/upload passed. App-specific risk coverage and real desktop acceptance remain incomplete.
- Devanagari risk-label increment `b354be672afb30a1bb236b0e844fbf8a239ca1be` passed exact-SHA [CI run 39420557346](https://github.com/snchat78-svg/Vyom/actions/runs/39420557346): complete tests, syntax/import checks, Windows EXE build/verification/upload all succeeded. Tests cover Hindi deletion/account closure/payment/publishing labels, safe keyboard events, Save clicks and free-form typed payload isolation. Heuristic app-specific coverage and real desktop acceptance remain incomplete.
- M3 expanded risk coverage for account deletion/disablement, subscription/order changes, token revocation, integration disconnects and publication; exact-SHA CI run 39427132026 passed. The failed-prerequisite integration test in commit `7a83b53186017645ce73bc9a277b3faa6107a6a0` passed exact-SHA CI run 39608106621, including complete tests, Windows EXE build/verification and artifact upload.
- M4.7 adds a cross-component contract test between `WorldStateModel.snapshot()` and `ContextActionCompiler`: fresh UI focus resolves a contextual target, while stale nested UI evidence is clarified rather than guessed. The combined M4.7–M4.12 acceptance passed exact-SHA CI run 39615193598 on `57b43cfd52f5ef6c95c150257165e640be22e101`; real Windows UIA validation remains pending.
- M4.8 changes `WorldStateModel.snapshot()` to skip clipboard reads unless callers explicitly pass `include_clipboard=True`; tests guard both non-reading defaults and authorized opt-in reads. Included in the successful combined M4.7–M4.12 exact-SHA run.
- M4.9 adds a foreground-coherence guard: UIStateObserver compares the active window at capture start/end; contextual compilation refuses explicitly incoherent snapshots. Tests cover a switched foreground window, a stable window and clarification from incoherent context. Included in the successful combined M4.7–M4.12 exact-SHA run.
- M4.10 rejects explicitly incoherent UI observations in the shared autonomous freshness validator, stopping re-planning before reasoning even when timestamps are fresh; regression tests cover the guard. Included in the successful combined M4.7–M4.12 exact-SHA run.
- M4.11 makes the mission re-planning boundary require `ui.available=True`; missing or unavailable UI evidence blocks re-reasoning even with a fresh wrapper timestamp. Tests protect generic-helper compatibility and the no-reasoning failure path. Included in the successful combined M4.7–M4.12 exact-SHA run.
- M4.12 tightens the strict re-planning gate to require a valid, fresh nested UI timestamp; tests reject missing and stale UI timestamps. Included in the successful combined M4.7–M4.12 exact-SHA run.
- M5.6 closes the execution-side coherence gap: explicit `coherent=False` blocks semantic target dispatch before an action, and an incoherent post-action snapshot cannot verify success. Regression tests cover both no-dispatch and no-false-success paths; combined M5.6–M5.7 exact-SHA CI passed in [run 39719715495](https://github.com/snchat78-svg/Vyom/actions/runs/39719715495).
- M5.7 requires timestamped, fresh UI evidence before semantic target dispatch and after action completion; stale/missing pre-action evidence blocks dispatch and stale post-action evidence cannot verify success. Regression tests cover finite numeric timestamps, booleans/non-numeric values, NaN/infinities, stale snapshots and excessive future skew. Exact-SHA CI passed on `b7f566773ee23139fdd507e19b19588d8c587c33`; real Windows UIA validation remains pending.
- M7.1 adds public-source retrieval guardrails: unsafe explicit redirect destinations are refused, response bodies are capped at 1 MB maximum, successful evidence carries source type/count and makes `inference_used=false`, `independent_corroboration=not_checked`, and `source_content_trust=untrusted` explicit; failed retrieval is marked unknown without a fabricated answer. Tests and full Windows EXE CI passed for `09a59277a978d645292ecf4892e45e24cd24d99a` in [run 39720196175](https://github.com/snchat78-svg/Vyom/actions/runs/39720196175). M7 is not complete: cross-source corroboration/conflict handling, provider configurability and defense against DNS-resolved private destinations still need dedicated work.
- M7.2 extends source retrieval beyond the first hit and conservatively compares evidence from distinct hostnames. Numeric/date-like differences in strongly overlapping sentence contexts remain unresolved instead of being guessed; hostname count does not establish publisher independence. Four regression tests plus the legacy singular-source contract test are covered. Exact-SHA CI passed for commit `aa744d7261200de32c897829158ef585d6b2308b` in [run 39730872062](https://github.com/snchat78-svg/Vyom/actions/runs/39730872062).
- M7.3 — DNS-aware public destination guard **passed exact-SHA CI** on `72815257ca2f7deb89a82b86bee17c904536414a` in [run 39741822185](https://github.com/snchat78-svg/Vyom/actions/runs/39741822185): full test suite, syntax/import checks, Windows EXE build, EXE verification, and artifact upload succeeded. DNS failures, empty answer sets, and non-global DNS results are blocked before fetches and redirects. The preflight-only transport still had a DNS time-of-check/time-of-use gap; M7.4 is addressing it.
- M7.4 — **transport-level DNS pinning passed exact-SHA CI** on `f417bebeecd902bbfe1111bbad623eaaaeceb4a0` in [run 39746025751](https://github.com/snchat78-svg/Vyom/actions/runs/39746025751). The actual HTTP/HTTPS connection validates every DNS answer and connects to the numeric sockaddr from that same answer set; HTTPS preserves the hostname for SNI/certificate checks and Host authority. Ambient proxies are disabled on this fetch path. Regression coverage includes numeric-IP pinning, mixed public/private rejection, malformed resolver output, TLS hostname preservation and opener policy. CI passed 364 tests and 28 subtests, syntax/import checks, Windows EXE build/verification and artifact upload. Live external-network/TLS behavior still requires real-environment validation; M7 remains incomplete. **Next: M7.5 configurable retrieval providers.**
- M7.5 — **configurable bounded retrieval providers passed exact-SHA CI** on `90ae4ead63c586b8da98191d5266254736c5269d` in [run 39753595589](https://github.com/snchat78-svg/Vyom/actions/runs/39753595589). Added the `RetrievalProvider` callback contract and routed the built-in Wikipedia/DuckDuckGo providers through it. Provider order/failure, unsafe citation rejection, empty-provider unknown fallback, normalized-host dedupe, malformed generator output, 4-provider cap, 3-results/provider cap, 6 results/lookup, 6 network fetches/provider / 12 total, and excerpt/title/site/URL/answer size limits are covered. `client.fetch_text()` applies the shared public URL/DNS-pinned transport and request caps; the backward-compatible singular `source` field remains. Exact-SHA CI passed 373 tests and 28 subtests, syntax/import checks, Windows EXE build/verification and artifact upload. Provider callbacks are local trusted code, not sandboxed; custom network code must use `fetch_text`. **Next: M7.6 broader semantic contradiction detection.**
- M7.6 — **broader semantic contradiction detection passed exact-SHA CI** on `6d5101f10a2c35d2f2bf2699d2960db861f6dfd9` in [run 39757311244](https://github.com/snchat78-svg/Vyom/actions/runs/39757311244). Added context-gated signals for selected opposing non-numeric predicates (open/closed, permitted/prohibited, safe/dangerous, true/false and selected Hindi pairs) and shared-context negation. Numeric/date conflict remains higher priority. Relation `potential_semantic_conflict` returns `answer_status=conflicting_sources` and explicitly leaves the claims unresolved. Seven regression tests cover non-numeric opposition, negation, paraphrased access wording, unrelated claims, compatible differently worded claims, Hindi open/closed, and the end-to-end unresolved response. First CI attempt surfaced a Hindi Unicode cue/anchor issue; the original-sentence cue matcher and cue-stripped anchor calculation corrected it. Final exact-SHA CI passed 380 tests and 28 subtests, syntax/import checks, Windows EXE build/verification and artifact upload. Limitations remain for implicit, low-overlap, unlisted-antonym and nuanced multilingual contradictions. **Next: M7.7 source-quality evaluation.**


## M8 detailed acceptance record
- Commit `0253010a1df4837a926631a63ad27042ce1f0d87`; exact-SHA CI [39899815866](https://github.com/snchat78-svg/Vyom/actions/runs/39899815866) passed with 395 tests and 30 subtests. The run passed Python syntax, core/voice import checks, the complete pytest suite, clean build, Windows EXE build/verification, and artifact upload.
- New coverage in `tests/test_m8_reasoning_evaluation.py`: conflict is unresolved even if a provider incorrectly reports success and includes an asserted answer; unknown/weak evidence is not promoted to a fact even with `success=True`; citations are retained; inferred output is labelled; provider exceptions and model unavailability preserve deterministic fallback behavior.
- Existing `tests/test_local_qwen_provider.py`, `tests/test_deep_reasoner_gateway.py`, `tests/test_response_engine_model_budget.py`, and voice integration tests cover provider fallback, invalid gateway output, deterministic factual lookup and offline-safe conversation/action paths.
- Limitation: metadata statuses are provider assertions, not independent proof; generated inference and quality heuristics are not fact verification. Real Windows/audio and live network behavior need separate acceptance evidence.


## M9.1 acceptance record — passed exact-SHA CI (2026-10-23)
- Existing components inspected: `memory/session_memory.py`, `memory/selection_manager.py`, `ai_core/skill_registry.py`, `ai_core/skill_builder.py`, `ai_core/mission_runtime.py`, `ai_core/conversation_manager.py`, `ai_core/model_gateway.py`, `ai_core/logger.py` and related tests.
- Deliverables: `docs/VYOM_M9_MEMORY_INVENTORY.md`, proposed `docs/schemas/vyom_user_memory.v1.schema.json`, and `tests/test_m9_1_memory_inventory.py`. A root ignore rule prevents default local skill-registry JSON/temp files from being committed accidentally.
- Exact-SHA [run 39900778509](https://github.com/snchat78-svg/Vyom/actions/runs/39900778509) passed: 399 tests + 30 subtests, Python syntax/core/voice imports, clean build, Windows EXE verification and artifact upload. No runtime long-term personal-memory storage was added. **Next: M9.2 explicit opt-in and record-level approval.**


## M9.2 acceptance record — passed exact-SHA CI (2026-10-23)
- `ai_core/memory_consent.py` and typed-text CLI hooks in `ai_core/main.py` implement default-off session consent, pending-candidate review, explicit per-record approval and fail-closed write authorization.
- `tests/test_m9_2_memory_consent.py` covers default-off, consent disclosure, separate approval, tamper/scope/expiry rejection, withdrawal, restart default-off and no disk writes.
- Exact-SHA [run 39901852967](https://github.com/snchat78-svg/Vyom/actions/runs/39901852967) passed on `2401889a7efa0248736e196961063db160f09a6c`: 408 tests + 30 subtests; syntax/import, clean build, Windows EXE verification and artifact upload succeeded.
- Consent/approval is session-only; M9.2 itself does not persist memory records.

## M9.3 acceptance record — passed exact-SHA CI (2026-10-23)
- `ai_core/user_memory_store.py`: local per-user versioned JSON store; strict envelope/record schema; cap 256 records/1 MB; atomic writes; no silent overwrite of corrupt/unsupported stores.
- `ai_core/memory_consent.py` and `ai_core/main.py`: typed proposal, review, per-record approval, and explicit save; reads gated by current consent; no automatic speech-transcript learning.
- `tests/test_m9_3_user_memory_store.py`: round-trip/reload, metadata retention, consent-off/restart, scope/expiry/lifecycle, structural tamper, corrupt/unknown/oversized store, explicit CLI approval/save and atomic-write rollback.
- Exact-SHA [run 39906002229](https://github.com/snchat78-svg/Vyom/actions/runs/39906002229) passed on `de32220023fca744089edcd0311a0d2234a4daae`: 419 tests + 30 subtests; syntax/import, clean build, Windows EXE verification and artifact upload succeeded.
- **Next: M9.4 — review, export and deletion.** Test durable file verification, safe user-selected export paths, no credentials/transcript leakage, delete-one/delete-all and reload-after-deletion.


## M9.4 hand-off — ready, not started
- Add inspection and export for the current user's approved records, plus delete-one/delete-all and durable verification. Never report deletion success if filesystem validation fails.
- Global opt-out must immediately block use; distinguish opt-out from deletion. All read/export paths must fail closed on a corrupt or unsupported store.
- Record M9.4 results in this ledger and canonical phase state only after exact-SHA full CI passes.


## M9.5 acceptance record — passed exact-SHA CI (2026-10-23)
- `ai_core/memory_learning_policy.py` projects only allow-listed presentation preferences with enumerated values; arbitrary stored text, corrections and workflow summaries do not enter the reasoning hints.
- `ai_core/autonomous_agent.py` adds the hints to compile/initial reasoning/replanning context without changing the user's goal. `ai_core/model_gateway.py` specifies advisory-only semantics; risk/confirmation and verification remain independent gates.
- `tests/test_m9_5_memory_learning_safety.py` covers scope, expiry, revoked/unapproved records, conflicting values, spoofed contracts, store-read failure, goal preservation and risk confirmation.
- Exact-SHA [run 39912869937](https://github.com/snchat78-svg/Vyom/actions/runs/39912869937) passed on `6f9a99e05555c8c25ac6bcb546934aa6f61d1afc`: 436 tests + 30 subtests; syntax/import, clean build and Windows EXE verification/upload succeeded.

## M10.1 acceptance record — passed exact-SHA CI (2026-10-23)
- Corpus: `tests/fixtures/m10_1_vyom_benchmark_corpus.json` — synthetic, versioned, contract-only cases.
- Protocol: `docs/VYOM_M10_BENCHMARK_PROTOCOL.md`; tests: `tests/test_m10_1_benchmark_corpus.py`.
- Acceptance checks required category coverage and language variants; every fixture has an expected outcome, must-hold and must-not constraints. No actual performance result is inferred from corpus coverage.
- Exact-SHA [run 39913443550](https://github.com/snchat78-svg/Vyom/actions/runs/39913443550) passed on `5841279846599e349dedaadd942ce7736e6c82c2`: 440 tests + 30 subtests; syntax/import checks, clean build, Windows EXE verification and artifact upload all succeeded.
- **Next: M10.2 — reproducible metrics runner and baseline.**


## M10.2 acceptance record — passed exact-SHA CI (2026-10-24)
- Exact tested branch commit `5daeb9c5ec83bccb41a96f362c4141282551640f`; [run 40070421856](https://github.com/snchat78-svg/Vyom/actions/runs/40070421856) succeeded with 449 tests + 30 subtests.
- Workflow step `Run M10.2 Offline Benchmark and Validate Report` passed after pytest. It generated and validated `artifacts/m10_2/benchmark_report.json` and `artifacts/m10_2/metrics_summary.json`.
- The Windows EXE was built and verified. Artifact `Vyom_M10_2_Benchmark_Baseline` (ID `12550488787`) and `Vyom_EXE` (ID `12551071242`) were uploaded.
- Baseline is fixed synthetic fixture/harness conformance only. Product accuracy/safety and product latency are explicitly not measured.

## M10.3 acceptance record — passed exact-SHA CI (2026-10-24)
- Exact-SHA run [40077787538](https://github.com/snchat78-svg/Vyom/actions/runs/40077787538) passed on ec5f4753e6e386cdd50d5cf508de78732939862a.
- Full test result: 459 tests + 30 subtests; M10.2 benchmark report passed validation; M10.3 threshold output reported 22 checks passed, 0 failed.
- Artifact outputs: Vyom_EXE ID 12553818070; Vyom_M10_2_Benchmark_Baseline ID 12553669304; Vyom_M10_3_Regression_Gate ID 12553967403.
- Product accuracy/safety/latency remain unmeasured by the synthetic runner.

## M10.4 work-in-progress checkpoint (updated 2026-10-25)
- CI-host helper: `tools/vyom_windows_acceptance.ps1` collects OS/version/build, architecture, visible RAM and EXE hash/size; optional `-AttemptLaunchSmokeTest` sends only the harmless `exit` command.
- New opt-in `-CollectManualEvidence` mode prompts for the nine target-device acceptance checks. Only explicit `pass`, `fail`, `block`, or `not_run` is accepted; blank/invalid input remains `not_run`. Notes are limited to 240 characters and credential-like patterns are redacted. GitHub Actions cannot claim target-device evidence.
- Static safety-contract tests: `tests/test_m10_4_windows_acceptance.py`.
- Exact-SHA [run 40175621834](https://github.com/snchat78-svg/Vyom/actions/runs/40175621834) passed on `c025c32b9ae0f4e29339e2c26c8e3d0a589e06fd`: **463 tests + 30 subtests**, syntax/import, clean build, 22/22 M10.3 thresholds, Windows EXE verification, CI-host clean-exit smoke and artifacts.
- An initial CI attempt exposed a Windows PowerShell parsing issue; the non-ASCII prompt separator and quoted regex were corrected, and the follow-up exact-SHA run passed. The failed attempt is not counted as a successful gate.
- **Still blocked:** target-device checks are not independently verified and remain pending. The current Python 3.11 package requires Windows 8.1/version 6.3 or newer; Windows 8.0/version 6.2 is blocked. The user's reported Windows 8 64-bit / 2 GB RAM needs exact OS-version preflight and low-memory device evidence.
- **Next:** supported target-device report and manual acceptance evidence; keep M10.4 in progress until evidence is reviewed. Do not advance to M10.5 based on CI-host evidence alone.


## M10.4 target-device package milestone (2026-10-25)
- Commit `50c5a18c75daa2e16f11dd6e455065554996dcfe`; exact-SHA [run 40190738625](https://github.com/snchat78-svg/Vyom/actions/runs/40190738625) passed with 464 tests + 30 subtests, syntax/import checks, clean build, 22/22 M10.3 thresholds, Windows EXE verification and package/artifact upload.
- Artifact `Vyom_M10_4_Target_Device_Package` (ID 12598460548, expires 2026-11-24) contains the EXE, PowerShell evidence collector, checklist and `README_FIRST.txt`.
- Status remains **M10.4 in progress** until the actual target-device preflight and required manual checks are supplied and reviewed. Do not start M10.5.


## M10.4 observed EXE log review and regression fixes (2026-10-28)
- Log was supplied directly by the user; raw private transcript/full log is not copied into the repository. The structured finding summary is in docs/VYOM_M10_4_OBSERVED_LOG_REVIEW.md.
- Latest exact-SHA CI [40631719205](https://github.com/snchat78-svg/Vyom/actions/runs/40631719205) on 1144c8de227a2a5d344ddf3aa17a7f5792305b3a passed 473 tests + 30 subtests, M10.2/M10.3 gates, EXE verification and fresh package artifacts.
- Do not equate TTS subprocess success with audible playback. The new Windows WAV playback helper has hardware-free regression coverage; actual output still requires target-device acceptance.


## M10.4 latest CI refresh — 2026-10-29
- Current code/test SHA: `93a6be04973bff3854d4c7a6ed2e2b794e2764b2`; exact-SHA [run 40818579534](https://github.com/snchat78-svg/Vyom/actions/runs/40818579534) passed **483 tests + 30 subtests**, syntax/core/voice imports, full suite, clean build, M10.2 report validation, M10.3 22/22 thresholds, Windows EXE verification, CI-host smoke preflight and artifact upload.
- Latest package `Vyom_M10_4_Target_Device_Package` ID `12873975747` expires 2026-11-28; EXE ID `12874020570` expires 2026-11-05; CI preflight ID `12873631976`.
- Required next evidence: `M10_4_preflight.json` from the actual target PC. Python 3.11 package requires Windows 8.1/version 6.3 or newer; Windows 8.0/version 6.2 is unsupported. If supported, submit target-device evidence. CI success does not clear this blocker.


## Latest verified M10.4 continuation — 2026-11-09

- Exact code/test SHA: \`9dc2d538a3d4b481ae4903a2023454dce89c138c\`.
- Exact-SHA [GitHub Actions run 42579639353](https://github.com/snchat78-svg/Vyom/actions/runs/42579639353) succeeded: **512 tests + 47 subtests**, M10.2 benchmark validation, M10.3 synthetic gate, Windows EXE build/verification, CI-host smoke and all target-device/report artifacts uploaded.
- Implemented bounded request-shell normalization for supported English/Hindi/Roman-Hindi/Hinglish polite framing. Fixed wake-name-prefixed command precedence over greeting recognition while preserving compound-goal precedence.
- The paid-provider environment compatibility test now explicitly opts in only in the test's temporary env file; this does not change the production no-paid default.
- Artifacts: target-device package 13656313986 (expires 2026-12-09), EXE 13656497909 (expires 2026-11-16), CI preflight 13657031407, M10.2 baseline 13656842068, M10.3 report 13656517888.
- **M10.4 remains BLOCKED for real target-device acceptance.** Next action is run the preflight from the new package and submit \`M10_4_preflight.json\`; no M10.5 phase start until the real-device gate is reviewed.


## M10.4 decision/action safety increment — 2026-11-09 (CI pending)

- Changed `ai_core/action_risk_policy.py` to inspect independent target descriptors (`target`, `label`, metadata target/target_label/target_description) and independent effect descriptions (`description`, `confirmation_reason`, metadata equivalents).
- Does not scan `args`, typed text, queries or payload values. Existing safety behavior remains: a word like "delete" inside text intended for typing is not itself a delete action.
- Added `test_action_labels_and_confirmation_reasons_are_checked_independently` for masked delete/send side effects and a benign Save action. Existing typed-payload negative test remains part of the suite.
- Exact code/test SHA and CI status will be recorded after the workflow for this commit completes. Until then, this increment is implementation-pending-verification, not a passed phase.
- M10.4 target-device acceptance remains **BLOCKED** pending actual-PC `M10_4_preflight.json` and manual evidence. No M10.5 start.


### M10.4 safety-increment CI correction — 2026-11-09

- First run [42581529285](https://github.com/snchat78-svg/Vyom/actions/runs/42581529285) failed only the new natural-phrase regression (`send an invite`); 512 tests and 47 subtests passed. The code did not yet recognise the article between "send" and "invite".
- Corrected the effect phrase pattern for optional `a/an/the` and "invitation" variants. The test remains natural-language wording. This follow-up requires a fresh exact-SHA full CI run.


### M10.4 action-risk descriptor improvement — passed exact-SHA CI (2026-11-09)

- Verified code/test SHA `c34e339110c92cf08e46cd040ce8397a77084eab`; exact-SHA [run 42581734953](https://github.com/snchat78-svg/Vyom/actions/runs/42581734953) succeeded.
- Full suite **513 tests + 47 subtests**; M10.2 benchmark report passed; M10.3 synthetic threshold report **22/22**; syntax/import checks, clean build, Windows EXE build/verification, CI-host smoke and all artifact uploads passed.
- First attempt [42581529285](https://github.com/snchat78-svg/Vyom/actions/runs/42581529285) exposed that "send invite" did not cover "send an invite". Corrected the matcher without weakening the natural-language regression; follow-up exact-SHA CI passed.
- Artifacts: target-device package 13657003664 (expires 2026-12-09); EXE 13657775705 (expires 2026-11-16); CI preflight 13657950237; M10.2 baseline 13657876556; M10.3 report 13656749281.
- **Next required action:** actual-PC preflight and manual acceptance evidence. CI-host smoke is not device acceptance. M10.4 remains active; no M10.5 start.


## M10.4 one-click device diagnostic increment — exact-SHA verified (2026-11-11)
- Exact code/test commit `d8e2180b6dc776882636d23eaa866e471c232570`; [GitHub Actions run #43015924019](https://github.com/snchat78-svg/Vyom/actions/runs/43015924019) succeeded.
- **520 tests passed, 4 warnings, 47 subtests passed**; syntax/import checks, M10.2 15/15, M10.3 22/22, Windows EXE build/verification, CI-host preflight and artifacts passed.
- The existing app launcher includes `diagnostics` / `3`; new module `tools/diagnostic_runner.py`, regression file `tests/test_m10_4_diagnostic_runner.py`, and package guide are tracked.
- Latest package artifact **13852587594** from run #43015924019. Run its preflight against its own EXE, then run the diagnostic on the actual target PC and share `Vyom_Diagnostic_*.json`.
- Manual status inputs are unverified user observations. Device diagnostic/CI success alone does not prove actual microphone recording, audible Hindi TTS, screen grounding or workflow completion.
- **Gate unchanged:** M10.4 ACTIVE/BLOCKED; M10.5 NOT STARTED.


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



## M10.4 exact-HEAD CI regression and live-screen requirement — 2026-11-30

- Current `updated` branch HEAD at review: `edc47f3e9e95b030acea43db8bee087b2fad070f`.
- Exact-HEAD [GitHub Actions run #702](https://github.com/snchat78-svg/Vyom/actions/runs/45127503373) failed only one case-sensitive test assertion: expected `Notepad`, actual normalized target `notepad`; 546 tests passed, 1 failed, 4 warnings, 54 subtests passed. Python syntax, core/voice imports and dependency installation succeeded. The subsequent benchmark, EXE and artifact steps were skipped because pytest failed.
- The implementation still resolves the foreground target and closes only the observed live HWND; the test should compare the target name case-insensitively while retaining exact observed-window action assertions. Do not change action safety to fix this test.
- Prior exact-SHA run #680 remains the last recorded green baseline (536 passed, 47 subtests). Run #702 is newer and failed; do not call the current HEAD green.
- M10.4 is ACTIVE/BLOCKED pending fresh package-matched target-device preflight and reviewed manual acceptance evidence. M10.5 has not started.
- The user requested persistent screen awareness during explicit screen sharing and natural Hindi voice instructions on the current screen. Recorded this as the M10.6 planned extension in `docs/VYOM_CONTINUOUS_SCREEN_SESSION_SPEC.md`; no M10.6 implementation starts until M10.4 and M10.5 exit gates are met.
- Next single task: fix the case-only test expectation without relaxing HWND/UI grounding, then run exact-HEAD CI and update the canonical state again.


## M10.4 package-to-executable identity binding — exact-SHA CI passed (2026-12-01)

- Implementation SHA: `dc8af07c2c2f82eaf2d58bdb3821ecf62a36ed3a`; exact-SHA [run #704](https://github.com/snchat78-svg/Vyom/actions/runs/46573723337) completed SUCCESS.
- Full suite: 549 passed, 4 warnings, 54 subtests passed in 411.43s. M10.2 synthetic benchmark: 15/15 scenarios; M10.3 synthetic threshold gate: 22/22 checks. Syntax/import checks, clean build, EXE build/verification, CI-host preflight, package preparation and all uploads passed.
- M10.4 package now includes `package_manifest.json` with phase/schema, exact `GITHUB_SHA`, `GITHUB_RUN_ID`, EXE filename and SHA-256. The PowerShell preflight compares the manifest against the executable hash; a missing/mismatched manifest blocks the launch check, and manual evidence collection requires a verified manifest. The preflight JSON records source commit, run ID and expected/actual hashes.
- Added two focused regression tests to `tests/test_m10_4_windows_acceptance.py` for manifest enforcement and exact workflow metadata generation; both are included in the full passing suite. The package README and acceptance checklist now explain the manifest and exit codes.
- Downloaded package artifact [15452227159](https://github.com/snchat78-svg/Vyom/actions/runs/46573723337/artifacts/15452227159); inspected the nested package manifest and recomputed the packaged EXE SHA-256. Source SHA, workflow run ID and executable hash all match. Artifact expires 2026-12-31. This is package integrity metadata, not a signature or user-device acceptance.
- CI-host preflight artifact: 15452227171. EXE artifact: 15452152260. The CI host is not the user's PC.
- **Phase gate unchanged:** M10.4 ACTIVE/BLOCKED pending a fresh package-matched preflight on the supported target PC and complete reviewed manual evidence. Prior manual report remains 2 PASS / 7 FAIL, most notes blank. M10.5 NOT STARTED; M10.6 NOT STARTED.
- Next: download the run #704 target package, run its preflight on the actual supported Windows PC with `-RequirePackageManifest`, and return the generated JSON reports for review.



## M10.4 exact package handoff — exact-SHA CI run #705 passed (2026-12-01)

- Implementation SHA `959cd69d9a3f61557e2c4201b45690621c17d797`; [exact run #705](https://github.com/snchat78-svg/Vyom/actions/runs/46575050541) SUCCESS.
- Full suite: 549 passed, 4 warnings, 54 subtests in 187.28s. M10.2: 15/15 synthetic scenarios. M10.3: 22/22 synthetic checks. Syntax/import, clean build, EXE verification, CI-host preflight/smoke and artifact uploads passed.
- The manifest-missing exit code is now 3, distinct from exit code 2 for unsupported OS; exit code 1 covers host/file/manifest mismatch and launch failures. The acceptance README and checklist were updated.
- Target package artifact [15452492768](https://github.com/snchat78-svg/Vyom/actions/runs/46575050541/artifacts/15452492768), 51,415,566 bytes, expires 2026-12-31. Downloaded the nested package and verified its manifest source SHA/run ID; recomputed EXE SHA-256 `7d6a4607a29e392f975b9e300fca4585ed4fb9db9cf7a8284b99898be3dc2dc3` matches. This is not a digital signature or user-PC acceptance.
- **Gate unchanged:** M10.4 ACTIVE/BLOCKED pending target-device preflight and complete reviewed manual evidence. Earlier report remains 2 PASS / 7 FAIL with most notes blank. M10.5 and M10.6 remain NOT STARTED.
- Next: run the run #705 package on the actual supported Windows PC; return fresh preflight, diagnostic and manual-evidence JSON for review.



## M10.4 manual-evidence launch prerequisite — exact-SHA CI passed (2026-12-01)

- Implementation commit [`746e4edbf6fbafc504b7075f512748082765dd1d`](https://github.com/snchat78-svg/Vyom/commit/746e4edbf6fbafc504b7075f512748082765dd1d); final tested HEAD `e1021da8cec772c89ea5af10fc447632a84317db`.
- Exact-SHA [run #708](https://github.com/snchat78-svg/Vyom/actions/runs/46576603098) SUCCESS: 550 passed, 4 warnings, 54 subtests; M10.2 15/15 synthetic scenarios; M10.3 22/22 synthetic checks; syntax/import, clean build, EXE verification, CI-host smoke and uploads passed.
- The collector now requires the verified package manifest and successful harmless launch/clean-exit smoke before prompting. Omitted/failed smoke records all ten manual checks as `block`, sets `target_device_blocked_launch_smoke`, and returns a non-zero exit code. The focused regression is included in the full suite.
- Verified package artifact [15453665692](https://github.com/snchat78-svg/Vyom/actions/runs/46576603098/artifacts/15453665692). Nested manifest source SHA/run ID and recomputed EXE SHA-256 match. This is package binding, not a signature or device acceptance.
- **Gate unchanged:** M10.4 ACTIVE/BLOCKED pending fresh package-matched preflight and complete reviewed evidence on the actual target PC. Previous manual report remains 2 PASS / 7 FAIL with most notes blank. M10.5 and M10.6 remain NOT STARTED.
- Next: run the run #708 package on the supported Windows PC and return the preflight, diagnostic and manual-evidence JSON reports.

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

- Implementation: [468d3ae32c2ba1e02be94aa40c8ad5ff6de26864](https://github.com/snchat78-svg/Vyom/commit/468d3ae32c2ba1e02be94aa40c8ad5ff6de26864). The PowerShell smoke report no longer persists arbitrary stdout/stderr excerpts; it keeps status, exit code, goodbye-marker boolean and exception type only. Stderr is drained but not serialized.
- Focused static regression added in `tests/test_m10_4_windows_acceptance.py`; acceptance guide and target-package README updated.
- Exact-SHA [run #714](https://github.com/snchat78-svg/Vyom/actions/runs/46808641102) matched HEAD `d8e40dbbe203280156c9895c69d0d1c3c898dfd2`, but was still at the complete test-suite step when this checkpoint was written. No result or test count is claimed; run #713 was cancelled by a newer push before its test step completed.
- **M10.4 remains ACTIVE/BLOCKED** pending a fresh package-matched preflight and complete reviewed physical-device manual evidence. The existing reviewed manual report remains 2 PASS / 7 FAIL, most notes blank. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** run the new exact-HEAD package on the supported Windows PC after its CI workflow completes, then return the preflight, diagnostic and manual-evidence JSON reports.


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

- Starting from verified `updated` HEAD `7537a657a50fc01955bb65a8ebf5d75620591dbc`; exact-SHA Actions [run #737](https://github.com/snchat78-svg/Vyom/actions/runs/47262507001) passed **75 focused tests** and **588 complete-suite tests** (4 warnings, 24 / 54 subtests). Windows EXE verification, CI-host smoke, benchmark gates and target-package upload also passed.
- The diagnostic evidence sanitizer now additionally covers quoted JSON/config values and fields such as `sessionToken`, `oauth_token`, `private_key` and quoted authorization values. Added six focused examples; full-note redaction remains fail-closed.
- No runtime action, observer, network provider, audio path, paid API, or phase pointer was changed.
- CI's package is not target-PC acceptance. M10.4 remains ACTIVE / BLOCKED until the supported Windows PC supplies one fresh package-matched preflight plus the complete ten-item manual evidence set with useful non-sensitive notes. M10.5 and M10.6 remain NOT STARTED.
- To reduce repeat work, use one latest exact-SHA package and perform the diagnostic/preflight plus the manual checklist in a single coordinated device session; CI is checked from GitHub Actions and does not need a user-side rerun.
- **Next single action:** complete that one package-matched Windows acceptance session and provide the three JSON evidence reports for review.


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

## M10.4 — Redact short credential values from acceptance notes (2026-12-06)

- Live starting branch is `updated` at `b30968c4fe4a27de6a31b6dda433d4ced6b81f45`. Exact-SHA [Actions run #746](https://github.com/snchat78-svg/Vyom/actions/runs/47607829027) completed SUCCESS: focused M10.4 **86 passed, 4 warnings, 24 subtests**; full suite **599 passed, 4 warnings, 54 subtests**; M10.3 synthetic regression gate **22/22**. No job steps failed. The run produced the target-device package (artifact `15970800601`), `Vyom_EXE` (`15970676010`) and CI-only preflight (`15970586229`).
- Code review found that the keyed assignment branch in both credential-note sanitizers required four or more characters. Short non-empty values under keys such as `password`, `api_key`, `client_secret` or `refresh_token` could bypass that branch.
- Narrow correction: use a one-or-more non-empty value matcher for quoted and unquoted credential assignments in both Python and PowerShell; preserve separate bearer/API-provider token prefix checks and their existing length thresholds. Entire matched notes are still replaced; Python collector regressions verify that a `pass` status paired with a short credential note is converted to `not_run`.
- Added parameterized cases for one-, two- and three-character secrets and a Windows collector pattern contract. The work remains entirely inside M10.4 diagnostic privacy; it does not add or enable screen capture or change runtime actions.
- Focused/full exact-SHA CI for the new change is pending and must be matched to the new HEAD before claims are made. CI-host checks and artifacts are not target-PC evidence.
- M10.4 remains ACTIVE / BLOCKED until the latest exact package has a fresh package-matched preflight, diagnostic report and full ten-item target-device manual evidence with useful non-sensitive notes, all reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** use the newest successful exact-SHA target-device package for one complete Windows acceptance session and return its three matching JSON reports.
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



## M10.4 — Restore provenance validator import (2026-12-09)
- Live start: `updated` HEAD `1481e9cfd97dab6f0d40e51b767e2fdb5b8a4fd2`. Exact-SHA Actions [run #749](https://github.com/snchat78-svg/Vyom/actions/runs/47641328421) failed at focused tests: **64 passed, 3 failed, 4 warnings, 24 subtests passed**. All three failures were `NameError: re is not defined` in `_package_provenance`; complete suite and build stages were skipped.
- Root cause: M10.4 single-owner diagnostics cleanup removed the `re` import even though package-manifest validation still uses `re.fullmatch` for commit SHA, run ID and executable hash. This is a dependency regression, not a reason to weaken validation.
- Restore the standard-library import in `tools/diagnostic_runner.py`. No validation expression, safety gate, package trust claim, runtime action, observer, paid-provider setting or phase pointer changes.
- Exact-SHA CI for the correction remains pending; no new test count or artifact is claimed. Physical target-PC acceptance remains outstanding; old 2 PASS / 7 FAIL evidence remains unresolved. M10.4 ACTIVE/BLOCKED; M10.5/M10.6 NOT STARTED.
- Next single action: inspect the new exact-SHA Actions run and its focused/full test results.


## M10.4 — Reject duplicate package-manifest keys (2026-12-10)

- Starting `updated` HEAD: `6df88a338aa2b827a5af8e60d86afd0e3ff22622`. Exact-SHA Actions [run #750](https://github.com/snchat78-svg/Vyom/actions/runs/48224390995) succeeded: focused M10.4 **67 passed, 4 warnings, 24 subtests**; complete suite **580 passed, 4 warnings, 54 subtests**; M10.2 benchmark **15/15**; M10.3 threshold gate passed; EXE verification, CI-host smoke and package uploads passed. CI-host preflight is not target-device acceptance.
- Review found that Python JSON decoding silently accepts duplicate object keys and keeps the last value. An ambiguous adjacent package manifest could therefore be interpreted differently by another tool.
- Add an `object_pairs_hook` that rejects duplicate keys at every JSON object depth. The existing provenance handler reports the manifest as unavailable/invalid JSON; no metadata is trusted and no validation is weakened.
- Add a focused regression with a duplicate `schema_version` key and a valid executable hash to prove the manifest fails closed. No runtime action, screen observer, network behavior, paid-provider setting or phase pointer changes.
- Exact-SHA CI for this new work unit is pending. Physical Windows acceptance remains outstanding; old 2 PASS / 7 FAIL evidence is unresolved. M10.4 ACTIVE/BLOCKED; M10.5 and M10.6 NOT STARTED.
- **Next single action:** inspect the exact-SHA CI for this commit, then use its matching package for the single supported-Windows acceptance session.


## M10.4 — Treat duplicate manifest keys as invalid package metadata (2026-12-11)
- Starting `updated` HEAD: `0be27a42af68abcbd439ba171ea35bb04b8224e4`. Exact-SHA [Actions run #751](https://github.com/snchat78-svg/Vyom/actions/runs/48465821900) failed in focused M10.4: **67 passed, 1 failed, 4 warnings, 24 subtests**. Failure: duplicate-key `ValueError` escaped `_package_provenance`; subsequent full suite, benchmarks, EXE and uploads were skipped.
- Bounded fix: catch parser `ValueError` alongside malformed-JSON/IO decoding errors, preserving the `unavailable` fail-closed result and existing regression assertions. No safety validation was relaxed.
- New exact-SHA CI pending. Physical-device package-matched preflight and all ten manual checks remain outstanding; M10.4 ACTIVE/BLOCKED, M10.5/M10.6 NOT STARTED.


## M10.4 — Reject duplicate keys in the Windows PowerShell package collector (2026-12-18)

- Audit of the exact-SHA #752 package found a parser-consistency gap: Python diagnostics reject duplicate JSON object keys, but Windows PowerShell's `ConvertFrom-Json` can retain a duplicate property value. The manual acceptance collector could therefore mark a manifest verified even when Python diagnostics would reject the same package metadata.
- Added a bounded, string-aware JSON token scan to the existing PowerShell collector. It tracks property names separately for each object scope, decodes escaped property-name strings, and rejects a repeated key before `ConvertFrom-Json` is allowed to produce package identity fields. Case-sensitive JSON property names remain distinct.
- Added a focused static contract regression proving the duplicate-key guard runs before manifest conversion. This is a fail-closed M10.4 package-evidence consistency fix; no runtime action, screen observer, audio, network, or paid-provider behavior changed.
- Exact-SHA CI and Windows PowerShell 3 execution validation are pending. M10.4 remains ACTIVE/BLOCKED until a fresh package-matched preflight and all ten target-device manual checks are reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate this commit on its exact-SHA Windows Actions run, including the focused collector contract test, before using its package for the physical-device acceptance session.
