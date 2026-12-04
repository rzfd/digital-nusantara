---
name: dn-audio-design
description: Implement optional game audio and ambient feedback only for approved scope.
---

# dn-audio-design

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/assets/; web/src/core/; web/styles/

## Execution procedure
1. Identify sound purpose: action accepted, pending, failed, completed or ambience. Keep subtle and avoid repeated alert spam.
2. Use native Web Audio or HTMLAudio; start after user gesture. Provide mute/volume and cap simultaneous playback.
3. Keep gameplay independent of audio availability; honor pause/settings; no autoplay or remote audio service.
4. Use licensed local assets and document provenance. Do not include copyrighted music without permission.
5. Test muted start, gesture activation, repeated events, pause and no-audio fallback.

## Acceptance gate
No autoplay errors or uncontrolled playback; mute works; game remains playable without audio.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
