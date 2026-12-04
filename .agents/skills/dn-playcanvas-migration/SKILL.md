---
name: dn-playcanvas-migration
description: GATED future 3D browser-game asset, scene and performance pipeline.
---

# dn-playcanvas-migration

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
docs/TECH_STACK.md; docs/TASKS.json DN-008

## Execution procedure
1. STOP until explicit owner migration approval and reviewed plan. No install, dependency change or runtime implementation before gate.
2. After approval preserve baseline; build one vertical slice in TypeScript strict + PlayCanvas + React DOM + Vite; simulation remains independent.
3. Use official PlayCanvas skills for installed version. Inspect GLB axes/units/bounds/normals/materials/UVs/clips; calibrate ground pivot; build semantic root and visual/collider hierarchy; explicit lifecycle, scripts and animations.
4. Budget lights, shadows, textures, effects, LOD/instancing and draw calls; progressive load; WebGL2 compatibility and optional WebGPU only after testing. Shader overrides require version-specific review.
5. Inspect actual runtime and verify pixels against accepted reference; measure frame times and save compatibility; compare vertical slice before replacing default renderer.

## Acceptance gate
Explicit owner approval; side-by-side accepted slice; real measured performance and targeted QA; no other engine; no fake 3D claims.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
