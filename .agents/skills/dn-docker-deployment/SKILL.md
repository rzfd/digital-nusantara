---
name: dn-docker-deployment
description: Validate independent Docker services and deployment changes.
---

# dn-docker-deployment

Read AGENTS.md, docs/TECH_STACK.md, docs/HANDOFF.md and docs/MODEL_EXECUTION.md. Follow LOOP_PROTOCOL.md. This skill does not authorize dependency installation, migration or deployment.

## Inspect first
deploy/compose/; deploy/docker/; deploy/nginx/; scripts/check_deploy.py

## Execution procedure
1. Read DEPLOYMENT.md; identify affected service only.
2. Exactly one service per YAML and corresponding Dockerfile, separate project, non-root, no Docker socket, no privileged mode.
3. Keep loopback default and explicit Tailscale access. Never deploy production without owner approval; no unnecessary database or backend.
4. Run static guard and Compose config on actual host when available. Build/start only affected service and verify health/assets/logs or one-shot QA exit.
5. Record QA-080–083 as applicable. No unrelated gameplay replay or global Docker prune.

## Acceptance gate
Service isolation preserved; host validation evidenced or BLOCKED; no unrelated container restart.

Record changed files, actual test IDs/results, skipped scopes and evidence in docs/qa/TEST_RUNS.csv (if tests run) and HANDOFF.md. If required verification is unavailable, report BLOCKED, never DONE.
