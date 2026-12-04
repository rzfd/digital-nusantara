---
name: dn-game-design-docs
description: Write actionable game design, economy, progression and level specifications.
---

# dn-game-design-docs

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
docs/GDD.md; docs/ROADMAP.md; docs/TASKS.json; docs/HANDOFF.md

## Execution procedure
1. Define player goal, input, feedback, cost, time, requirements, failure and reward.
2. Explain how feature improves fun or engineering learning and connects to existing loop; distinguish shipped from planned.
3. Specify edge cases, exact acceptance and one bounded task or subtasks. Preserve 17 career contracts and 12 B2B contracts.
4. For economy changes show example costs/revenue before and after; no duplicate rewards or free infrastructure.
5. Do not invent tasks to extend loop or reopen DONE without evidence.

## Acceptance gate
Spec is implementable without guessing; measurable acceptance; no inflated completion claims.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
