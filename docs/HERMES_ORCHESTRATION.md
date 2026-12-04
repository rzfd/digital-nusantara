# Hermes ACP — owner-approved worker priority

Hermes is the orchestrator, not an additional simultaneous coding worker. Use one active writer. The project worker routing policy is [HERMES_WORKER_POLICY.json](HERMES_WORKER_POLICY.json). This JSON is a project contract, NOT an executable or native Hermes/plugin configuration. The host operator must bind the installed ACP adapters and verify the actual selected model and effort before use.

## Strict priority
1. OpenCode using DeepSeek — primary implementation worker for all ordinary ready tasks.
2. Claude Code using Claude Sonnet 5.5, effort explicitly high — first fallback.
3. Codex — final fallback, with the owner-configured Codex model.

Do not silently choose GLM/Qwen/Kimi or another model. Exact DeepSeek provider/model ID and Codex model/effort have not been specified by the owner; do not guess. Confirm the installed profile and active session. Claude model ID is claude-sonnet-5-5 for the direct Claude API; the installed harness may expose an alias. Set and verify high effort explicitly (do not assume the Claude Code default). If the requested model/effort cannot be verified, mark that worker unavailable and record why.

## Task execution and failover
- At the start of each new task select the highest-priority available worker. Within an interrupted task keep the same worker if it can safely resume; otherwise use the next available worker in the priority chain. Do not ping-pong between workers on ordinary test failures. Shared retry budget remains two unsuccessful corrections per blocker, across workers. If exhausted, mark task BLOCKED and let Hermes select independent ready work only.
- Before switching, stop/cancel the old ACP session and verify its subprocess is no longer writing. Preserve uncommitted changes; record Git status/diff, task checkpoint, tests and blocker. If the session ended before handoff, Hermes must inspect the actual worktree, not invent a checkpoint. If state cannot be reconciled safely, stop.
- Use quota/rate limit, provider unavailable, context exhaustion or verified worker startup failure as failover triggers. Record worker availability and reason. No silent model replacement inside a harness. Do not reset failed-correction counts when switching model.
- Every worker reads the same AGENTS.md, 31 skills (relevant subset), model execution playbook and task ledger. Use impact-based QA; no repeat career or unrelated tests. No additional reviewer session for every task by default; escalate review only if necessary and without concurrent writes.
- Hermes Kanban may mirror Git task IDs and status; docs/TASKS.json remains the canonical project ledger until a reviewed integration explicitly changes it. Do not allow two independent dispatchers to assign overlapping tasks. Stop when all workers unavailable, queue empty, blocked on dependency, owner approval required or batch/time/cost limit reached. No automatic merge to main or production deploy.
- Keep existing separate Docker YAMLs. No new Hermes container if host already runs Hermes. Credentials and provider config remain on host, never in Git.

## Host preflight (not performed by this commit)
Verify installed Hermes version, ACP integration/plugin version and permissions; review community plugin source and compatibility before installation. Check three authenticated harnesses, active model and high effort for Claude, cancellation and clean handoff, one-writer enforcement, quota failover and targeted QA. Do not claim live integration or automatic failover until tested. No runner or host config was installed by this commit.

References: https://github.com/chryzxc/hermes-worker-runtime ; https://platform.claude.com/docs/en/models/sonnet-5-5/overview ; https://platform.claude.com/docs/en/build-with-claude/effort
