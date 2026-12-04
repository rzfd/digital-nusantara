---
name: dn-browser-qa
description: Run smoke, regression, visual, motion, integration and save tests or review a claimed fix.
---

# dn-browser-qa

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Use scripts/verify.py and tests/README.md. Run static checks, rebuild/check bundle and affected tests in real HTTP origin where required. Capture before/after browser screenshots and sequential motion frames. Verify actual footprints and UI behavior, missing assets and JS errors. Separate PASS, FAIL, BLOCKED; seeded sandbox is not full career. Record exact command, environment and limitation.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
