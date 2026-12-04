---
name: dn-model-execution
description: Strict portable task execution for any model, including limited-context agents.
---

# dn-model-execution

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
AGENTS.md; docs/LOOP_PROTOCOL.md; docs/TASKS.json; docs/MODEL_EXECUTION.md

## Execution procedure
1. Read mandatory rules and task state; run next_task.py. Write concise plan: task ID, files, actual existing symbols, invariants, cases and acceptance.
2. Read source before patching. Verify APIs and signatures; never invent imports, tools, results or dependencies. Make smallest coherent patch.
3. Review actual diff, run affected tests, inspect visual output if changed, regenerate bundle as required.
4. Record actual results and self-review checklist; update task ledger, handoff and control JSON. No unnecessary repeat test or cosmetic task.
5. Quota/context: checkpoint and SWITCH_MODEL. Two unsuccessful corrections on same blocker: BLOCKED. No stack/asset redesign or rule rewrite to escape error.

## Acceptance gate
One bounded meaningful task; real diff and evidence; no fake PASS; durable checkpoint and stop status.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
