---
name: dn-release-handoff
description: Review commits and hand over work across Codex, Claude, OpenCode or any model.
---

# dn-release-handoff

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Inspect branch/status/diff, preserve user work, use develop or feature branch. Run stack/skill guards and relevant checks. Rebuild standalone from canonical source, never edit generated HTML manually. Do not force-push, deploy or change stack. Update HANDOFF with changed files, evidence, failures, unresolved issues, branch/base and next exact task. Do not claim production readiness without evidence.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.

## Loop exit
Follow docs/LOOP_PROTOCOL.md. Persist task ledger status, retry count, checkpoint and actual evidence alongside HANDOFF. Emit the required control JSON. Stop on quota, blockers, exhausted attempts, empty queue or gated approvals rather than retrying blindly or starting another provider. Do not mark incomplete work DONE.

Record impact-based test scope, run ID, actual results and evidence in docs/qa/TEST_RUNS.csv and HANDOFF. Do not replay unrelated tests on model rotation; preserve historical runs.

## Docker deployment
Follow docs/DEPLOYMENT.md: one service per YAML and Dockerfile, independently invoked. Do not combine YAMLs, add needless services, mount Docker socket or deploy production automatically. Validate affected service only and record QA-080/081/082/083 as applicable. Report host/runtime checks blocked if Docker is unavailable.
