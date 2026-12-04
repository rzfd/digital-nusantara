---
name: dn-traffic-engine
description: Fix cars, road masks, collision, routes, parking, occlusion, intersections or smooth motion.
---

# dn-traffic-engine

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Read KNOWN_ISSUES and ART_DIRECTION. Reproduce orange vehicle at office frontage. Mark actual asphalt boundaries in map coordinates; validate full oriented vehicle footprint and lane clearance, not only center point. Reject sidewalk, water, building overlap. Use continuous sampled paths, delta-time acceleration/braking, direction-specific sprites, consistent size, yielding and pause semantics. Separate technician parking/walking from cable routes. Inspect sequential frames at turns, office and max zoom; require footprint evidence before claiming fixed.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
