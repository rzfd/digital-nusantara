---
name: dn-game-browser-performance
description: Profile CPU/GPU, frame timing, asset loading and browser memory.
---

# dn-game-browser-performance

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/src/core/game.js; web/src/world/artwork.js; web/assets/; docs/QA.md

## Execution procedure
1. Record browser/device, GPU, viewport, DPR, zoom, workload, speed and run duration. Measure initial/cached loads separately.
2. Measure actual requestAnimationFrame intervals: median, p95/p99, dropped frames; 60 FPS budget 16.67ms and 120 FPS 8.33ms are targets, not measured facts.
3. Isolate JS update, drawing, DOM layout, decoding and GC with profiler where available. Optimize measured hotspot only.
4. Cache static art/paths/sprites; avoid per-frame DOM rebuild, allocations and unbounded caches; preserve visual quality and state.
5. Rerun same workload and compare measurements. Do not claim FPS from simulation ticks or switch engines to fix minor bottleneck.

## Acceptance gate
Comparable measured before/after, no visual/behavior regression; evidence and limitations.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
