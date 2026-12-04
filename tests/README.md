# Test suite
Run from root with Python dev requirements installed. These are portable adaptations of historical baseline tests, not byte-identical copies.

- python tests/regression.py — HTTP smoke gate (DN_TEST_MODE=standalone for restricted browsers; not a persistence test).
- python tests/engineering.py — seeded sandbox progression, DC, DevOps and 4 incidents.
- python tests/business.py — seeded 12 B2B contracts, overload and incident handling.
- python tests/community.py — seeded 8 resident events.
- python scripts/check_stack.py — detects common unapproved stack files, missing modules, syntax errors.

Set CHROMIUM_EXECUTABLE to an installed system Chromium if needed. Screenshots in artifacts/. Tests have not been rerun in the GitHub repository at import; report actual results, never use historical pass as current evidence. Full career from day one, actual road mask/footprints, origin persistence, performance and visual comparisons are required future coverage.

Runtime served from web/; standalone tests use web/standalone.html. Use `python scripts/verify.py --scope <scope>` or `--case <id>` for targeted existing checks; bare command/--static runs static only, --full runs all existing suites explicitly. Rebuild using scripts/build_standalone.py after runtime edits.

Read docs/QA_WORKFLOW.md. Add focused feature tests when combined scripts are too broad; append results to docs/qa/TEST_RUNS.csv. Existing automated scopes do not certify all manual cases.
