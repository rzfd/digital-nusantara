---
name: dn-game-feel
description: Improve responsiveness, natural movement, animation, easing and gameplay feedback.
---

# dn-game-feel

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/src/core/game.js; web/src/world/artwork.js; web/styles/game.css

## Execution procedure
1. Observe the actual game and identify a specific delayed, stiff or misleading interaction.
2. Provide immediate acknowledgement, distinct pending progress and real completion. Do not speed simulation to fake responsiveness.
3. Use seconds-based movement, acceleration, deceleration and easing; preserve vehicle proportions. No gratuitous screen shake, bounce or glow in tycoon HUD.
4. Animation is visual only; no duplicate rewards or job completion triggered by drawing. Pause and speed must remain consistent with existing game clock.
5. Check sequential frames at turns/office, repeated action, pause/resume and reduced motion where applicable.

## Acceptance gate
Smooth direction changes, no stretching/teleporting; status is truthful; no duplicate actions; before/after motion evidence.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
