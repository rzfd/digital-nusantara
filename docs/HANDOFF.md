# Current handoff — append on every completed work session
Date: 2026-12-04. Baseline: Street Life v0.7.2. Import preserves 14 runtime files/assets from the original ZIP by Git blob SHA. Historical README retained as BASELINE.md; new project documentation and initial portable smoke gate added. Active tech stack is frozen; future PlayCanvas migration gated. Repository public at import.

Verified during import: runtime blob hashes match original ZIP; node --check passed on all original JS. Browser HTTP test blocked by environment policy. New regression gate not executed during import. Historical Chromium results in BASELINE.md are not fresh results.

Next exact task: reproduce the orange vehicle on sidewalk in front of office; define actual road mask and vehicle footprint, implement lane clearance and test routes visually and geometrically. Do not replace map or switch engine. Run full baseline regression and save-origin tests in local/VPS environment before declaring fixed.

## Repository and skills cleanup — 2026-12-04
Base c48e1f4042f51ea47bd3bbb1469ef7948d04e26c. Structural commit f5560ba7f6b61b50ea46554a3f9ce86fd2b0ddd5. Runtime moved to web/, 16 canonical skills plus Claude discovery adapters; no gameplay logic, map geometry, asset bytes or engine migration. Index and artwork references updated; embedded sprites externalized to existing four PNGs. Offline build regenerated. Tests and deployment paths updated; use --directory web.
Evidence: locally transformed index, artwork and standalone hashes match uploaded Git blobs; six JS syntax checks pass; four sprite byte matches verified; system Chromium standalone startup, map and four sprite loads plus click target initialization passed without page errors. HTTP ERR_BLOCKED_BY_ADMINISTRATOR; full career, road footprint, origin persistence, FPS, agent discovery and new complete runner not verified. 
Next: P0 actual road mask/office vehicle overlap; load dn-traffic-engine, dn-world-builder and dn-browser-qa. Reorganization is not a gameplay bug fix.

## Continuous multi-model workflow
The owner clarified that agents will run in a repeated loop. Added LOOP_PROTOCOL.md, TASKS.json and read-only next_task.py; task statuses now come from the ledger, not this prose. Existing P0 road mask task remains TODO as DN-001. No gameplay code or stack changed. The actual provider rotation/runner is external and has not been configured or tested here. Use bounded iterations, checkpoints, two-attempt retry budget and explicit stop states.

## Impact-based testing — owner decision 2026-12-04
New features/fixes require only affected tests and dependent checks, not career restart/full replay per iteration. Added QA_WORKFLOW.md, 20 initial case IDs, append-only CSV result ledger and targeted verify.py flags. No gameplay changes; no current gameplay results invented. Full release matrix remains reserved for release/justified broad risk. Actual browser suite not rerun for this QA-policy change.

## Dockerization — owner decision 2026-12-04
Added independent deploy/compose/web-dev.yaml, web-prod.yaml and qa.yaml, one service per file and matching Dockerfiles, Nginx config, .dockerignore, sample environment variables and deployment layout guard. No gameplay logic or game engine changed. Docker Compose is now explicitly authorized for deployment; no real database/backend. Default loopback, explicit Tailscale option, QA one-shot and isolated. Added QA-080/081/082/083 to test catalog. Docker CLI/daemon unavailable in current environment; actual Compose config, image pull/build, service health and QA execution NOT RUN/BLOCKED until VPS validation. Do not restart unrelated services or deploy main automatically. Next gameplay task remains DN-001.

## Browser game skill expansion — 2026-12-04
Added 15 original browser-game skills and matching Claude adapters (31 canonical skills total), MODEL_EXECUTION.md with source map, concrete patterns, plan/review/checkpoint gates and SKILL_SOURCES.md with upstream reference mapping. No external plugin installed, no engine migration, no gameplay change. PlayCanvas remains GATED DN-008. Skill catalog and validator updated; actual discovery by each client and Python guard execution remain unverified. Next gameplay task DN-001; load relevant traffic, camera, world, game feel and QA skills, not entire catalog. No full gameplay regression for documentation-only change.

## Detailed subsystem recipes
Added SUBSYSTEM_PLAYBOOK.md for the original 16 skills: concrete state transitions, validation/failure cases, example fixtures and selective QA for networking, B2B, economy, resident life, datacenter, DevOps/SRE, cloud/security, save, visuals and handoff. Required relevant section via AGENTS.md and MODEL_EXECUTION.md. Docs-only, no game/runtime tests required; skill discovery and Python validator execution still unverified.

## Hermes worker priority — owner decision
OpenCode/DeepSeek first, Claude Code/Sonnet 5.5 high second, Codex third. Added HERMES_ORCHESTRATION.md and HERMES_WORKER_POLICY.json and linked AGENTS/LOOP_PROTOCOL. Policy only, not native plugin config; exact DeepSeek and Codex model IDs are unspecified, and host ACP sessions, effort, cancellation and failover remain untested. No gameplay, Docker or runtime changes; no full regression needed.

## E-commerce network operations — planned expansion (2026-12-05)
Owner suggested managing e-commerce networks. Added ECOMMERCE_NETWORK.md, queued DN-009/010/011 (existing contract id 11, no 13th contract), added planned QA-032/033/034; GDD and roadmap link the planned feature. Base 33ce8a213102b0afecd43a2c73737f7fca75fdf7, develop. No runtime, art, save schema, Docker or stack change. Ledger selection and unique test IDs validated locally from fetched text; full checkout unavailable for stack/skill guards; no gameplay tests run, no results appended. Next task remains DN-001; new work depends on DN-006 then sequential stages. No autonomous runner started.

## Cloud provider partnerships and advertising — planned expansion (2026-12-05)
Owner requested provider cooperation and ads. Interpreted ads as in-game marketing and optional simulated merchant ad serving, not real monetization. Added CLOUD_PARTNERS_ADS.md, DN-012/013/014/015 with dependencies, QA-035/036/042/043, and GDD/roadmap links. Base 4876a73fdec2b54cc994a20d96158b20e7b6eeff, develop. Existing E().cloud and contracts remain unchanged. Ledger selector and CSV unique IDs validated locally from fetched text. Full checkout not available, so stack/skill guards and gameplay tests not run; no fake results appended. No runtime, Docker, engine or save changes. P0 DN-001 remains next. No autonomous runner started.

## Long-term grinding — design target (2026-12-05)
Owner asked for very long progression. Added LONG_TERM_PROGRESSION.md, DN-016 scoped audit/pilot, QA-061 planned case and GDD/roadmap links. Proposed 400–600 active hours to national / 800–1,200 optional mastery; not measured, no guarantee or wall-clock gate. Base 35699b106d1c95e26aadd7b99ec8294fcf762b9f, develop. Ledger and CSV validated from fetched text. Full checkout absent; no stack/skill guards or gameplay test run, no fake TEST_RUNS rows. No runtime, existing saves, Docker or stack change. DN-001 remains next.

## Balancing-first priority — owner direction 2026-12-05
Reordered DN-016 to first P1 (requires DN-001/002/003); DN-006/007/012 depend on it so new gameplay modules wait. Added source-based baseline audit and pilot metrics to LONG_TERM_PROGRESSION.md; actual player timings not measured. Base 160d960292335e87cf9c09e8afdef9d4eebe9796; no code, economy constants, Docker, save or engine change. Validated ledger and selector from fetched text; no gameplay/stack/skill tests run because full checkout not present. P0 DN-001 remains next; DN-016 is not DONE.

## 3D asset production brief — owner direction 2026-12-05
Owner requested Blender 3D asset list, visible level upgrades and Git handoff. Added 112 stable model/kit/clip families in ASSET_3D_CATALOG.csv, ASSET_3D_UPGRADES.md with 16 upgrade families, modular production and GLB handoff; roadmap link. Assets are PLANNED; no delivered files asserted. Base 751f5d4c5adcd3a45c63850da0f3fb0837f0609e. Owner direction is full 3D eventually; DN-008 remains GATED pending reviewed migration plan, no engine/runtime or dependency change. No gameplay balancing, asset import or FPS test run; validated catalogue structure and unique IDs. Existing task order, stack and Docker unchanged.

## Session template
- Date / agent / branch / base commit:
- User request / accepted scope:
- Changed files and reason:
- Decisions and approval references:
- Selected case IDs / impact rationale / skipped scopes:
- Commands run / exact pass-fail-blocked results / run ID:
- Visual evidence paths / viewport / FPS evidence:
- Known regressions / remaining risks:
- Next exact task / commit:
