---
name: dn-procedural-world
description: Design terrain dressing, new region layout and seeded procedural generation.
---

# dn-procedural-world

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/src/world/; web/assets/; web/src/core/game.js

## Execution procedure
1. Preserve approved kampung art, existing IDs and layout. New region generation requires approved task scope.
2. Specify road, water, parcel and vegetation masks before placement. Use stable seed and reject overlapping footprints.
3. Vary foliage scale/color within art guide; no repetitive identical grid or objects in asphalt/water.
4. Cache or bake static scenery; do not regenerate per frame. Store stable IDs/version only when required; preserve save compatibility.
5. Inspect multiple seeds and zoom levels, compare visual consistency and traversability.

## Acceptance gate
Same seed yields same layout; valid footprints; no road obstruction; no existing world redesign.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
