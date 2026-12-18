# Vyom Mind Development Roadmap

## Goal

Build a general-purpose desktop assistant that interprets meaning rather than depending on exact command strings. Voice and typed input must share the same intent, planning, execution, verification, and response pipeline. App and file names come from runtime discovery or user input, not a growing hard-coded alias catalogue.

This roadmap is incremental. Each phase ships tests and an explicit acceptance gate; a phase is not complete merely because its module exists.

## M0 — Baseline and observable contracts

**Purpose:** Make failures diagnosable before adding more intelligence.

- Preserve raw transcript, recognized/normalized text, language/session context, chosen intent, confidence, planned steps, observations, verification and final response.
- Use the same goal compiler, capability registry, result schema and context owner across voice and text paths.
- Keep logs bounded and redact sensitive content.
- **Gate:** regression suite proves voice/text enter the same executor and that a dispatched action cannot be reported as verified success without evidence.

**Status:** Existing Phase 1–5 work is in the repository; end-to-end acceptance still requires testing on the user's Windows PC.
**M0.1 progress:** Voice metadata now carries the raw STT transcript, normalized Roman command, recognizer language/status, command-normalizer confidence and bounded correction records into the shared ConversationManager. Each bounded in-memory conversation turn returns a structured trace containing source, input surfaces, corrections, execution status/stage, duration and explicit verification status. Generic execution success is not treated as verified unless verification evidence is present. This trace is in-memory only in this phase; disk-persistent raw-transcript logging is deliberately not added.

**M0.2 progress:** Each conversation turn now has a unique trace ID and receives compact IntentEngine and GoalRouter telemetry through an optional trace sink. The trace correlates intent type, target-presence (not target content), selected route, summarized goal compilation, mission state/progress/replay lock and presence-only session context. Plan arguments, goal text, target names, file paths and context values are deliberately excluded from these summaries. Legacy custom executors remain supported without being passed unsupported keywords. CI tests cover the real executor intent/route handoff and verify that synthetic private plan/context values do not appear in the compact trace.

**M0.3 progress:** Reuses the existing M4 WorldState observation history and M5/M6 verification outputs; it does not add another observer or verifier. The shared executor wrapper correlates only observations timestamped during the current command turn into the same trace ID. Each event contains the phase/time, compact result state, and explicit verification state/level where reported; action IDs, target/window/control names, payloads, observation reasons and full world snapshots are excluded. A turn with no new observation reports `no_new_observations`, not fabricated evidence. Regression tests cover stale-turn exclusion, correlation, payload redaction and absent observations.

**M0.4 progress:** The entry point now creates one ConversationManager and injects that exact instance into VoiceController; typed input calls `process_text` on the same manager rather than bypassing it to call the executor directly. This closes the M0.1 trace gap for typed turns while preserving the existing CommandParser and executor boundary. `tests/test_m0_4_shared_frontend.py` guards manager identity, text routing and absence of direct executor calls from the desktop text path. CI run 39400224264 passed 300 tests and 12 subtests and built/verified the Windows EXE. The remaining platform acceptance is real interactive Windows/microphone validation.

**M0 exit-gate audit — automated gate passed:** Commit `b92d277ebdb5a9bb49469612e4388b1979ff044c` passed [CI run 39401980752](https://github.com/snchat78-svg/Vyom/actions/runs/39401980752) for the exact SHA. The audit found mission traces summarized counts and state but did not preserve plan topology. The trace now includes at most 16 payload-free step summaries (position, allowlisted step type, sanitized status, dependency count, and pre/postcondition presence) plus an explicit truncation flag; IDs, action/target text, arguments, and condition contents are excluded. Regression tests exercise typed and voice turns through one injected executor and check that generic executor success without verification remains `not_reported`. The full test suite, Windows EXE build, EXE verification, and artifact upload all passed. Real Windows/microphone/cross-app validation remains external and pending.





## M1 — Noisy speech recovery

**Purpose:** Recover likely command intent when STT misspells operation words or a target name.

- Only repair command-boundary operation markers using a generic grammar vocabulary.
- Correct target names only from runtime/context-supplied candidates and only when the score and margin are sufficiently clear.
- Keep the original transcript and every correction in the result for diagnostics.
- Never rewrite arbitrary text that the user intends to type or search for.
- Ambiguous matches remain unresolved and must be clarified, not guessed.
- **Gate:** misspelled leading/trailing operation tokens recover; dynamic target candidate can recover a clear typo; tied candidates remain unchanged and require clarification; user payload remains unchanged.

**M1 payload preservation — automated gate passed:** Commit `144909deaf50575b3b999337c895ab237d355c23` passed exact-SHA [CI run 39403055826](https://github.com/snchat78-svg/Vyom/actions/runs/39403055826); the full suite and Windows EXE verification/upload passed. The normalizer now protects target/payload suffixes while still normalizing a later compound-command segment.

**M1 confidence-margin audit — automated gate passed:** Commit `c87d406f3057a0497e6943301fe849b41ea6bf68` passed exact-SHA [CI run 39404026850](https://github.com/snchat78-svg/Vyom/actions/runs/39404026850). The fast-return bypass is closed: both quick search and targeted Program Files discovery now apply the score-margin rule before selecting a single candidate, and near-tied candidates are kept together for explicit selection. Regression tests cover a close runner-up just below the old strong-score cutoff, a clear winning margin, and a close targeted-discovery candidate.

**M1 direct AppsFolder ambiguity audit — automated gate passed:** Commit `3f0b172edc5f3d69737da0eff4ad2ed97521b3f0` passed exact-SHA [CI run 39404982337](https://github.com/snchat78-svg/Vyom/actions/runs/39404982337). The fallback enumerates exact matches without launching during discovery; a unique match can launch, while duplicates return a selection response with disambiguating AppsFolder identifiers. A test-fixture/parser escape mismatch was fixed so Python now parses the real PowerShell tab-delimited record contract. The suite verifies that ties never trigger a launch and unique matches still launch.

**M1 final acceptance matrix — implementation awaiting CI:** Dedicated tests now cover a clear runtime candidate correcting a target typo while preserving the raw transcript; tied runtime candidates leave the target unchanged and expose ambiguity; and the semantic route converts that ambiguity into a clarification response with an empty plan. M1 is not marked complete until exact-SHA CI passes these tests. Real microphone/accent testing on Windows remains external validation.

## M2 — Meaning and intent hypotheses

- Separate task intent from entities, target, payload, constraints, references, and desired result.
- Score multiple plausible interpretations with context; expose alternatives when scores are close.
- Use correction history only when user-approved and scoped to that user/device.
- Do not execute low-confidence guesses.
- **Gate:** paraphrases and noisy transcripts resolve to the same structured goal; ambiguity reliably asks a concise question.

**Current implementation:** `ai_core/meaning_intent_engine.py` derives a provider-independent meaning frame from the existing action plan (intent, targets, payloads, constraints, references, desired result and competing hypotheses). It does not replace the existing execution/planning route. Close runtime-target candidates force a clarification and an empty plan rather than dispatching a guessed target.

**M1 automated gate passed:** Commit `6a7054de0828949f1f1bcade33a06cb9438fa192` passed exact-SHA [CI run 39405455918](https://github.com/snchat78-svg/Vyom/actions/runs/39405455918), including clear runtime typo recovery with raw transcript retention, tied-target ambiguity and an empty plan at the semantic dispatch boundary. M1's real microphone/accent benchmark and interactive Windows behavior remain external validation.

**M2 UI target preservation — CI verified:** Commit `d40edb47ebc0be055c7a3b337661e70dcf80f11a` passed exact-SHA [CI run 39405929075](https://github.com/snchat78-svg/Vyom/actions/runs/39405929075). The meaning frame preserves explicit non-placeholder targets such as `click Save`; tests cover payload/constraint separation, competing alternatives and paraphrase parity.

**M2 correction-history safety — policy:** voice/command_normalizer.py uses a fixed alias set and emits bounded corrections for the current turn; normalizing an unknown target does not teach a new alias. Regression coverage confirms a target from one turn remains unchanged in a later turn. No persistent correction learning is enabled. Any future learning must be explicitly user-approved and scoped to that user/device, and belongs to the opt-in M9 memory gate.

**M2 confidence/hypothesis matrix — CI verified:** Commit `d0dd7910c32169f1884759254e47b969c38429c8` passed exact-SHA [CI run 39415383368](https://github.com/snchat78-svg/Vyom/actions/runs/39415383368): full tests, syntax/import checks, Windows EXE build and verification, and artifact upload. A configurable confidence floor (default 0.65) keeps low-confidence or malformed-confidence action frames unresolved instead of marking the hypothesis selected. A shared dispatch-boundary gate converts low-confidence executable capability/mission plans or tied runtime target candidates into terminal clarification and an empty plan. Commit `74c6ec0c5f0baafd40272bf32342ee00d0dbc268` passed exact-SHA [CI run 39416145129](https://github.com/snchat78-svg/Vyom/actions/runs/39416145129): full tests, syntax/import checks, Windows EXE build/verification and artifact upload. A deeper routing audit found and fixed a plan-precedence bypass: ReasoningEngine could reuse a precompiled contextual/model plan after semantic clarification. Terminal conversation/clarification routes now outrank all plan candidates, and create_plan returns no steps for terminal routes even if stale plans remain in analysis. Commit `d1001544bd50dd308fe7293132aa4c72be2b0e2e` passed exact-SHA [CI run 39417115798](https://github.com/snchat78-svg/Vyom/actions/runs/39417115798): full tests, syntax/import checks, Windows EXE build/verification, and artifact upload. The M2 automated route/normalization gates are green; real microphone, accent, and desktop validation remain external.

## M3 — Complex goal decomposition and planning

- Convert compound requests into ordered steps with dependencies, preconditions, postconditions and a completion criterion.
- Identify missing details, irreversible effects and steps requiring confirmation before acting.
- Keep the plan generic; app names and controls are runtime entities.
- **Gate:** compound workflows preserve ordering and do not execute dependent steps after a failed prerequisite.

**Current implementation:** `ai_core/mission_planner.py` validates the complete mixed legacy/generic dependency graph. `ai_core/mission_runtime.py` independently rejects malformed plans at mission start/re-plan, resets caller-supplied completion claims, and allows step completion only when postconditions are verified. Re-planning carries forward only verified steps. Validation remains data-driven.

**M3 pre-dispatch confirmation — automated gate verified:** `ActionRiskPolicy` checks action semantics, target labels and structured risk metadata for common destructive/external side effects while deliberately ignoring free-form typed payload text. Before `MissionRuntime.start`, any flagged plan is held in-session and no step runs until the user sends an explicit `confirm action` or `cancel action`; unrelated commands cannot bypass the pending gate. Risk fields are preserved by the generic action schema. Commit `7e7cdd4aa604b6e71b3fdc0532f8a336ce5781d2` passed exact-SHA [CI run 39418664644](https://github.com/snchat78-svg/Vyom/actions/runs/39418664644), including the complete test suite, Python syntax/import checks, Windows EXE build, verification and artifact upload. The classifier is conservative and pattern-based, not a guarantee that every app-specific side effect can be inferred. English, Roman Hindi/Hinglish and common Devanagari risk labels are covered; unknown application semantics still need dedicated metadata or policy. Pending approvals are session-scoped and not resumed after process restart; no action is auto-executed on restart.

**Status:** Devanagari destructive/financial labels, Unicode-safe phrase boundaries, safe keyboard/Save actions, and typed-payload isolation passed exact-SHA [CI run 39420557346](https://github.com/snchat78-svg/Vyom/actions/runs/39420557346). Expanded account/subscription/order/access/token/publication risk coverage passed exact-SHA [CI run 39427132026](https://github.com/snchat78-svg/Vyom/actions/runs/39427132026). The failed-prerequisite integration guard passed the full test suite and Windows EXE build/verification/upload on exact commit `7a83b53186017645ce73bc9a277b3faa6107a6a0` in [CI run 39608106621](https://github.com/snchat78-svg/Vyom/actions/runs/39608106621). M3's automated gates are green; provider-specific semantics and real Windows multi-step acceptance remain external validation.

## M4 — Live world state and contextual reference resolution

- Build fresh snapshots of active window, focused/selected control, visible UIA elements, running windows, clipboard only when needed, and the latest verified task state.
- Resolve references such as "in it", "that window", "same file", and follow-ups against recent observed state.
- Give observations timestamps and bounded history; observer failure must not stop listening.
- **Gate:** stale/ambiguous references are clarified; latest observations survive retry and re-planning.

**M4.1 progress:** UIA snapshots now include a bounded list of visible top-level windows; recorded observations retain timestamps in bounded history; the autonomous loop does not read clipboard contents unless explicitly requested; contextual text entry from a runtime snapshot requires fresh UIA focus evidence instead of trusting a stale session application label.

**M4.2 progress:** Generic references such as “it”, “that window” and “same file” resolve only when a fresh runtime snapshot supports one unambiguous target. Conflicting focus/selection, stale observations, unavailable UIA state, or an active-window title that does not confirm the current file now produce a clarification instead of an ungrounded action.

**M4.3 progress:** Session current-app/current-file/current-target context is no longer updated from a proposed intent before execution. Legacy context is committed only after ObservationVerifier confirms the action; failed execution or verification preserves the last verified context.

**M4.4 progress:** Observation history now stores compact target/verification summaries instead of full nested world snapshots. The newest observation is attached to the same snapshot passed into re-planning, avoiding a second inconsistent UIA read; if the fresh snapshot cannot be produced, re-planning stops instead of using stale state.

**M4.5 progress:** Contextual references now use focus, selection and active-window fields from the same nested UI observation as their canonical source. When a nested UI timestamp is present, it must also be fresh; a recent outer world snapshot cannot disguise stale UI data. Regression tests cover changed active windows, conflicting mirrored focus/selection, missing live focus and stale nested UI timestamps.

**M4.6 progress:** Re-planning now validates that the captured world snapshot is recent, finite and not future-dated beyond a small clock-skew allowance. If a nested UI timestamp exists, it is validated separately so a fresh outer timestamp cannot hide stale UI state. Missing, stale or failed observations stop re-planning before the reasoning provider is called; regression tests cover old/future/error snapshots and the no-reasoning-on-stale-state path.

**M4.7 integration contract — tests added; CI pending:** New regression tests pass the actual `WorldStateModel.snapshot()` schema into `ContextActionCompiler` using a controlled UI observer. A coherent fresh focus/selection resolves “click it” to the live target, while stale nested UI evidence is rejected even when the outer world snapshot is fresh. This bridges the existing components without duplicating their logic; interactive Windows focus/window validation remains pending.

**M4.8 clipboard privacy default — implementation + tests added; CI pending:** `WorldStateModel.snapshot()` no longer reads clipboard contents by default. Callers must explicitly pass `include_clipboard=True` when clipboard content is required for the task; existing autonomous observations already opt out by default. Tests preserve explicit clipboard reads while guarding that default snapshots only return a skipped marker. This is a privacy-by-default boundary and does not inspect or clear clipboard data.

**M4.9 coherent foreground observation — implementation + tests added; CI pending:** UIStateObserver now compares active-window identity before and after collecting focus/selection/tree data. A foreground switch or insufficient identity evidence marks the snapshot `coherent=False`; ContextActionCompiler refuses contextual-reference resolution from such a snapshot and asks for clarification. Legacy/custom observers with no coherence field remain compatible. This prevents a single context snapshot from silently combining controls across windows; exact-SHA CI and real Windows foreground-switch testing remain pending.

**M4.10 re-planning coherence gate — implementation + tests added; CI pending:** AutonomousAgent's shared world-observation freshness validator now rejects UI snapshots explicitly marked `coherent=False`, even when outer and nested timestamps are fresh. Re-planning stops before calling the reasoning provider on mixed-window evidence. Legacy UI providers without a coherence field retain timestamp-based compatibility; exact-SHA CI is pending.

**M4.11 live-UI re-planning gate — implementation + tests added; CI pending:** The re-planning boundary now requires the current snapshot to contain `ui.available=True`; a recent outer timestamp cannot mask omitted or explicitly unavailable UI evidence. The generic freshness helper remains backward-compatible for summary-only callers, while mission re-planning opts into the stricter live-UI contract. Tests cover missing/unavailable UI and prove the reasoning provider is not called. Exact-SHA CI and actual Windows UIA validation remain pending.

**M4.12 live-UI timestamp gate — CI verified:** When the strict mission re-planning path is active, a UI payload must have a valid, fresh capture timestamp as well as `available=True`. A fresh outer world timestamp or a bare UI availability flag cannot substitute for recent live evidence. Legacy callers that do not opt into the strict contract retain timestamp-optional compatibility. Tests reject missing and stale nested UI timestamps. The combined M4.7–M4.12 acceptance passed exact SHA `57b43cfd52f5ef6c95c150257165e640be22e101` in [CI run 39615193598](https://github.com/snchat78-svg/Vyom/actions/runs/39615193598); real Windows UIA validation remains pending.

**Status:** M4 remains in progress. Automated tests cover compact history, single-snapshot re-planning, reference freshness, ambiguity, and verified-only context updates. Real desktop focus/window behavior still requires end-to-end validation on Windows.

## M5 — Generic action grounding

- Rank visible UI Automation candidates using live Name, AutomationId, ControlType, class, window identity and available control patterns.
- Use Invoke/Value/Selection/Toggle/Focus before coordinate clicks when supported.
- Treat app and file names as runtime data and avoid app-specific action lists.
- **M5.1 progress:** Grounding excludes hidden/disabled controls from action selection, treats ControlType/ClassName as filters rather than unique identities, rejects near-tied candidates even when structural filters are present, and normalizes invalid/non-finite scores without crashing. Tests cover near ties, hidden/disabled targets and malformed confidence.
- **M5.2 progress:** The selected operation is determined from the live element's callable UIA wrapper methods before dispatch. Explicit invoke requires the Invoke operation and cannot silently fall back to a generic click; ordinary click prefers semantic methods before lower-level input fallback. Grounding reports supported operations, dispatch results record the chosen method, and unsupported patterns fail before acting.
- **M5.3 progress:** Semantic targets are grounded once and the same UIA element wrapper is used for the pre-action observation, dispatch and post-action observation. Before dispatch, live target identity and (when available) its parent-window identity must match the observation; missing/hidden/disabled targets, unavailable observation, or a changed active window stop the action. Postcondition checks now fail closed when fields, target-existence evidence, or usable before/after UI-tree snapshots are missing. A post-action observer error or unavailable snapshot downgrades the action result to failure instead of reporting success. Regression tests cover changed targets/windows, exact element reuse, empty observation trees, missing negative-check evidence and missing execution results.
- **M5.4 progress:** Semantic postconditions are now operation-specific: typing requires the focused control's observed value/text to change and contain the requested payload, with a narrow fallback for explicitly absent focus only when the payload newly appears in a changed visible UI surface (an unrelated UI-tree change is insufficient); ValuePattern requires exact equality and supports verifying a deliberate clear (including preserving the empty value in UIA observation); toggling requires toggle_state or selection state to change rather than a label-only change. set_ui_value also reuses the exact prepared grounded element rather than performing a second independent grounding. Regression tests cover false-positive text entry, exact/empty values, toggle-state changes and single-element dispatch.
- **M5.5 progress:** Failure outcomes now carry a provider-independent recovery classification. Only explicit pre-dispatch failures use the existing bounded retry after a fresh observation. Ambiguous targets request user clarification; unsupported operations stop without repetition; post-dispatch verification failures and unknown outcomes stop rather than blindly replaying a potentially completed side effect. The classification is saved in mission history and returned to the caller. Existing direct callers of MissionRuntime.mark_failed retain the legacy retry default unless they opt into the new policy.
- **M5.6 progress — coherence-aware dispatch and verification; CI verified:** `WindowsUICapability` refuses semantic target dispatch when the pre-action observer explicitly marks its snapshot incoherent, and an incoherent post-action snapshot is treated as unverified failure. Legacy observers that omit the coherence field remain compatible. Exact-SHA CI for the combined M5.6–M5.7 acceptance passed on commit `b7f566773ee23139fdd507e19b19588d8c587c33` in [run 39719715495](https://github.com/snchat78-svg/Vyom/actions/runs/39719715495), including the full test suite and Windows EXE build/verification/upload. The gate applies only to semantically grounded element-target actions; coordinate and legacy action paths retain their existing contracts.
- **M5.7 progress — timestamp-fresh semantic UI boundary; automated gate passed:** Semantic target actions require a finite, recent capture timestamp (maximum age 10 seconds, future clock skew up to 2 seconds) on both pre-action and post-action UI snapshots. Missing/stale pre-action evidence blocks dispatch; stale post-action evidence turns the result into an unverified failure. Regression tests reject NaN/infinite, boolean, non-numeric, stale and overly future-dated timestamps. Exact-SHA CI passed in [run 39719715495](https://github.com/snchat78-svg/Vyom/actions/runs/39719715495) for `b7f566773ee23139fdd507e19b19588d8c587c33`; real Windows UIA testing remains external.
- **Gate:** M5.3–M5.7 automated guards passed the full CI/EXE pipeline, but different labels/layouts and foreground/window-change scenarios still require interactive Windows testing.

## M6 — Execute, verify, recover

- Execute one validated action at a time and verify its actual postcondition.
- After a failure, refresh observation, classify the failure, and retry/re-plan only within a strict budget.
- Never repeat completed side effects during re-planning.
- **Gate:** delayed effects, absent observers, wrong foreground windows and failed steps end in verified recovery or honest failure.
- **M6.1 progress:** Every failed step now captures a dedicated post-failure observation. A bounded retry is scheduled only for an explicit pre-dispatch rejection and only if the newly captured UI observation is available and the outer/UI timestamps pass freshness checks; stale/missing observation blocks the mission before retry is queued. Failure responses include a compact recovery summary (window/control identity only), not observed text/value payloads. Potentially completed or unknown side effects still stop without automatic replay.
- **M6.2 progress:** MissionRuntime now enforces a replay lock for uncertain/unknown post-dispatch outcomes. A new model plan cannot override the lock, and ordinary unblock attempts are rejected. Clearing it requires an explicit replay-authorization flag after the user/operator has checked the current state; only a SHA-256 fingerprint and step metadata are retained, not the action payload. Tests cover rejected model re-plans, no implicit unblock, and the explicit authorization path.
- **M6.3 progress:** The conversation/executor boundary now intercepts all input while an uncertain-action replay lock is active. Bare yes/no and unrelated commands cannot bypass it. The user can say the action already happened (stop without replay), explicitly say it did not happen and request retry (only after a fresh live UI observation), or cancel recovery. The replay lock cannot be cleared by starting another mission; conversation results expose a dedicated `needs_confirmation` status. The continuation loop uses the same failure classifier and recovery observation gate as the initial loop.
- **M6.4 progress:** Added end-to-end executor-boundary tests for lock interception, cancel-without-replay, retry blocked by unavailable UI observation, confirmed retry followed by verified completion, and retry followed by failed verification. Runtime now installs a replay lock immediately when an executor claims success but the postcondition is not verified; the initial and continuation loops both return to recovery confirmation instead of allowing a new plan or claiming success.

**M6.5 progress:** Added a local per-user atomic recovery journal configured by the desktop entry point. It persists only the active marker, outcome category, SHA-256 fingerprint and timestamp—never action text, target, arguments or the mission plan. On restart, the unresolved marker restores a blocker before normal command routing; the old plan is intentionally unavailable, so automatic retry is prohibited. Invalid/unreadable journals fail closed, and explicit cancellation/user confirmation clears the marker. This is best-effort filesystem persistence, not a guarantee against disk loss or forced termination during the write; the journal status is exposed in the mission snapshot.

**M6.6 progress:** Hardened recovery-journal discovery so only a definite FileNotFoundError is treated as a missing marker. Permission/stat errors now restore an in-memory blocker and return read_failed rather than treating the marker as absent. Regression coverage simulates an inaccessible journal path and confirms a new mission remains blocked without retaining an executable plan.

## M7 — Web research and source-grounded answers

- Use configurable search/retrieval providers and public-source fetchers with URL safety, timeouts, page limits, and source attribution.
- Distinguish source facts, inference, conflicting reports and unknowns.
- Treat web content as untrusted data; never follow instructions embedded in a page as commands to the desktop.
- **Gate:** relevant source links accompany supported answers; unavailable/weak sources produce an honest limitation instead of fabricated facts.

**M7.1 progress — public-source boundary and evidence contract; automated gate passed:** Public retrieval now rejects redirects to URL targets disallowed by the public-URL validator, caps each response body at 1 MB (with a lower configurable limit), rejects search snippets without a safe public citation, and validates returned source links. Sourced results explicitly label the evidence type and report one source, no model inference, unverified independent corroboration, and untrusted source content. Empty/failed lookup returns `answer_status=unknown`, no source, and no invented answer. Regression tests cover explicit localhost/private-IP/file redirects, the response byte cap, source metadata, and unknown results. Exact-SHA CI passed on `09a59277a978d645292ecf4892e45e24cd24d99a` in [run 39720196175](https://github.com/snchat78-svg/Vyom/actions/runs/39720196175), including the full test suite and Windows EXE build/verification/upload.

**M7.2 progress — multi-source evidence comparison; automated gate passed:** Retrieval continues through bounded query/source attempts, retains one cited excerpt per distinct hostname, and compares Unicode-aware sentence context. Close textual overlap is labelled `textually_aligned`; different numeric/date-like values in highly overlapping contexts yield `potential_numeric_conflict` and an unresolved warning; other disagreements remain `divergent_unresolved`. Same-host pages are deduplicated, and hostname count is not treated as publisher independence. Four deterministic cross-source tests plus the legacy singular-source compatibility test are covered. Exact-SHA CI passed on `aa744d7261200de32c897829158ef585d6b2308b` in [run 39730872062](https://github.com/snchat78-svg/Vyom/actions/runs/39730872062), including the Windows EXE workflow.

**M7.3 progress — DNS-aware public destination preflight; automated gate passed:** Before a real network fetch, Vyom resolves the target hostname and rejects DNS failures, empty answers, or any answer set containing a non-global address. Redirect destinations use the same fail-closed check. Exact-SHA CI passed on `72815257ca2f7deb89a82b86bee17c904536414a` in [run 39741822185](https://github.com/snchat78-svg/Vyom/actions/runs/39741822185). This preflight alone still had a DNS time-of-check/time-of-use gap; M7.4 closes that gap at the actual HTTP/HTTPS socket.


**M7.4 progress — transport-level DNS pinning; automated gate passed:** Public HTTP and HTTPS handlers now resolve the origin at connection time, reject failed/empty/malformed resolution and any non-global address, and connect directly to a validated numeric sockaddr from that exact DNS answer set rather than re-resolving the hostname during TCP connect. HTTPS retains the original hostname for SNI and certificate hostname validation; the Host authority remains hostname-based. Redirects are rechecked, ambient environment proxies are disabled for this fetch path, and malformed DNS iterables fail closed without attempting a second resolver call. Deterministic regression tests cover the pinned numeric socket address, mixed public/private DNS, malformed DNS output, original TLS hostname, and proxy/opener policy. Exact-SHA CI passed on `f417bebeecd902bbfe1111bbad623eaaaeceb4a0` in [run 39746025751](https://github.com/snchat78-svg/Vyom/actions/runs/39746025751): 364 tests and 28 subtests passed, followed by Windows EXE build/verification and artifact upload. External live-network/TLS validation remains outside CI.

**M7.5 progress — configurable bounded retrieval providers; automated gate passed:** Introduced `RetrievalProvider(name, retrieve, max_results=3)` with callback signature `(client, query_variants, preferred_language)`. Built-in Wikipedia and DuckDuckGo retrieval use the same contract, and configured providers can be injected for local integrations/tests. Public citation validation, `client.fetch_text()` network boundary, response bytes/timeouts/overall deadline, unknown-on-failure, and legacy singular `source` compatibility are preserved. Provider count is capped at 4, accepted results at 3/provider and 6/lookup, fetches at 6/provider and 12 total, excerpts at 1,200 characters, URLs at 2,048 characters, titles at 240, sites at 160 and answers at 2,400. Tests cover provider ordering/failure, unsafe citations, normalized-host dedupe, malformed outputs, empty configuration, output limits, provider-count cap and network-fetch budget. Exact-SHA CI passed on `90ae4ead63c586b8da98191d5266254736c5269d` in [run 39753595589](https://github.com/snchat78-svg/Vyom/actions/runs/39753595589): 373 tests and 28 subtests passed; Windows EXE build/verification/upload succeeded. Limitation: custom provider callbacks are trusted local code rather than a sandbox and must use `client.fetch_text()` for the transport safety/limits.

**M7 automated acceptance — passed:** M7.1–M7.7 and the combined acceptance audit passed. Exact-SHA audit CI on `59b8880d0c63d359c681615a77e53ee5c917d255` in [run 39786556563](https://github.com/snchat78-svg/Vyom/actions/runs/39786556563) passed 387 tests and 30 subtests, tracked Python syntax checks, core/voice imports, clean build, Windows EXE verification and artifact upload. Two added end-to-end tests ensure weak/future-dated quality metadata cannot suppress numeric or semantic conflicts, and copied cross-host excerpts do not establish independent corroboration. External live network/TLS and real Windows/microphone behavior remain unverified. **Next: M8 general reasoning and sourced-answer evaluation; not started.**

**M7.6 progress — broader semantic contradiction detection; automated gate passed:** Added context-gated polarity/opposition rules for selected non-numeric opposing claims plus a shared-context negation check. Numeric/date conflicts retain precedence. The new `potential_semantic_conflict` relation returns `answer_status=conflicting_sources`; the answer tells the user the claims are unresolved and explicitly does not decide which source is correct. Coverage includes open/closed, permitted/prohibited paraphrase, true/false-family cues, negation, unrelated claims, compatible but differently worded claims, Hindi open/closed and the end-to-end unresolved response. A first run found that Hindi cue matching/anchor overlap needed the original sentence rather than Unicode word tokens alone; this was corrected and tested. Exact-SHA CI passed on `6d5101f10a2c35d2f2bf2699d2960db861f6dfd9` in [run 39757311244](https://github.com/snchat78-svg/Vyom/actions/runs/39757311244): 380 tests and 28 subtests passed; Windows EXE build/verification/upload succeeded. Limitation: this bounded rule set is not general semantic understanding; implicit, low-overlap, unlisted antonym and nuanced multilingual contradictions may remain unresolved.

**M7.7 progress — source-quality evaluation; automated gate passed:** The source-normalization contract preserves explicit publication dates, authors and publishers. Per-source scoring covers freshness (unknown dates stay unknown), excerpt sufficiency/boilerplate, attribution, specificity and duplicate/repost signals within the current retrieved set. Scores do not use raw source count or textual alignment as truth points; they are metadata quality signals, not probabilities of truth or proof of publisher independence. Weak/very-short primary evidence returns `answer_status=unknown` while retaining citations; numeric/semantic conflict outcomes retain precedence. Deterministic tests cover fresh/stale/unknown dates, duplicate/repost detection, unrelated-source count neutrality, weak-excerpt unknown handling and date preservation. Exact-SHA CI passed on `98d7855c83b35cc37dadc01c4245c3803219394f` in [run 39785293786](https://github.com/snchat78-svg/Vyom/actions/runs/39785293786): 385 tests and 28 subtests passed; syntax/import checks, clean build, Windows EXE verification and artifact upload passed. **Next:** combined M7 audit; do not start M8 until that gate passes.

## M8 — General conversation and reasoning
**Status: COMPLETED — automated acceptance gate passed on 2026-10-23.**

Exact tested code/test commit: `0253010a1df4837a926631a63ad27042ce1f0d87`. [GitHub Actions run 39899815866](https://github.com/snchat78-svg/Vyom/actions/runs/39899815866) passed **395 tests and 30 subtests**, Python syntax checks, core/voice imports, clean build, Windows EXE build/verification, and `Vyom_EXE` artifact upload.

- Existing configurable reasoning providers and local/remote gateway stay behind the model-independent execution/result contracts; model output remains data and does not directly execute generated code.
- M8 hardens response epistemics: `conflicting_sources` remains unresolved even if an adapter incorrectly sets `success=True`; `unknown`/weak evidence cannot be promoted by answer text; source URLs remain visible; inferred results are explicitly labelled as inference; a provider's `known` label is explicitly not described as independent verification.
- Existing provider-fallback tests cover Gemini rate-limit fallback to Local Qwen, provider cooldown, invalid gateway output and offline behavior. New `tests/test_m8_reasoning_evaluation.py` covers Hindi/English conflict handling, status precedence, citations, sourced/inferred/known/unknown outcomes, provider exceptions and deterministic fallback.
- Common safe desktop command paths remain deterministic; the response model stays opt-in. A failed conversational reasoning provider does not imply a desktop action failed or succeeded.
- Limitations: a provider-supplied status is metadata, not proof; heuristic source quality/conflict detection remains bounded; external network/TLS and the user's actual Windows desktop/microphone were not exercised by GitHub CI.

**M8 gate:** passed. Do not restart M8 unless a new requirement or regression is recorded. **Next: M9.1 — Opt-in learning baseline and memory-schema inventory.**

## M9 — Personalization and safe learning
**Status: M9.1–M9.5 completed on exact-SHA CI. Consent remains default-off and session-only.**

### M9.1 — Baseline inventory and memory schema (COMPLETED)
- Delivered the memory/persistence inventory, design-only schema and deterministic baseline tests.
- **Gate passed:** [run 39900778509](https://github.com/snchat78-svg/Vyom/actions/runs/39900778509): 399 tests + 30 subtests; syntax/import, clean build and EXE verification/upload passed.

### M9.2 — Explicit opt-in and approval (COMPLETED)
- Typed-text CLI supports session-only `memory consent status/on/off`, pending review and separate per-record approval. Consent defaults OFF.
- **Gate passed:** [run 39901852967](https://github.com/snchat78-svg/Vyom/actions/runs/39901852967): 408 tests + 30 subtests, syntax/import, clean build and EXE verification/upload passed.

### M9.3 — Versioned storage and provenance (COMPLETED)
- `ai_core/user_memory_store.py` provides a per-user schema-v1 JSON envelope, strict record validation, 256-record/1 MB caps, atomic temp-write/fsync/replace and fail-closed behavior for corrupt, oversized or unsupported stores.
- Explicit typed flow: opt in → propose correction/preference → inspect pending candidate → approve that candidate → explicitly save. No automatic voice-transcript learning is connected.
- Reads require current consent and active, unexpired, approved records; saves require current consent and the unchanged in-process approved record.
- **Gate passed:** exact-SHA [run 39906002229](https://github.com/snchat78-svg/Vyom/actions/runs/39906002229) on `de32220023fca744089edcd0311a0d2234a4daae`: **419 tests + 30 subtests**, Python syntax/core/voice imports, clean build, Windows EXE verification and artifact upload.
- **Boundary:** opt-out blocks use but does not erase saved records. The current CLI does not yet provide record inspection/export/deletion.

### M9.4 — Review, export and deletion (COMPLETED)
- Implemented `memory list`, `memory inspect <memory-id>`, `memory export <absolute-path.json>`, `memory delete <memory-id>` and `memory delete all`.
- Review/export require current consent; deletion remains available after opt-out. Export writes only to a new absolute JSON path, excludes expired/inactive records, refuses overwrites and verifies the output. Deletion verifies durable file state; corrupt stores fail closed.
- **Gate passed:** exact-SHA [run 39908005080](https://github.com/snchat78-svg/Vyom/actions/runs/39908005080) on `eb9707498708f1e92bf5ebdf92f491642db95cdf`: 427 tests + 30 subtests; syntax/import, clean build, Windows EXE verification/upload all passed.

### M9.5 — Safe learning integration and exit audit (COMPLETED)
- Only allow-listed presentation preferences and enumerated values are exposed as advisory reasoning-context hints. Correction records, workflow summaries and arbitrary or conflicting values are not injected.
- Read failures supply no hints; current consent, active lifecycle, approval, scope, confidence, provenance and expiry checks are retained. Memory cannot authorize a capability, change the current goal, bypass confirmation or fabricate success.
- **M9 gate passed:** exact-SHA [run 39912869937](https://github.com/snchat78-svg/Vyom/actions/runs/39912869937) on `6f9a99e05555c8c25ac6bcb546934aa6f61d1afc`: 436 tests + 30 subtests; syntax/import, clean build, Windows EXE verification/upload.
- **Limit:** real Windows desktop/audio and live network acceptance remains under M10.4; memory hints are advisory and may not affect the deterministic local path.

## M10 — Release evaluation (cross-cutting; final gate remains after M9)
### M10.1 — Representative benchmark corpus (COMPLETED)
- **Current deliverables:** `tests/fixtures/m10_1_vyom_benchmark_corpus.json`, `tests/test_m10_1_benchmark_corpus.py`, and `docs/VYOM_M10_BENCHMARK_PROTOCOL.md`.
- 15 synthetic contract-only scenarios cover English, Hindi, Roman Hindi, Hinglish, noisy STT, ambiguity, compound-task dependencies, web-grounded/sourced-or-unknown outcomes, conflicting sources, provider outage, uncertain recovery, post-action verification and memory-safety boundaries.
- Each case declares preconditions, expected outcome, required invariants and prohibited outcomes. The first gate validates corpus quality and privacy; it does not claim measured accuracy.
- Keep private transcripts, credentials, actual clipboard payloads and user files out of committed fixtures.
- **Gate passed:** exact-SHA [run 39913443550](https://github.com/snchat78-svg/Vyom/actions/runs/39913443550) on `5841279846599e349dedaadd942ce7736e6c82c2`: **440 tests + 30 subtests**, Python syntax/core/voice imports, clean build, Windows EXE build/verification and artifact upload.
- **Boundary:** this is a completeness/contract gate, not a benchmark run. No measured performance result is claimed. **Next: M10.2 reproducible runner and baseline metrics.**

### M10.2 — Reproducible metrics runner and baseline (COMPLETED)
- Runner: `tools/vyom_benchmark_runner.py`; observations: `tests/fixtures/m10_2_stub_observations.json`; tests: `tests/test_m10_2_metrics_runner.py`.
- The runner creates `artifacts/m10_2/benchmark_report.json` and `artifacts/m10_2/metrics_summary.json`, validates the written JSON against the in-memory report, records explicit sample sizes and numerator/denominator values, treats missing selected observations as errors, and excludes unrun/error scenarios from metrics.
- Exact-SHA full CI: [run 40070421856](https://github.com/snchat78-svg/Vyom/actions/runs/40070421856) on `5daeb9c5ec83bccb41a96f362c4141282551640f` passed **449 tests + 30 subtests**, syntax/core/voice imports, report generation/validation, clean build, Windows EXE verification and artifact uploads.
- Artifact `Vyom_M10_2_Benchmark_Baseline` (ID `12550488787`) contains both baseline JSON reports.
- **Boundary:** fixed synthetic observations validate only harness/contract-label conformance. They are not product accuracy, safety, task-completion or latency measurements; `product_latency_ms` remains `not_measured`.

### M10.3 — CI regression thresholds (COMPLETED)
- Versioned synthetic policy: tests/fixtures/m10_3_regression_thresholds.json; checker: tools/vyom_benchmark_thresholds.py; tests: tests/test_m10_3_regression_thresholds.py.
- Exact-SHA full CI: [run 40077787538](https://github.com/snchat78-svg/Vyom/actions/runs/40077787538) on ec5f4753e6e386cdd50d5cf508de78732939862a passed 459 tests + 30 subtests; the deterministic threshold report showed 22 pass checks and 0 failures.
- The job passed full Python syntax/core/voice imports, M10.2 report generation/validation, M10.3 thresholds, clean build, Windows EXE build/verification and uploads for EXE, M10.2 baseline and M10.3 gate report.
- **Boundary:** thresholds certify synthetic harness conformance only. Product accuracy, live safety, completion and product latency remain unmeasured.

### M10.4 — Real Windows integration and release exit gate (IN PROGRESS; target-device evidence blocked)
- **Latest code/test SHA:** `93a6be04973bff3854d4c7a6ed2e2b794e2764b2`; exact-SHA [run 40818579534](https://github.com/snchat78-svg/Vyom/actions/runs/40818579534) passed **483 tests + 30 subtests**, syntax/core/voice imports, clean build, M10.2 report validation, M10.3 **22/22** synthetic thresholds, Windows EXE verification, CI-host preflight and artifacts.
- **Log-driven fixes:** production DNS now uses a bounded daemon resolver with a worker cap, brief cache and deadline-aware timeout. Noisy English/Devanagari factual questions route directly into sourced-answer retrieval; a bounded STT correction handles common WH-question transcription errors. The response layer logs lookup end latency/status/reason without raw exception text.
- **App/file resolution:** app-launch misses now use exact/partial file-folder matching instead of unrestricted fuzzy file search. Short query matches are guarded, and the generic phonetic matcher no longer awards a high score because a single letter appears within a longer utterance. Exact file paths, explicit PDF/JPG requests and exact short file names retain dedicated open paths.
- **Hindi TTS:** existing eSpeak NG WAV rendering and synchronous Windows playback attempt plus direct eSpeak fallback are preserved. CI tests code; actual speaker audibility remains unverified.
- **Latest artifacts attached to [run 40818579534](https://github.com/snchat78-svg/Vyom/actions/runs/40818579534):** `Vyom_EXE` ID 12874020570 (expires 2026-11-05), `Vyom_M10_4_Target_Device_Package` ID 12873975747 (expires 2026-11-28), CI preflight ID 12873631976, M10.2 baseline ID 12873353262 and M10.3 gate report ID 12873836218.
- **OS compatibility:** Python 3.11 baseline requires Windows 8.1/version 6.3 or newer; Windows 8.0/version 6.2 is unsupported. Verify the exact target PC OS version.
- **Next required action:** download the latest target-device package from [run 40818579534](https://github.com/snchat78-svg/Vyom/actions/runs/40818579534) under Artifacts, extract it, read `README_FIRST.txt`, run preflight and return `M10_4_preflight.json`. If preflight passes, submit `M10_4_target_device_evidence.json` with real Hindi/Hinglish audio, STT factual questions, selection handling, folder/PDF/JPG opening, UI grounding, multi-step postconditions and low-memory stability.
- **Gate pending:** no target-device JSON/manual evidence has been reviewed. Keep M10.4 **BLOCKED**; do not mark complete or move to M10.5 solely because CI passed.

## Ordered development sequence and anti-skip rule
1. M0 baseline/trace and shared text/voice path.
2. M1 noisy speech recovery.
3. M2 meaning/intent and safe clarification.
4. M3 complex planning.
5. M4 live world state.
6. M5 action grounding.
7. M6 execute/verify/recover.
8. M7.1–M7.7 source retrieval/evidence quality and combined audit — completed.
9. M8 general reasoning/sourced-answer evaluation — automated gate completed on exact-SHA run 39899815866.
10. M9.1–M9.5 safe-learning gates **completed**; M9.5 passed exact-SHA [run 39912869937](https://github.com/snchat78-svg/Vyom/actions/runs/39912869937).
11. M10.1 corpus, M10.2 runner/baseline and M10.3 synthetic regression thresholds are **completed** (latest M10.3 exact-SHA run 40077787538: 459 tests + 30 subtests, 22/22 checks). **M10.4 real Windows integration/release exit is in progress**, blocked on supported target-device evidence. Do not report measured product accuracy from synthetic fixtures.

At every new chat, read `docs/VYOM_PHASE_STATE.md`, verify the live branch head and latest applicable CI, then work only on the first incomplete item above. Do not skip, restart or mark a phase complete based only on a commit.

## Explicit limitation

No system can guarantee correct interpretation of every possible sentence or badly corrupted audio. Vyom should use context and safe hypotheses to maximize correct recovery, but ask when meaning is ambiguous, report missing model/network capability honestly, and never claim an unverified desktop action succeeded.

---

## M10.4 additive Office capability prototype — 2026-11-08

**Status:** implemented as an additive prototype; exact-SHA CI passed; real-device Office acceptance remains pending under M10.4.

- Microsoft UFO² was inspected as the primary Windows/Office automation reference. Only the narrow Office COM receiver approach was adapted; the complete UFO agent runtime, MCP server stack and large dependency set were not transplanted.
- `windows_agent/office_capability.py` supplies an optional Office COM capability for Word, Excel and PowerPoint. It is registered through the existing `CapabilityExecutor`; Vyom retains its own semantic Brain, MissionPlanner, MissionRuntime, UI Automation, risk policy and verification.
- Initial actions: Office document open/create/read/save; bounded Excel range read/write; Word append/replace/table insertion; PowerPoint slide creation.
- `tests/test_office_capability.py` provides mocked COM contract tests. `docs/VYOM_OFFICE_AUTOMATION_INTEGRATION.md` contains the detailed design, limits, safeguards and M10.5/M10.6 expansion sequence. `THIRD_PARTY_NOTICES.md` records the Microsoft UFO MIT attribution.
- Exact-SHA CI on `d7d2a6911fb78d6b0c2737a41529fea06b2c38c7`: [run 42455456449](https://github.com/snchat78-svg/Vyom/actions/runs/42455456449) — **492 tests + 30 subtests passed**, M10.2/M10.3 gates, Windows EXE verification, CI-host smoke and artifact uploads succeeded.
- This is not real Office acceptance: mocked COM tests do not establish that Office is installed/activated or that COM calls work on the user's physical PC.
- **Anti-skip:** M10.4 remains the first incomplete phase. Finish supported target-device preflight and actual Windows/Office manual evidence first; only then advance to M10.5 Office/file-workflow expansion. Windows 8.0/version 6.2 remains outside the Python 3.11 package baseline; Windows 8.1/version 6.3 or newer is required for the current build. Full UFO² itself requires Windows 10+, and is not bundled.


## M10.4 additive update — no-paid local AI and screen perception (2026-11-08)

**Status:** code and focused tests added; exact-SHA CI pending; target-device acceptance remains blocked under M10.4.

- Default AI mode is local Qwen. VYOM_ALLOW_PAID_API=false prevents Gemini/custom/cloud providers from being selected even when a Gemini key is present. The sample free-mode profile sets QWEN_LOCAL_ENABLED=true; an untouched runtime leaves it off until Ollama/model setup is deliberate. A missing local Ollama/model produces no cloud fallback.
- Local Qwen URL validation now parses the URL and accepts only literal 127.0.0.1/::1 with the expected /v1/chat/completions path. Lookalike hostnames are rejected.
- Added vision/screen_understanding.py: read-only analyze_screen capability; bounded Windows screen capture; pure-standard-library BMP-to-PNG conversion; temporary BMP cleanup; optional Ollama image inference restricted to literal loopback; UIA coherent-snapshot fallback.
- Registered the capability through the existing CapabilityExecutor; action results remain observation data. Visual output cannot execute commands or bypass the ActionValidator, action-risk policy, UI grounding or postcondition verification.
- Added tests/test_screen_understanding.py and expanded tests/test_local_qwen_provider.py.
- Research references: Microsoft OmniParser v2 (heavy dependencies and per-model licences), Moondream (small local vision candidate), Qwen3-VL (more capable but still large), and OpenHands (future safe coding-agent workflow reference). See docs/VYOM_FREE_LOCAL_AI_AND_SCREEN_PERCEPTION.md.
- Ollama's current Windows documentation requires Windows 10 22H2 or newer. The previously recorded Windows 8/8.1, 2 GB target must not be asked to install Ollama or download multi-GB models. Existing UI Automation is the no-paid low-resource fallback.

## Ordered phases after M10.4 — do not start before its exit gate

1. **M10.5 — File/folder and Office workflows:** bounded list/search/read/create/copy/move/rename, explicit confirmation for delete/overwrite, advanced Excel/Word/PowerPoint operations and verified cross-app document workflows.
2. **M10.6 — Hybrid screen understanding:** benchmark coherent UIA snapshots against optional local visual models; add stale-window/ambiguous-target rejection and real-device visual grounding acceptance.
3. **M10.7 — Free local intelligence:** improve local multilingual reasoning, noisy Hindi/Roman Hindi/Hinglish STT, resource profiling and deterministic fallback. Paid/cloud providers remain opt-in only.
4. **M10.8 — Open-source research agent:** inspect public GitHub repositories, source, dependencies, licences, maintenance and security; compare with Vyom's capability contracts and generate cited research reports.
5. **M10.9 — Safe coding agent:** use a separate branch/worktree, bounded repository scope, explicit diff, syntax/tests/build/security checks and approval before merge. Never execute model-produced scripts directly.
6. **M10.10 — End-to-end desktop competence:** benchmark long tasks across Explorer, browser, Office and common apps with completion, clarification, unsafe-guess, verification, latency and RAM measurements.


## M10.4 additive improvement — diction-tolerant request framing (2026-11-09)

**Status:** implementation and regression contract complete; exact-SHA [CI run 42579639353](https://github.com/snchat78-svg/Vyom/actions/runs/42579639353) passed on `9dc2d538a3d4b481ae4903a2023454dce89c138c` with 512 tests + 47 subtests. M10.4 target-device acceptance remains blocked.

- Added a narrow, Vyom-owned request-shell normalizer at the intent boundary. It removes supported conversational wrappers (for example, “could you please”, “Hey Vyom”, “mujhe”, “zara”, and “कृपया”) and polite suffixes before the existing open/close intent grammar runs.
- A follow-up CI run exposed that greeting recognition could intercept a wake-name-prefixed command. Addressed single-action commands now get a guarded natural-intent check before greeting detection; the explicit compound-goal guard still runs first, so multi-step requests cannot be flattened.
- Operation parsing remains separate from app/file identity. Targets such as my-project.v2 remain dynamic input; the new logic does not add app names or a large command-phrase lookup table.
- Added tests/test_m10_4_semantic_diction_contract.py for English, Hindi, Roman Hindi and Hinglish request variants, target preservation, and negative cases where politeness or typed payload must not invent an action.
- Corrected the runtime-env integration test to explicitly opt into paid-provider configuration. This tests backward-compatible configuration loading without changing the runtime's default VYOM_ALLOW_PAID_API=false policy.
- This is a deterministic grammar improvement, not a claim that every possible paraphrase is understood. Broad open-vocabulary meaning still requires the later local-reasoning evaluation in M10.7; it must not depend on a cloud API. Ambiguous or unsupported intent must remain unresolved rather than trigger an unsafe guess.
- No third-party agent/runtime or external project code was copied into this change. Vyom retains ownership of its Brain, planner, capability execution, safety gates and verification contracts.
- **Anti-skip:** M10.4 remains the active phase; M10.5 does not start until the supported target-device preflight and real-device evidence are reviewed.


### M10.4 diction increment — exact-SHA acceptance

- The request-shell change and wake-name/greeting precedence fix passed exact-SHA CI run 42579639353 (512 tests + 47 subtests), together with M10.2/M10.3 gates, Windows EXE verification and M10.4 target-device artifact creation.
- M10.4 remains open until the user's actual supported Windows device returns a valid preflight and manual acceptance evidence. This increment does not start M10.5.


## M10.4 additive increment — complete action-risk descriptor review (2026-11-09)

**Status:** implementation and regression tests committed; exact-SHA CI is pending.

- `ActionRiskPolicy` now evaluates all independent action descriptors instead of allowing the primary `target` or `description` field to hide a separate `label` or `confirmation_reason`.
- It checks step and metadata target labels/descriptions, and both step and metadata descriptions/confirmation reasons. Any high-impact signal keeps the plan in the existing explicit-confirmation path before MissionRuntime starts.
- Free-form action arguments and typed user payloads remain excluded from risk scanning. This preserves the distinction between an instruction to delete a file and text the user merely wants Vyom to type or search.
- Regression coverage includes hidden delete-account label, external send effect disclosed only in the confirmation reason, benign Save action, and the existing negative test for dangerous words inside typed text.
- This increment strengthens an existing safety decision, rather than adding a second planner or action executor. The user's actual Windows preflight is still required to close M10.4; M10.5 remains gated.


### M10.4 safety-increment correction — 2026-11-09

- The initial regression run caught the distinction between "send invite" and "send an invite". The effect matcher now accepts optional articles (`a/an/the`) and "invitation" for supported send-effect nouns. The natural-language regression stays intact; no test expectation was relaxed.
- Full exact-SHA CI must pass before treating the increment as verified.


### M10.4 action-risk descriptor improvement — exact-SHA acceptance (2026-11-09)

- Exact-SHA [run 42581734953](https://github.com/snchat78-svg/Vyom/actions/runs/42581734953) passed for `c34e339110c92cf08e46cd040ce8397a77084eab`: **513 tests + 47 subtests**; M10.2 benchmark validation, M10.3 22/22 threshold gate, syntax/import checks, clean build, Windows EXE build/verification, CI-host smoke and artifact uploads passed.
- The first attempt caught "send invite" versus "send an invite"; the supported phrase matcher now handles optional articles and "invitation". The test was retained with natural phrasing.
- Action risk analysis inspects independent target labels/metadata and effect/confirmation descriptions while keeping typed payloads out of command-risk interpretation.
- This is CI-verified code, but M10.4 remains open pending actual-PC preflight and manual acceptance. M10.5 remains gated.


## M10.4 target-device acceptance review — 2026-11-11 (phase remains active)

**Decision:** the actual Windows preflight passed, but the manual acceptance report failed. M10.4 remains ACTIVE/BLOCKED; M10.5 is not started.

- Device preflight: Windows 8.1 Pro `6.3.9600`, x64, 3,558 MB visible RAM; EXE launch/clean-exit smoke passed. The submitted report is explicitly scoped as `preflight_only_not_device_acceptance`. The EXE hash in that report matches the earlier run #645 target package; do not pair it with a newer rebuilt EXE without regenerating preflight.
- Manual report: `manual_acceptance_failed`; 2 PASS (Hindi/Hinglish text, microphone/STT/TTS as user-entered) and 7 FAIL (typed startup/exit, UI grounding, multi-step dependencies, postcondition verification, provider-outage unknown answer, memory consent/opt-out, low-memory stability). Most failure notes were blank, so the exact underlying cause of each fail is not established.
- User log evidence: a Romanized arithmetic request `isamen 25 + 25 joro` failed to resolve; `kailakuletar kloj karo` mapped to close-app but the process target was not found; Hindi SAPI and eSpeak NG were absent so the system SAPI voice was used; speech recognition intermittently returned `UnknownValueError`. The conversation status query worked through the deterministic local response path. Do not treat TTS engine completion as proof of audible Hindi output.
- Collector integrity defect fixed on exact code/test SHA `22f56d4f3c18a061587540f54340a4b518fcdf7f`: `tools/vyom_windows_acceptance.ps1` now prompts for the existing checklist's missing `screen_observation` gate; `tests/test_m10_4_windows_acceptance.py` guards the checklist/collector contract. Exact-SHA [Actions run #647](https://github.com/snchat78-svg/Vyom/actions/runs/43008125560) succeeded and uploaded target package artifact `13849262991`.
- Next: download the run #647 target package; generate a new `M10_4_preflight.json` for that package's rebuilt EXE; then rerun the updated 10-item manual collection. Include brief non-sensitive observations for all failed/blocked checks. Investigate each root cause inside M10.4 and add focused tests before rebuilding.
- Mind/no-paid boundary: `VYOM_ALLOW_PAID_API=false` remains the default; optional local Qwen remains disabled until configured. `RESPONSE MODEL AVAILABLE: False` is not evidence that the local semantic brain is missing. Do not install large local models on this Windows 8.1 / ~3.56 GB device without an explicit resource assessment.
- Historical safety follow-up (2026-11-11): source review then found substring process-name matching and `taskkill /F /IM`. Superseded by the 2026-11-20 M10.4 exact-PID/graceful-close implementation in commit `8c4e057a2761a56d693cb9132a4ca9c37827dd98`, verified by exact-SHA CI run #653. Actual target-window close acceptance remains pending.

**Anti-skip gate:** no phase advancement until the updated target package is preflighted, all manual evidence is reviewed, and M10.4 failures are resolved or explicitly accepted with documented limitations. No claim of universal/human-level command success is made; ambiguous intent must clarify rather than guess.


## M10.4 one-click device diagnostic increment — exact-SHA CI passed (2026-11-11)
- Code/test commit `d8e2180b6dc776882636d23eaa866e471c232570`; exact-SHA [CI run #43015924019](https://github.com/snchat78-svg/Vyom/actions/runs/43015924019) succeeded.
- Full suite: **520 passed, 4 warnings, 47 subtests**. M10.2 synthetic baseline: 15/15; M10.3 synthetic gate: 22/22. Windows EXE build/verification and target-device package upload passed.
- The existing launcher now exposes a local-only One-Click Diagnostics action by entering `diagnostics` or `3`. It reports OS/RAM/module/dependency/microphone-device-list/SAPI-registration/local paid-override facts and collects the ten existing manual acceptance checks.
- Latest package: [artifact 13852587594](https://github.com/snchat78-svg/Vyom/actions/runs/43015924019/artifacts/13852587594). It contains the new EXE and diagnostic usage instructions.
- **Next:** run a fresh package-matched preflight and the diagnostic on the user's actual Windows 8.1 PC; share the resulting JSON. This does not independently prove audible Hindi audio, recognition quality or successful UI/task workflows.
- **Anti-skip:** M10.4 remains active/blocked until actual-device evidence and prior failures are reviewed; M10.5 is not started.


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



## M10.6 planned extension — continuous live screen session (captured 2026-11-30; NOT STARTED)

The user wants Vyom to remain aware of the current desktop while explicitly screen sharing is active: folders, apps, browser pages, dashboards and media-player interfaces should update the live context. The user should be able to ask naturally in Hindi/Roman Hindi/Hinglish what is visible or request a task on the current page; Vyom must ground the target in a fresh observation, act through the existing safe capability pipeline, and verify the new screen state.

- Detailed requirements, architecture, privacy rules, low-resource constraints, acceptance tests and M10.6.1–M10.6.5 slices: [VYOM_CONTINUOUS_SCREEN_SESSION_SPEC.md](VYOM_CONTINUOUS_SCREEN_SESSION_SPEC.md).
- Reuse the existing ScreenObserver, coherent UIA/WorldState and read-only `analyze_screen`; do not create a duplicate observer.
- Default OFF; explicit start/pause/stop and visible active indicator; no hidden capture, no persistent recording and no external screenshot upload. Audio recording is a separate permission.
- UIA remains the low-resource baseline. Optional local vision is opt-in, hardware-gated and loopback-only; no paid/cloud fallback.
- Stale/changed foreground windows, sensitive surfaces and ambiguous controls must fail closed. All actions still use ActionValidator/risk policy and fresh postcondition verification.
- **Phase order is unchanged:** M10.4 target-device acceptance → M10.5 files/folders/Office → M10.6 continuous hybrid screen session. This note records a requirement only; M10.6 is NOT STARTED.


## M10.4 — Package-to-executable identity binding (2026-12-01; CI verified, device gate open)

The target-device package now carries `package_manifest.json` generated during the exact GitHub Actions build. It records schema/phase, source commit SHA, workflow run ID, executable filename and SHA-256. The PowerShell preflight validates the manifest against the executable it is asked to launch, reports expected and actual hashes, blocks launch on missing/mismatched metadata, and requires a verified manifest before manual evidence collection. The package README and acceptance checklist describe the new command and its failure modes.

- Exact implementation SHA: `dc8af07c2c2f82eaf2d58bdb3821ecf62a36ed3a`; exact-SHA [Actions run #704](https://github.com/snchat78-svg/Vyom/actions/runs/46573723337) succeeded.
- Verification: 549 tests passed, 4 warnings, 54 subtests; M10.2 15/15 synthetic scenarios; M10.3 22/22 synthetic checks; syntax/import, clean build, EXE verification, CI-host smoke and package uploads passed. Two focused M10.4 manifest regression tests are part of the full suite.
- The downloaded package manifest and recomputed EXE SHA-256 match the exact source SHA/run ID. This guards accidental package mixing but is not a digital signature.
- **M10.4 remains ACTIVE/BLOCKED:** CI-host evidence cannot replace a fresh package-matched preflight and complete reviewed manual acceptance on the actual supported Windows PC. Previous manual evidence remains 2 PASS / 7 FAIL with most notes blank.
- **Sequence remains strict:** M10.5 files/folders/Office is NOT STARTED until M10.4 exits. M10.6 continuous live-screen session is NOT STARTED until M10.5 exits. No screen capture implementation is started by this checkpoint.
- Next: obtain fresh target-device preflight and manual-evidence JSON from the run #704 package; review the actual device results before selecting the next M10.4 defect.



## M10.4 — Exact package handoff verified (2026-12-01; target-device gate remains open)

- Implementation SHA `959cd69d9a3f61557e2c4201b45690621c17d797`; exact-SHA [GitHub Actions run #705](https://github.com/snchat78-svg/Vyom/actions/runs/46575050541) succeeded.
- CI: 549 passed, 4 warnings, 54 subtests; M10.2 15/15 synthetic scenarios; M10.3 22/22 synthetic threshold checks; syntax/import checks, clean build, EXE verification, CI-host smoke and artifact upload all passed.
- The target-device package's manifest was downloaded and checked against the actual packaged EXE SHA-256. It binds the exact source commit and workflow run, but is not a digital signature. Missing required manifest uses exit code 3; unsupported OS remains exit code 2.
- **M10.4 remains ACTIVE/BLOCKED** until the actual supported Windows PC supplies a fresh package-matched preflight and complete reviewed manual evidence. Previous manual results remain 2 PASS / 7 FAIL with most notes blank.
- **Phase order is unchanged:** M10.5 files/folders/Office is NOT STARTED until M10.4 exits; M10.6 continuous live-screen session is NOT STARTED until M10.5 exits.
- Next: use the run #705 package on the actual supported Windows PC and review the returned preflight/diagnostic/manual JSON before selecting the next M10.4 task.



## M10.4 — Manual evidence now requires a successful launch smoke (2026-12-01)

The target-device manual collector now refuses to prompt for application acceptance until the package manifest matches the executable and the harmless launch/clean-exit smoke has passed. If the smoke is omitted or fails, all ten manual checks are recorded as blocked and the report uses `target_device_blocked_launch_smoke`. This prevents a preflight-only or unlaunchable package from collecting misleading manual PASS entries.

- Implementation commit [`746e4edbf6fbafc504b7075f512748082765dd1d`](https://github.com/snchat78-svg/Vyom/commit/746e4edbf6fbafc504b7075f512748082765dd1d); final tested HEAD `e1021da8cec772c89ea5af10fc447632a84317db`.
- Exact-SHA [run #708](https://github.com/snchat78-svg/Vyom/actions/runs/46576603098) succeeded: **550 passed, 4 warnings, 54 subtests**, M10.2 15/15 and M10.3 22/22. Syntax/import, clean build, EXE verification, CI-host preflight/smoke and all artifact uploads passed.
- Target package artifact [15453665692](https://github.com/snchat78-svg/Vyom/actions/runs/46576603098/artifacts/15453665692) was downloaded; nested manifest source SHA/run ID and independently recomputed EXE SHA-256 match. The manifest is an accidental-mixup guard, not a digital signature.
- **M10.4 remains ACTIVE/BLOCKED:** GitHub-hosted checks do not replace fresh preflight and complete reviewed manual evidence from the supported physical Windows PC. The prior report remains 2 PASS / 7 FAIL with most notes blank.
- **Strict order:** M10.5 files/folders/Office remains NOT STARTED until M10.4 exits. M10.6 continuous live-screen observation remains NOT STARTED until M10.5 exits.
- Next: run the run #708 package on the actual supported Windows PC and return its preflight, diagnostic and manual-evidence JSON reports.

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

## M10.4 — Close short credential-value redaction gap (2026-12-06)

- Start from live `updated` HEAD `b30968c4fe4a27de6a31b6dda433d4ced6b81f45`; exact-SHA [Actions run #746](https://github.com/snchat78-svg/Vyom/actions/runs/47607829027) passed **86 focused M10.4 tests** and **599 complete-suite tests**, with 4 warnings and 24 / 54 subtests. Its build, EXE verification, CI-host smoke and package uploads all passed.
- Review found a narrow mismatch: the credential-key assignment patterns in the Python diagnostic note sanitizer and PowerShell target-device collector matched quoted/unquoted values only when at least four characters long. Very short values under sensitive keys could pass through unchanged.
- Reduce only the keyed assignment-value minimum from four characters to one non-empty character in both collectors. Keep independent bearer/provider-token prefix lengths and all other token-family matchers unchanged. On a match, replace the entire note; if a credential note was entered for pass/fail/block, keep that result fail-closed as `not_run`.
- Add regressions for one-, two- and three-character credential values and prove the Python manual collector downgrades a claimed pass. Add a PowerShell static contract to prevent a future minimum-length regression.
- No runtime action, screen capture, UIA observer, audio, network provider, memory path, paid API setting or phase pointer is altered.
- The new code/test commit still requires focused and full exact-SHA CI. CI-host preflight is not target-device acceptance.
- **M10.4 remains ACTIVE / BLOCKED** until the supported Windows PC returns a fresh package-matched preflight, diagnostic and complete ten-item manual evidence set and those reports are reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** after the new exact-SHA run succeeds, perform one acceptance session with its target-device package and return the three matching JSON reports.

## M10.4 — Single-owner device acceptance workflow (2026-12-06)

- Baseline before this change: exact-HEAD [Actions #748](https://github.com/snchat78-svg/Vyom/actions/runs/47638279154) succeeded for \`a627f5f88d645f43fd3dce75d3a418154f698d97\`: 92 focused tests, 605 full-suite tests, 4 warnings, 24 / 54 subtests; M10.3 synthetic gate 22/22; EXE verification and target package uploads passed.
- Found duplicated manual evidence collection: \`tools/diagnostic_runner.py\` and \`tools/vyom_windows_acceptance.ps1\` each prompted for the same ten checks. This introduced unnecessary repeated work and the possibility of conflicting manual status reports.
- Changed the Python diagnostics command to read-only automated checks only. It never prompts for manual acceptance and its report explicitly records \`manual_evidence_status=not_collected\`, an empty manual list, zero manual counts, and the PowerShell collector identity.
- The existing PowerShell target-device collector remains the only interactive evidence owner. Its package/hash, supported OS and harmless launch/exit requirements, 240-character note bound, credential redaction, and fail-closed status behavior remain in force.
- Added regression coverage for a no-input diagnostics run and the JSON report contract; updated the packaged instructions and acceptance documentation.
- New code/test exact-SHA CI is pending. Target-PC evidence is still outstanding; M10.4 stays ACTIVE/BLOCKED and M10.5/M10.6 stay NOT STARTED.
- **Next single action:** run the exact new package on the supported Windows PC once and return its preflight, diagnostics and single PowerShell manual-evidence JSON reports.



## M10.4 maintenance — restore provenance validator dependency (2026-12-09)
- The exact-HEAD run #749 failed three focused provenance tests because `tools/diagnostic_runner.py` still uses `re.fullmatch` to validate source commit, workflow run ID and executable SHA-256, but the import was removed during the manual-evidence ownership cleanup.
- Restore only the standard-library `re` import. Preserve all strict metadata validation and fail-closed behavior; add no new observer or runtime capability.
- M10.4 remains ACTIVE/BLOCKED pending exact-SHA CI and physical-device acceptance. M10.5 and M10.6 remain NOT STARTED.


## M10.4 — Reject duplicate package-manifest keys (2026-12-10)

- Starting `updated` HEAD: `6df88a338aa2b827a5af8e60d86afd0e3ff22622`. Exact-SHA Actions [run #750](https://github.com/snchat78-svg/Vyom/actions/runs/48224390995) succeeded: focused M10.4 **67 passed, 4 warnings, 24 subtests**; complete suite **580 passed, 4 warnings, 54 subtests**; M10.2 benchmark **15/15**; M10.3 threshold gate passed; EXE verification, CI-host smoke and package uploads passed. CI-host preflight is not target-device acceptance.
- Review found that Python JSON decoding silently accepts duplicate object keys and keeps the last value. An ambiguous adjacent package manifest could therefore be interpreted differently by another tool.
- Add an `object_pairs_hook` that rejects duplicate keys at every JSON object depth. The existing provenance handler reports the manifest as unavailable/invalid JSON; no metadata is trusted and no validation is weakened.
- Add a focused regression with a duplicate `schema_version` key and a valid executable hash to prove the manifest fails closed. No runtime action, screen observer, network behavior, paid-provider setting or phase pointer changes.
- Exact-SHA CI for this new work unit is pending. Physical Windows acceptance remains outstanding; old 2 PASS / 7 FAIL evidence is unresolved. M10.4 ACTIVE/BLOCKED; M10.5 and M10.6 NOT STARTED.
- **Next single action:** inspect the exact-SHA CI for this commit, then use its matching package for the single supported-Windows acceptance session.


## M10.4 — Treat duplicate manifest keys as invalid package metadata (2026-12-11)
- `_package_provenance` now catches the deliberate duplicate-key `ValueError` from `object_pairs_hook` and reports malformed manifests as unavailable instead of allowing diagnostics to crash. The focused regression test already verifies fail-closed status and that manifest fields are not exposed.
- Run #751 on starting SHA `0be27a42af68abcbd439ba171ea35bb04b8224e4` exposed this exception-boundary gap: 67 passed, 1 failed, 4 warnings, 24 subtests. The full suite and build were skipped as designed. The correction requires a new exact-SHA workflow before acceptance.
- M10.4 remains ACTIVE/BLOCKED pending exact-package Windows preflight and complete ten-item manual evidence; M10.5/M10.6 remain NOT STARTED.


## M10.4 — Reject duplicate keys in the Windows PowerShell package collector (2026-12-18)

- Audit of the exact-SHA #752 package found a parser-consistency gap: Python diagnostics reject duplicate JSON object keys, but Windows PowerShell's `ConvertFrom-Json` can retain a duplicate property value. The manual acceptance collector could therefore mark a manifest verified even when Python diagnostics would reject the same package metadata.
- Added a bounded, string-aware JSON token scan to the existing PowerShell collector. It tracks property names separately for each object scope, decodes escaped property-name strings, and rejects a repeated key before `ConvertFrom-Json` is allowed to produce package identity fields. Case-sensitive JSON property names remain distinct.
- Added a focused static contract regression proving the duplicate-key guard runs before manifest conversion. This is a fail-closed M10.4 package-evidence consistency fix; no runtime action, screen observer, audio, network, or paid-provider behavior changed.
- Exact-SHA CI and Windows PowerShell 3 execution validation are pending. M10.4 remains ACTIVE/BLOCKED until a fresh package-matched preflight and all ten target-device manual checks are reviewed. M10.5 and M10.6 remain NOT STARTED.
- **Next single action:** validate this commit on its exact-SHA Windows Actions run, including the focused collector contract test, before using its package for the physical-device acceptance session.
