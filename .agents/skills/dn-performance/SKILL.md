---
name: dn-performance
description: Profile or optimize rendering, simulation, memory, loading or FPS.
---

# dn-performance

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Measure baseline with device/browser/GPU, resolution, workload and duration; report FPS and frame-time p50/p95/p99. Separate clock from frame rendering, cap delta time, bound caches/histories, reuse sprites and minimize hot-loop allocations. Preserve visual quality and behavior. Recheck same workload; never claim 60/120 FPS without measurement.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
