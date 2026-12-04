# Impact-based QA and monitoring

Owner decision (2026-12-04): for new features and fixes, do NOT restart career or replay unrelated modules each iteration. Test the changed feature, affected dependencies and applicable smoke/static checks. Keep existing tests; reuse a deterministic fixture or seeded sandbox with relevant prerequisites. Record why each selected scope is affected. Broader regression is reserved for shared state/save/clock/economy/capacity changes when justified, major integration or explicit release gate. Even then select the affected cases where possible. Never replace required acceptance with a historical pass.

## Commands
```bash
# Preview only, no execution
python3 scripts/verify.py --scope traffic --plan
# Targeted run, records actual results
python3 scripts/verify.py --scope traffic --task DN-001 --agent codex --record
python3 scripts/verify.py --scope business network --task DN-006 --agent claude --record
# Exact existing automated test IDs
python3 scripts/verify.py --case QA-040 --task DN-006 --agent opencode --record
# Static only (default)
python3 scripts/verify.py --static
# Full existing automated suite, only for justified broad changes/release
python3 scripts/verify.py --full --task RELEASE --agent manual --record
```
The four existing browser scripts are currently combined/seeded suites, not individual isolated feature tests. For a small new feature, write a focused test and run it directly, with relevant shared checks, instead of invoking a whole combined suite unnecessarily. Register new cases in the catalog and optionally add their commands to verify.py. Save and performance scopes currently need dedicated manual/new tests; static pass is not evidence of these. Full existing suite does not mean full career/release certification.

## Tracking
- [TEST_CASES.csv](qa/TEST_CASES.csv): stable case IDs, scope, automation coverage, command and acceptance. Add a case for each new feature; preserve existing IDs.
- [TEST_RUNS.csv](qa/TEST_RUNS.csv): append-only run ledger; open in Excel or import into Sheets. Never overwrite historical results. For manual/new focused tests append a row with the same columns, real result and evidence. Avoid sensitive data in public repository.
- Record run ID, UTC time, task, agent, base commit, clean/dirty state, case ID, scope, PASS/FAIL/BLOCKED/NOT_RUN, duration, evidence, notes. Unselected cases do not acquire a new PASS; leave them untouched or explicitly NOT_RUN. A previously passing case is historical evidence only for that tested revision.
- The runner appends selected automated outcomes when --record is supplied; no fake seeded results. Local logs in artifacts/qa/ are ignored, so retain/share evidence separately if needed; record a durable link or summary before handoff. For dirty work record final code commit/changed files in HANDOFF so the test is traceable.
- For manual/visual cases inspect actual frames/screenshots and record device/viewport. Do not claim success based solely on JS syntax.
- Latest case result + history can be monitored in a spreadsheet. The CSV is canonical for agents to avoid editing binary XLSX every loop. Excel snapshot is not live-synced; refresh/import CSV when viewing.

## Definition of done per feature
1. Identify changed files, direct impact, and selected case IDs (including new cases).
2. Run relevant tests only and required static checks; run broader regression only with stated justification. Record skipped scopes and blockers.
3. Update TEST_RUNS.csv, TASKS.json and HANDOFF.md; evidence and scope are mandatory. No test rerun just because model changed.

## Deployment changes only
Use `python scripts/check_deploy.py --compose` on Docker host, build/start only the changed independent service and verify its health/assets/security settings or one-shot QA output. Record QA-080 through QA-083 as applicable. Do not rerun unrelated gameplay for Docker-only edits. Docker-free static guard is included in QA-001, but not runtime certification. See DEPLOYMENT.md.
