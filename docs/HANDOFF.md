# Current handoff — append on every completed work session
Date: 2026-12-04. Baseline: Street Life v0.7.2. Import preserves 14 runtime files/assets from the original ZIP by Git blob SHA. Historical README retained as BASELINE.md; new project documentation and initial portable smoke gate added. Active tech stack is frozen; future PlayCanvas migration gated. Repository public at import.

Verified during import: runtime blob hashes match original ZIP; node --check passed on all original JS. Browser HTTP test blocked by environment policy. New regression gate not executed during import. Historical Chromium results in BASELINE.md are not fresh results.

Next exact task: reproduce the orange vehicle on sidewalk in front of office; define actual road mask and vehicle footprint, implement lane clearance and test routes visually and geometrically. Do not replace map or switch engine. Run full baseline regression and save-origin tests in local/VPS environment before declaring fixed.

## Session template
- Date / agent / branch / base commit:
- User request / accepted scope:
- Changed files and reason:
- Decisions and approval references:
- Commands run / exact pass-fail-blocked results:
- Visual evidence paths / viewport / FPS evidence:
- Known regressions / remaining risks:
- Next exact task / commit:
