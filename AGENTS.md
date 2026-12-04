# AGENTS.md — Mandatory engineering contract
Applies to every file and every agent: Codex, Claude Code, OpenCode, DeepSeek, GLM and any replacement model. This repository's approved decisions, not an agent's preferences, are the source of truth.

## 0. Read before touching code
Read this file, docs/TECH_STACK.md, docs/GDD.md, docs/ART_DIRECTION.md, docs/QA.md, docs/KNOWN_ISSUES.md, docs/ROADMAP.md and docs/HANDOFF.md. Inspect git status, current branch, relevant implementation and tests. Do not assume a previous agent completed work just because it said so. Never overwrite uncommitted user work. If docs conflict with code, record the discrepancy and preserve working behavior; seek owner approval for changes in product/stack direction. User instructions may explicitly amend this contract; record approved changes in docs.

## 0a. Mandatory project skills
Read docs/SKILLS.md. Load dn-project-lead and dn-model-execution before implementation; read docs/MODEL_EXECUTION.md completely and the matching section(s) of docs/SUBSYSTEM_PLAYBOOK.md. Load dn-web-game-foundations for gameplay and only relevant subsystem skills. See docs/SKILL_SOURCES.md; upstream defaults never override locked stack. Load dn-browser-qa and dn-release-handoff before completion. Use canonical `.agents/skills/<id>/SKILL.md` regardless of provider; Claude adapters must point there. Run `python scripts/check_skills.py` and `python scripts/check_stack.py`. No external skill installation or rule changes without explicit approval.

## 0b. Continuous multi-model loop (mandatory)
The owner runs repeated agent iterations. Read docs/LOOP_PROTOCOL.md and docs/TASKS.json every invocation, and use python3 scripts/next_task.py. One bounded task per iteration; resume checkpoint instead of restarting. DONE is immutable without regression evidence; maximum two unsuccessful corrective attempts per unresolved blocker across all models, then BLOCKED. No endless retries, invented work, automatic stack migration or repeated redesign. Stop when queue is empty, waiting on dependencies, or requires owner approval. Record ledger, handoff and machine-readable control result before ending. The external runner controls model rotation, iteration/time/cost caps and concurrency.

## 1. Absolute stack lock
Active baseline: HTML5, CSS, vanilla JavaScript ES2022, Canvas 2D artwork renderer, SVG for engineering schematics, localStorage and JSON saves, Python static HTTP server. No runtime dependency. Node is permitted for syntax checks only. Python Playwright is the browser test runner.
Future 3D target is ONLY PlayCanvas + TypeScript + Vite + React (DOM HUD), with WebGL2 compatibility and optional WebGPU after testing. This is NOT the active runtime. Do not start this migration without explicit owner approval and a reviewed migration plan. No React/Vite migration, Three.js, Babylon.js, Unity, Godot, Phaser, alternate renderer, Tailwind, backend, Redis or database by default. Docker Compose is explicitly owner-approved for deployment only; no Kubernetes or other orchestrator without approval. Do not install new frameworks/plugins or change package manager/versions/lockfiles without recorded approval. See TECH_STACK for boundaries.

## 1a. Mandatory Docker isolation
Read docs/DEPLOYMENT.md. All VPS deployment uses Docker Compose v2. Each service has exactly one dedicated YAML under deploy/compose/ and its own Dockerfile under deploy/docker/. Never create a monolithic Compose YAML, root compose file, or umbrella config. Launch independently with docker compose -f <service-file>. Keep web-dev, web-prod and one-shot qa separate. No unnecessary services, privileged containers, Docker socket mounts, public bind by default, or automatic production deployment. Preserve local save origin. Run scripts/check_deploy.py and relevant host Compose config/runtime checks for deployment changes only. Record actual results in QA ledger. No stack migration authorized.

## 2. Preserve product and visual identity
- Browser first; Indonesian city builder and IT tycoon, not an admin dashboard or static UI demo.
- Preserve the approved artwork, map layout, existing camera/pan/zoom, houses, roads, ODP placements and game mechanics. Do not replace them with boxes, generic low-poly scenes, an unrelated redesign, AI-generated screenshot-as-game, or a giant dashboard.
- No green wash, neon overload, gratuitous gradients/glass/pills, excessive cards or unreadable HUD. World-first, neutral charcoal UI, warm natural earth colors, subtle status accents.
- Never alter map art just to hide a renderer bug. Correct coordinate transforms, road masks, hitboxes, collision and sprite layering.
- Preserve all 17 career contracts, 12 B2B contracts, career/sandbox, resident events, engineering systems, simulation time and save/import/export. Never silently remove, stub, disable or fake any existing behavior.
- Feature additions must connect to economy, capacity, staffing, customer behavior and progression when relevant. No buttons that pretend to operate; no mock screenshots presented as running code.

## 3. Engineering invariants
One authoritative state and one simulation clock. Use existing save schema/key until an explicit backward-compatible migration; validate imported state. Render from state; simulation must not depend on FPS. Keep frame rendering separate from jobs/time. No double intervals/listeners, unbounded histories, race conditions, negative cash caused by unaffordable purchases, duplicate rewards, phantom customers or free infrastructure. Use shared capacity/crew constraints and meaningful failure paths. All IT simulations remain fictional, defensive and offline; no actual banking/QRIS transactions or production commands. Do not include personal or real bank infrastructure data.

## 4. Git and scope discipline
Prefer develop or feature/<topic>; main is the stable baseline. Small coherent commits with descriptive messages. Never force-push, reset --hard, erase history, delete branches, auto-merge or deploy to production without explicit authorization. Do not rewrite the whole project or upgrade dependencies merely because a different model is working. Review diff for unrelated edits. Do not commit node_modules, .venv, tokens, save data, private IPs, generated screenshots or caches except explicitly approved visual references. Keep runtime under web/ and modular source canonical; rebuild web/standalone.html only through scripts/build_standalone.py. Do not put runtime files back in the root. Serve only web/.

## 5. Mandatory definition of done
1. Explain scope and invariants; implement actual behavior.
2. Use impact-based QA per docs/QA_WORKFLOW.md: run static checks and tests for changed features plus affected dependencies only. Use seeded fixtures when appropriate; never restart career or replay unrelated modules for each feature. Full regression only for release or justified broad impact. Test HTTP/standalone and real-origin saves only when relevant. Record actual test results in docs/qa/TEST_RUNS.csv and selected case IDs in HANDOFF. If environment blocks a check, report BLOCKED with exact error.
3. For every visual/motion change, capture real browser screenshots before/after and inspect them at 100% and maximum zoom, plus motion over time (recording or sequential frames). Confirm vehicle footprints stay on road, no sidewalk/building overlap, correct hit targets and HUD readability. Zero JS errors alone is not visual acceptance.
4. Measure FPS/frame times on documented real hardware; never claim 60/120 FPS from an unmeasured run. Document regressions and limitations. No "done", "production-ready", or percentage complete without evidence.
5. Update docs/HANDOFF.md with changed files, commands, results, failures, current branch/commit and next exact task. Do not copy assumptions into facts. Owner approval required for changes to the approved visual or stack.

## 6. Model switching
All models execute the same contract; no model-specific reinterpretation. Follow the explicit plan, source-symbol verification, self-review and evidence gates in docs/MODEL_EXECUTION.md. Never invent APIs or use a full rewrite to solve a narrow task. Read the current handoff and git diff before resuming. Never restart or re-architect solely because prior context is absent. State what is proven, what is blocked and what remains. If context is limited, work on one coherent task and preserve existing state. Do not pretend to have run tools or tests.

## 7. Hermes ACP worker order
The owner selects Hermes as orchestrator and strict worker priority: OpenCode/DeepSeek → Claude Code/Sonnet 5.5 (high) → Codex. Read docs/HERMES_ORCHESTRATION.md and docs/HERMES_WORKER_POLICY.json. Do not silently substitute other models, run overlapping writers, reset retry counters or treat the project policy as native host configuration. Preserve all existing stack, QA and deployment rules.
