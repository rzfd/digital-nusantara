# Continuous multi-model development contract

The owner intends repeated development iterations with interchangeable Codex, Claude Code and OpenCode (DeepSeek/GLM/other models). Each invocation is a bounded iteration of the same project, not a new project or permission to rewrite. AGENTS.md and TECH_STACK.md take precedence. This protocol does not start an external runner.

## Durable state
- docs/TASKS.json is the authoritative task ledger for loop scheduling. ROADMAP describes product direction; HANDOFF records evidence, checkpoints and historical context. Do not infer task status from prose or chat memory.
- Stable task IDs; never delete completed entries or reset attempt counts during model switches. Add new scoped tasks only for the approved roadmap or explicit owner request. Do not invent work simply to keep a loop alive.
- Statuses: TODO, IN_PROGRESS, DONE, BLOCKED, GATED. DONE requires actual acceptance evidence; BLOCKED requires exact blocker; GATED requires explicit owner approval. No automatic transition from GATED.
- One writer per checkout/branch. Parallel agents need separate worktrees and nonoverlapping tasks, with one integration owner. Never overwrite dirty files or race a shared ledger; reconcile through normal Git review.

## Each invocation
1. Read AGENTS.md, this protocol, TASKS.json, TECH_STACK.md, HANDOFF.md and relevant skills. Inspect git status, branch, log and diff. Do not automatically pull over dirty work.
2. Run `python3 scripts/next_task.py`. Resume an existing IN_PROGRESS item if its checkpoint belongs to the current workstream and there is no other active writer; otherwise select highest-priority dependency-ready TODO. Do not reopen DONE unless concrete new regression evidence justifies a new linked task or documented reopening.
3. Mark chosen task IN_PROGRESS in TASKS.json before code edits; record checkpoint with branch, base SHA, remaining steps and any dirty work. Choose one bounded task per invocation by default; split large items into explicit subtasks with their own IDs/acceptance and dependency links before attempting implementation. Do not mark parent DONE until all required subtasks and parent acceptance pass.
4. Implement, run targeted impact-based checks (docs/QA_WORKFLOW.md), review diff, capture required visual evidence, rebuild generated HTML when applicable. Do not restart career or run unrelated suites merely because the agent changed. Append actual run results to docs/qa/TEST_RUNS.csv. Do not weaken tests or change stack to make checks pass.
5. Update task status/evidence and HANDOFF together. For DONE, record checks and code commit or artifact paths. If interrupted by quota/context, leave IN_PROGRESS and record concrete completed/remaining work; if no safe checkpoint is possible the next model must inspect actual Git diff first.
6. Commit only coherent reviewed changes on develop or feature branch. Do not auto-merge main, deploy, force-push, expose secrets or modify rules without approval. Return one control status and end this invocation; an external runner may start another invocation.

## Retry and stop rules
- A failed check needs a new diagnosis and a materially different corrective action; identical retries without changed evidence are prohibited. Maximum two unsuccessful corrective attempts per task for the same unresolved blocker, tracked across models in attempts and checkpoint. After the second unsuccessful attempt mark BLOCKED, preserve evidence and proceed only to independent ready work on a subsequent invocation.
- Environment failure (missing network/browser permission, unavailable dependency, missing owner decision) is BLOCKED immediately unless a safe documented alternative can satisfy the actual acceptance criterion. Do not turn a blocked test into PASS. Never retry a blocked item until its prerequisite/environment has demonstrably changed; record reason before resetting its retry counter.
- Provider rate limits or exhausted context are checkpoints, not product failures. Stop current invocation and allow external model rotation. Do not start another provider or install tools on your own.
- If no measurable progress is possible, stop rather than generating cosmetic changes, redundant docs or refactors. A clean no-op iteration must report why.
- If no TODO/IN_PROGRESS task is ready, stop with QUEUE_EMPTY or WAITING_FOR_DEPENDENCY. Do not continuously poll or create tasks just to avoid stopping.
- Changes to engine, stack, approved artwork direction, production deployment, credentials and other GATED work require explicit owner approval; never bypass by switching models.

## Machine-readable final handoff
End every iteration with a compact JSON object (in addition to useful human summary), with these keys:
```json
{"task_id":"DN-001","status":"IN_PROGRESS","control":"CONTINUE_NEXT_ITERATION","branch":"develop","commit":null,"tests":[],"blocker":null,"next_task_id":"DN-001"}
```
Allowed control values: CONTINUE_NEXT_ITERATION, SWITCH_MODEL, WAITING_FOR_DEPENDENCY, NEEDS_OWNER_APPROVAL, QUEUE_EMPTY, STOP_ERROR. Use null for missing task IDs/commit; do not invent SHA or test results. On task completion next_task_id may refer to the next ready item. The runner should only start another invocation when control permits it; on SWITCH_MODEL it may rotate provider if permitted by its own configuration. Stop on wait, approval, empty or error. A runner must enforce its own finite iteration/time/cost limit and one active writer. The repository does not include or configure an autonomous runner.

## Hermes ACP worker routing
Use the owner-approved priority and failover policy in HERMES_ORCHESTRATION.md and HERMES_WORKER_POLICY.json. One writer, safe cancellation and checkpoint before handoff, no reset of shared retry budget. The host orchestrator implements worker routing; this repository does not install or run it.
