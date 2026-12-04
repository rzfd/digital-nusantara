---
name: dn-project-lead
description: Start or resume any Digital Nusantara task, plan scope and coordinate model handoff.
---

# dn-project-lead

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and relevant skills. Inspect git status, current branch, recent commits and diff. Identify affected systems, invariants and acceptance criteria. Choose the smallest coherent change; preserve prior work and never restart merely because context is missing. Run stack guard before edits and applicable checks afterward. Record exact evidence and next task.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.

## Loop iteration
Read docs/LOOP_PROTOCOL.md and docs/TASKS.json. Use python3 scripts/next_task.py before edits. Resume the current checkpoint or claim one ready task; never redo DONE work without concrete regression evidence. Respect retry budget, dependency gates, and one writer per checkout. Stop instead of inventing work.
