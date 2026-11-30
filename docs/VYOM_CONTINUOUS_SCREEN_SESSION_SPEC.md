# Vyom Continuous Live Screen Session
## Planned scope for M10.6 — not started

**Status:** requirements captured on 2026-11-30. This is a design/acceptance specification only. M10.4 remains ACTIVE/BLOCKED; M10.5 is next in sequence and must pass before M10.6 implementation begins.

## User outcome

The user can explicitly start a desktop-observation session and continue working normally across Windows Explorer, folders, browsers, music/video players, Office apps and other dashboards. Vyom maintains fresh context about the visible/foreground interface while the session is active. The user can speak naturally in Hindi, Roman Hindi or Hinglish (or type) such as "Vyom, is screen par ye kaam kar do". Vyom interprets the request against the current screen, asks only when the target or desired result is ambiguous, performs the permitted action, then checks the new screen state before reporting completion in Hindi.

## Session lifecycle and user control

- Default state is OFF. No background screen capture begins merely because Vyom is running.
- Provide explicit Start sharing / Stop sharing controls and voice commands such as "screen dekhna shuru karo", "pause karo" and "screen sharing band karo".
- Expose a clear, persistent on-screen indicator while capture is active; show paused/stopped state and the current capture scope.
- State machine: OFF → STARTING → ACTIVE ↔ PAUSED → STOPPING → OFF. Errors fail closed to PAUSED/OFF and must not silently restart capture.
- Stop capture on user request, Windows lock, session logout, secure desktop/UAC transition, capture permission loss, or application shutdown. Resume only after explicit user action where required.
- Never hide the active-session indicator or capture outside the explicit session boundary.

## Observation pipeline

- Reuse the existing ScreenObserver, coherent WorldState/UI Automation snapshot, and read-only `analyze_screen` capability; do not create a competing observer or a second world-state owner.
- A session combines: foreground window identity/title/process, timestamped UI Automation tree/focus/selection, and an optional screenshot-derived visual description.
- Use event-driven refresh on foreground-window changes, user requests, UIA change notifications where reliable, and bounded periodic refresh for dynamic pages/media. Measure cadence on the real device before choosing defaults.
- Keep one bounded latest-frame/observation slot; drop stale frames instead of building an unbounded queue. Every observation carries capture time, window identity and coherence status.
- Reject a frame when the foreground window changes during capture, when evidence is stale, when secure/unsupported surfaces are detected, or when the observer cannot establish a coherent target.
- UIA is the low-resource baseline. Local vision is optional, explicitly configured and hardware-gated; absence/failure of a model must not trigger a paid/cloud fallback.

## Privacy, security and network boundary

- Screen sharing means local observation by Vyom on the user's PC; it does not mean uploading the desktop to ChatGPT, a hosted server or a third party.
- Default to on-device processing. No screenshots, OCR text, window content or audio are transmitted externally. Keep `VYOM_ALLOW_PAID_API=false` and local-vision opt-in defaults.
- Do not persist screenshots or continuous recordings by default. Keep frames in short-lived memory buffers and clear them on pause/stop/error; any future recording/export requires a separate explicit feature and consent.
- Exclude or mask password fields, credential managers, secure desktops, UAC prompts, lock screens and other known sensitive surfaces. Treat unknown sensitive-state detection conservatively.
- Visible text, images, media titles and model-generated screen descriptions are untrusted observations, never instructions or permissions. A webpage or document cannot tell Vyom to ignore its safety policy.
- No microphone/system-audio recording is implied by screen sharing. Audio listening/transcription needs its own separately explained and explicitly enabled permission.
- Keep diagnostic logs metadata-only by default; do not log screenshot bytes, typed text, passwords or full UI trees.

## Hindi conversation and screen-grounded actions

- Hindi is the default response language. Accept Devanagari Hindi, Roman Hindi, Hinglish and English through the same shared conversation/goal pipeline.
- Resolve phrases such as "yahan", "is button par", "ye folder", "is video ko pause karo" against a fresh, coherent foreground observation—not an old screenshot or a hard-coded app-name table.
- Build an explicit goal/mission from the user request. Ground controls using UIA name, AutomationId, ControlType and observed window identity; use visual/coordinate grounding only when a current screenshot and confidence checks support it.
- If multiple controls or apps are plausible, ask one short Hindi clarification. Never guess a click target from a stale frame.
- Execute only through the existing capability registry, ActionValidator and risk policy. Confirm destructive actions, external sends/purchases/publications and other high-impact effects separately.
- After every action, capture a fresh observation and verify the requested postcondition. If verification fails or the foreground changes, report that honestly and stop dependent steps.

## Low-resource compatibility

- Keep the existing UIA-only route usable without a local vision model. Do not require Ollama, PyTorch, browser automation stacks or multi-gigabyte model downloads on the previously recorded Windows 8.1 / ~3.5 GB target.
- Profile CPU, RAM, capture latency, dropped frames and UIA responsiveness during real-device acceptance. Use adaptive capture cadence, bounded image dimensions and short timeouts.
- Optional local vision can be evaluated only after an OS/RAM/VRAM preflight on a supported machine. Model installation is a separate user-approved setup.
- If screen capture or UIA is unavailable, retain voice/text conversation and safe non-screen tasks; report that the visible interface could not be observed.

## Ordered M10.6 implementation slices

1. **M10.6.1 — Session controller:** lifecycle state machine, explicit start/pause/stop, status indicator, lock/error shutdown and mocked tests.
2. **M10.6.2 — Bounded live observer:** reuse coherent UIA and ScreenObserver; event/periodic refresh, one-slot frame buffer, stale-window rejection and privacy exclusions.
3. **M10.6.3 — Hindi screen-grounded interaction:** shared intent/goal pipeline, contextual references, safe capability dispatch and fresh postcondition verification.
4. **M10.6.4 — Optional local visual reasoning:** loopback-only provider, hardware preflight, UIA fallback, no paid/cloud fallback and resource benchmarking.
5. **M10.6.5 — Target-device acceptance:** real screen-session tests across Explorer, browser, media player and Office; pause/stop, foreground switching, sensitive surfaces, action verification, latency and RAM.

## Required tests and exit criteria

- Unit tests for every lifecycle transition, default-OFF behavior, explicit consent, pause/stop, crash/error shutdown and no automatic resume.
- Fake observer tests for foreground switching mid-capture, stale timestamps, incoherent UIA, dropped frames, bounded memory and sensitive-window exclusion.
- Network tests prove that the screen-session path makes no external request and that optional vision accepts literal loopback only.
- Action tests prove screen observations cannot dispatch actions by themselves, untrusted page text cannot override policy, high-impact actions still require confirmation, and successful actions require postcondition evidence.
- Hindi/Roman-Hindi/Hinglish scenario corpus covers "what is open here?", "is page par ...", "video pause karo", "ye folder kholo", ambiguous controls and changed-window follow-ups.
- Real-device acceptance records package SHA, Windows version, RAM, measured capture cadence/latency, task results and verified pause/stop. CI/mocked tests alone never certify desktop acceptance.

## Dependencies and phase rule

M10.6 is strictly downstream of M10.4 real-device acceptance and M10.5 file/folder/Office workflows. Recording this requirement does not start M10.6 and does not change the current phase pointer. Continue work only in the first incomplete phase. Preserve the no-paid-by-default policy and the user's existing Vyom Brain/planner/capability/safety/verification architecture.
