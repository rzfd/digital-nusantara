---
name: dn-b2b-industries
description: Improve contracts for warung, QRIS/POS, coffee shops, banks, hospitals, logistics and enterprise.
---

# dn-b2b-industries

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Read GDD and web/src/systems/business.js. Define distinct demand, workload, QoS, access/security requirements, SLA and fictional prices. Validate capacity, staffing, cash and configuration before acceptance. QRIS is fictional connectivity/confirmation only; no real money or bank data. Failures must follow service dependencies and affect shared resources, reputation and revenue. Preserve 12 contracts; run tests/business.py and cross-system capacity checks.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
