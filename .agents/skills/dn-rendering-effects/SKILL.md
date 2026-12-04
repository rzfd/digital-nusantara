---
name: dn-rendering-effects
description: Improve Canvas rendering, lighting, shadows, water, and effects; actual shaders gated.
---

# dn-rendering-effects

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/src/world/artwork.js; web/src/core/game.js; web/assets/

## Execution procedure
1. Inspect existing draw order and isolate rendering problem before coding.
2. Use consistent light, local color grading, subtle shadows and cached static layers. No global green filter or unrelated postprocessing.
3. Use canvas save()/restore() for local effects; preserve transforms and alpha. Do not decode assets per frame.
4. Keep visual effects separate from hitboxes and simulation. Profile representative scene if performance affected.
5. Actual WebGL shaders or engine changes are forbidden in active Canvas baseline; route future approved work to dn-playcanvas-migration.

## Acceptance gate
Native/zoom captures, no artifacts or changed collision coordinates; comparable measured cost if claimed.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
