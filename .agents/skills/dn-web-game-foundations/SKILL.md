---
name: dn-web-game-foundations
description: Implement browser game systems and architecture without stack drift.
---

# dn-web-game-foundations

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/src/core/game.js; web/src/systems/; web/index.html

## Execution procedure
1. Trace existing script order, state, tick, render, handlers and save before editing.
2. Specify feature as data → validation → mutation → feedback → persistence. Extend existing functions rather than creating a parallel store.
3. Use existing pay(), job(), after(), tick(dt) where compatible; verify actual signatures. A pending job charges once and completes once. Do not grant rewards in rendering.
4. Preserve pause, speed, localStorage IDs, classic-script order and standalone build. No new framework, engine, animation loop or runtime dependency.
5. Add a focused deterministic fixture; run affected checks only, then rebuild standalone.

## Acceptance gate
Real action changes state once; failure leaves state consistent; pause/speed work; related controls work; targeted case IDs and evidence recorded.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
