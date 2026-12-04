---
name: dn-camera-input
description: Implement smooth camera pan/zoom, hit-testing, pointer and touch input.
---

# dn-camera-input

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/src/core/game.js; web/src/world/artwork.js; web/styles/game.css

## Execution procedure
1. Inspect cam, target, artPoint(), artScale, resize(), zoom() and current handlers.
2. Keep native art pixels, world coordinates, CSS viewport pixels and DPR backing pixels distinct. Invert actual rendered cam: worldX=(screenX-cam.x)/cam.z; worldY=(screenY-cam.y)/cam.z. Subtract canvas bounds first; apply artScale exactly once; do not use target during interpolation.
3. Preserve cursor-anchored zoom; clamp bounds; use time-based damping such as 1-exp(-k*dt) rather than fixed per-frame interpolation if modifying smoothing.
4. Separate click from drag using threshold; handle pointercancel; do not let HUD clicks activate buildings. Preserve keyboard/touch controls.
5. Test round trips at min/max zoom, after resize, during camera motion, and road vs house selection.

## Acceptance gate
No camera jumps, jitter, double scaling or wrong hit targets; pointer anchors remain stable; affected controls and overlays work.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
