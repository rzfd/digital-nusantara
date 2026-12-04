# Strict execution playbook — all interchangeable models

Applies to Codex, Claude Code, OpenCode with DeepSeek, GLM, Qwen, Kimi, MiniMax and other providers. Same project contract for all models, not a provider-specific stack. Use plain English engineering instructions; game-facing text remains Indonesian.

## Before editing
1. Read AGENTS.md, TECH_STACK.md, LOOP_PROTOCOL.md, TASKS.json, HANDOFF.md, QA_WORKFLOW.md and this file. Inspect git status, branch, recent commits and diff. Preserve dirty user changes. Run python3 scripts/next_task.py. Obey stop states and one writer per checkout.
2. Load dn-project-lead, dn-model-execution and only relevant specialist skills. For gameplay use dn-web-game-foundations. Never load all skills at once or activate gated PlayCanvas. Read dn-browser-qa/dn-game-playtest for applicable browser changes and dn-release-handoff before exit.
3. Record this plan before edits (example, not permission to assume symbols):
```text
Task: DN-001
Problem: car footprint overlaps office sidewalk
Read: web/src/world/artwork.js, web/src/core/game.js
Existing symbols to verify: artRoads, lanePath, roadSample, artVan, drawTraffic, crewRoad
Change: road geometry and legal vehicle placement
Preserve: approved art bytes, career, B2B, saves, Docker, stack
Cases: QA-011 footprint, QA-013 motion, relevant QA-010 subset
Acceptance: whole vehicle on asphalt at turns and office, actual browser evidence
```
4. Read exact source and signatures before patching. No invented APIs, globals, imports, tool results or screenshots. Prefer minimal edits over full rewrites. Do not change generated standalone by hand.

## Source map
| Path | Current responsibilities and entry points to inspect |
|---|---|
| web/src/core/game.js | s/fresh(), pay(), job(), tick(dt), after(), save(), active(), frame loop, cam/target |
| web/src/world/artwork.js | artImage, artPoint(), artScale, artRoads, artRoute(), lanePath(), roadSample(), artVan(), drawTraffic(), crewRoad() |
| web/src/systems/expansion.js | career expansion, enterprise/DC/cloud |
| web/src/systems/workspace.js | engineering workspace, timed pipeline and incidents |
| web/src/systems/life.js | resident tickets and support queue |
| web/src/systems/business.js | B2B sites, contract configuration, capacity and health |
| web/index.html | classic script order and DOM |
| web/styles/game.css | native CSS |
| scripts/build_standalone.py | generated offline build |
| deploy/compose/ | independent service YAMLs |

Names are baseline observations, not fixed signatures. Re-read current code. One authoritative state, one simulation clock and one frame loop. Preserve existing state fields and identifiers.

## Concrete patterns
- Camera: convert CSS pointer to world via actual rendered cam, then art scale exactly once. DPR only scales backing pixels; never double-scale pointer. Round-trip at different zoom and resize.
- Traffic: travel along arc length with distance = speed × seconds, preserve sprite aspect; tangent selects direction. A loop needs a genuinely closed path. Check oriented physical footprint and clearance against actual asphalt polygons, not only center. Sample turns/office densely enough to detect crossing. Cable graph is not vehicle route.
- Economy: validate first, reserve cash/capacity once, queue pending job, finish once. Failed purchase leaves state unchanged. UI derives from real state. B2B shares upstream and compute capacity.
- NPC: explicit state transitions and bounded timers; no random teleport. Complaint has cause, clues, response and real consequence. No external LLM in game runtime.
- Art: approved map and visual direction are reference; do not replace with primitives or static screenshot UI. Inspect actual browser frames.
- Deployment: one YAML per service; QA on demand. No production auto-deploy, public bind, Docker socket or global prune.
- Performance: measure actual frame intervals before/after on same workload. Do not claim 60/120 FPS from simulation ticks.

## Impact-based test contract
List changed files, dependent modules, selected case IDs and skipped scopes. Use small deterministic fixture instead of playing career from zero. Run static checks and affected test only; explicit full suite only for release or justified broad changes. If combined suite is oversized, add and run focused test. Example: python3 scripts/verify.py --scope traffic --plan; actual run only for selected cases, with --record and task/agent. Rebuild standalone for runtime edits. Save/performance gaps need real evidence. No fake results, weakening tests or repeated unchanged retries. Two unsuccessful corrective attempts for same blocker across models → BLOCKED; environment unavailable → BLOCKED immediately. Provider quota/context → checkpoint and SWITCH_MODEL.

## Review before commit
Inspect git diff --stat and actual diff. Check each YES/NO/NOT APPLICABLE with evidence: scope bounded; stack unchanged; existing features preserved; no duplicate clocks/state/listeners; real interaction; visual verification if affected; targeted QA or BLOCKED; generated build consistent; Docker isolation; ledger and handoff. A NO on required acceptance means not DONE. Do not make cosmetic changes just to keep looping.

## Exit
Update TASKS.json, HANDOFF.md, and actual TEST_RUNS.csv rows when tests executed. Record exact commands/results and skipped scopes. Commit only coherent reviewed changes to develop/feature. Emit control JSON per LOOP_PROTOCOL.md with actual commit or null; stop at blocked/dependency/gated/empty queue. External runner owns rotation and iteration/time/cost caps.

For the existing 16 specialist skills, read the matching [subsystem implementation recipes](SUBSYSTEM_PLAYBOOK.md), including their failure cases and fixture selection. Do not load unrelated recipes or treat examples as new approved tasks.
