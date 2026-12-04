---
name: dn-datacenter-simulation
description: Develop racks, servers, CPU, RAM, storage, UPS, cooling, hypervisors and VMs.
---

# dn-datacenter-simulation

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Inspect expansion.js and workspace.js in web/src/systems. Enforce rack, host, resource, power and cooling constraints. Capacity changes must affect shared workloads; prevent impossible VM allocation. Make failures and recovery diagnosable. Preserve host/VM save fields or request explicit migration. Run engineering tests and boundary cases.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
