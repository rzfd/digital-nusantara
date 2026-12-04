---
name: dn-game-playtest
description: Use structured browser playtest, visual regression and focused QA.
---

# dn-game-playtest

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
tests/; docs/qa/; scripts/verify.py; deploy/compose/qa.yaml

## Execution procedure
1. Write exact expected vs actual behavior, changed files, dependent modules and test IDs.
2. Use focused deterministic fixture or sandbox; never restart career just for new feature. Preview existing scope with python scripts/verify.py --scope traffic --plan (choose relevant scope); add smaller test if suite too broad.
3. Capture actual browser before/after screenshots; sequential frames for motion; inspect console errors and missing assets.
4. Separate PASS/FAIL/BLOCKED/NOT RUN. Do not weaken assertions, invent evidence or retry without diagnosis.
5. Record task, agent, tested commit/diff, case ID, duration/evidence and skipped scopes in TEST_RUNS.csv and HANDOFF. Use on-demand QA container when available.

## Acceptance gate
Only impacted features tested; real evidence and honest gaps; no full replay unless broad impact/release justifies it.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
