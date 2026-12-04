---
name: dn-network-simulation
description: Implement ISP, FTTH, ODP, VLAN, QoS, routing, redundancy, upstream and capacity gameplay.
---

# dn-network-simulation

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Inspect core and B2B code. Model graph connectivity and shared upstream demand; reserve valid ports, enforce build/config prerequisites, VLAN uniqueness and reachability before activation. Bottlenecks must affect income and service. Independent failover cannot cover shared power failures. Prevent duplicate charges, rewards and phantom customers. Test activation, congestion, outage and recovery; maintain fictional topology and existing save IDs.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
