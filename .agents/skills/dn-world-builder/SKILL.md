---
name: dn-world-builder
description: Edit maps, buildings, vegetation, ODP positions, hitboxes, camera pan/zoom or regional expansion.
---

# dn-world-builder

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Inspect web/src/world/artwork.js and web/src/core/game.js. Use one map-coordinate space; transform pointer once and preserve map aspect ratio. Separate anchors, collision footprints, hit polygons, road geometry and fiber routing. Verify all existing houses and ODPs at multiple zooms. New regions must have actual customers, jobs, costs and progression. Never move houses onto roads or replace artwork with boxes.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
