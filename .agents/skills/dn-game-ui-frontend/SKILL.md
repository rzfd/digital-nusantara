---
name: dn-game-ui-frontend
description: Build premium game UI/UX, contextual HUD, menus and responsive frontend.
---

# dn-game-ui-frontend

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
web/index.html; web/styles/game.css; web/src/core/game.js; web/src/systems/

## Execution procedure
1. Define player decision and minimum useful information; inspect actual DOM and action handlers.
2. Use existing native CSS tokens and contextual panels. World first, charcoal neutrals, warm natural scenery; no generic SaaS card grids, green wash, excessive gradients or neon.
3. Implement available, disabled-with-reason, pending, success, failure and empty states. Each control calls real state mutation; derive displayed metrics from simulation.
4. Use semantic controls, visible focus, readable contrast and no clipping. Do not add React, Tailwind, external font packages or shadcn to active baseline.
5. Capture affected desktop/mobile viewport and operate every changed button. Example: activation remains disabled until actual ODP configuration and prerequisites pass.

## Acceptance gate
No inert buttons, fake metrics, overflowing labels or blocked map interactions; actual screenshots and targeted interaction test.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
