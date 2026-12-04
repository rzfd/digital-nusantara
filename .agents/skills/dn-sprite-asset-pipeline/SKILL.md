---
name: dn-sprite-asset-pipeline
description: Create and integrate isometric sprites, props, terrain and generated assets.
---

# dn-sprite-asset-pipeline

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/assets/maps/; web/assets/vehicles/; web/src/world/artwork.js; scripts/build_standalone.py

## Execution procedure
1. Inspect approved kampung.webp at native size and zoom. Record perspective, light, ground contact, footprint, palette and scale.
2. Specify individual transparent assets or sprite sheet with consistent direction and dimensions. Use image generation only when available and asset scope is approved; never claim generated art if tool unavailable.
3. Inspect alpha edges, silhouettes, shadows, direction pairs and provenance. Preserve original assets unless replacement approved; avoid remote assets and embedded base64 in modular code.
4. Load sprites once, wait until ready, preserve aspect ratio, anchor at ground contact. Separate visible overhang from physical collision footprint; use matching depth/occlusion.
5. Update offline bundler for new asset paths and check HTTP and standalone load. Example: car image must not stretch independently in X/Y as it travels.

## Acceptance gate
Native and max-zoom browser captures; no missing images, box placeholders, halos, stretched vehicles or misaligned ground contact; report asset size and provenance.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
