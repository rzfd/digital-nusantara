# Quality gates
Baseline syntax check on imported JS passed locally. HTTP navigation in the import environment was blocked by browser policy (ERR_BLOCKED_BY_ADMINISTRATOR); do not label HTTP or persistent save as tested. Prior historical tests are described in BASELINE.md, not evidence of a fresh run.

## Default: targeted impact-based QA
See [QA workflow](QA_WORKFLOW.md) and the [test catalog](qa/TEST_CASES.csv). Use `python scripts/verify.py --scope <scope> --task <id> --agent <model> --record` or `--case <id>`. Bare verify.py is static-only; `--full` is explicit for justified broad regression or release. For new small features use a focused test/fixture, not a career restart. Record actual results in qa/TEST_RUNS.csv.
Python Playwright Chromium; set CHROMIUM_EXECUTABLE only if using a system browser. Optional DN_TEST_MODE=standalone for environments that block HTTP; this fallback cannot certify real-origin persistence. Test outputs go under artifacts/ (ignored). Tests may seed sandbox state; label seeded coverage honestly.

## Required regression matrix before release
- Career from day 1: survey, build, configure, connect, activate, reward exactly once, outage diagnosis/repair, expansion, 17/17 contracts.
- Sandbox: all engineering modules; 12/12 B2B contracts, prerequisites, wrong mitigation, capacity degradation/recovery, redundancy.
- All 8 resident event types, tickets, deadlines, queue, mood, debts, revenue, pause, save migration/serialization.
- Actual browser-origin reload and export/import, invalid save handling, switching mode warning.
- Road clicks must not select houses; every house/ODP hitbox, road mask, full vehicle footprint, continuous route, stop/yield, technician parking, zoom/pan, pause and time scaling.
- Test layout desktop 1440x900, 1920x1080 and mobile as separate scope. Capture screenshots/video for visual edits. No errors, no missing assets; no regressions.
- Measure frame time distribution (p50/p95/p99), FPS, device/browser/GPU, resolution, scene complexity and duration. Target 60 FPS standard / 120 FPS capable hardware, not a promise. Track initial asset size and load time. No performance claims until measured.

The new regression script is an initial smoke gate, NOT full matrix coverage. Expand it rather than dropping cases. A failure/blocked check must be visible in handoff.

Reorganization smoke: all six JS syntax checks passed. Local equivalent standalone startup, map and four vehicle images loaded in system Chromium without page errors. HTTP navigation remains blocked by browser policy. Full suite and real-origin save remain unverified.

Full release matrix remains a release gate, not an every-iteration requirement.

Deployment acceptance: QA-080 through QA-083 apply only to relevant Docker changes or release. One independent YAML per service, validate resolved config on host, build/start changed service and record actual evidence. No full gameplay replay for packaging changes.
