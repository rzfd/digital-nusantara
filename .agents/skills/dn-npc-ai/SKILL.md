---
name: dn-npc-ai
description: Implement NPCs, technician behavior, pathfinding, schedules and dialogue.
---

# dn-npc-ai

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/src/world/artwork.js; web/src/systems/life.js; web/src/core/game.js

## Execution procedure
1. Choose finite state machine first: idle → assigned → traveling → working → returning/idle. Define transition guards, failure exits and timers.
2. Use verified road graph for vehicles, foot paths for pedestrians; route only where legal. Cache routes by graph revision, not every frame; A* or Dijkstra only if justified.
3. Separate visual travel from authoritative job status and capacity. Do not teleport, create an unbounded agent queue, or use external LLM APIs.
4. For dialogue, reuse ticket system with personality, actual cause, clues, deadline, response and service/economic consequences.
5. Test deterministic seed, unavailable technician, blocked route, pause, correct/wrong response and recovery.

## Acceptance gate
Bounded states and queues; no orphan jobs; real consequences and legal routes; deterministic focused tests.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
