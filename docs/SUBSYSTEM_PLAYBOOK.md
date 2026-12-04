# Implementation recipes for existing Digital Nusantara systems

Read AGENTS.md and MODEL_EXECUTION.md first. This is a detailed supplement for the existing 16 skills; read only the matching section(s) and actual source. Examples are acceptance recipes, not code to paste or authority to add new features. Current code and approved task scope determine exact signatures and values.

## Networking — dn-network-simulation
- Inspect core game.js: survey(), build(), configCab(), connect(), activate(), active(), demand(), job(), pay(), dailyIncome(); inspect business.js if shared upstream changes.
- State flow: unserved → surveyed → fiber job queued → wired → active. ODP must be available, built, configured and have a free port. Reserve a port for pending jobs if needed; do not allow duplicate connect for same ID. ODP itself is passive; abstract configuration belongs to upstream equipment.
- Validate plan, available bandwidth, unique relevant VLAN, current fault and affordability before mutating state. Use existing shared queue and costs, not direct free status assignment. A rejected request must not debit money or reserve resources.
- Failure flow: fault changes reachability/health, revenue reflects it; diagnosis enables repair; repair consumes time and shared technician, then clears only correct fault. Failover must model independent path and shared failure domains.
- Focused cases: unconfigured ODP rejects activation; no port rejects second reservation; valid activation earns revenue once; overload reduces affected health; restore capacity recovers; wrong diagnosis does not silently repair. Select QA-010 subset/QA-031 if relevant. No full career replay.

## B2B — dn-b2b-industries
- Inspect business.js contract definitions, state transitions, requirements, shared demand and server capacity; use actual identifiers, do not invent helper functions. Preserve 12 contracts and existing save IDs.
- Add a data-driven contract only for approved scope: industry, required access, Mbps, controls, optional workload, cost/revenue, SLA, unlock and issue/mitigation. Example warung guest traffic vs POS, bank teller/ATM segmented VPN and redundancy, hospital critical workloads. QRIS represents fictional terminal connectivity, not a real payment.
- Acceptance flow: survey → link/control selection → build job → configure VLAN → activate when all requirements and shared capacities pass. Correct mitigation affects real health; incorrect mitigation costs time/money/mood without marking resolved.
- Test exact new site using fixture with prerequisites, plus missing requirement, invalid VLAN, capacity shortfall, outage/recovery, cash and serialization. Test unrelated sites only if shared resource function changed. Use QA-030/031 or narrower registered case.

## Company economy — dn-company-economy
- Trace cash, accrual, expenses, reputation, crew and quest reward logic. Keep units explicit (IDR, in-game day, simulated seconds); never mix wall-clock and sim time.
- Validate before debit; one charge per queued job; one completion/reward per stable ID; no double income during pause/resume or reload. A planned upgrade is not usable capacity until ready. No direct set cash from render or UI.
- Example tests: cash exactly cost succeeds; cash one rupiah below cost fails without side effect; two jobs share crew queue; repeated completion produces no second reward; speed affects elapsed simulation but not total daily revenue rate.
- Keep existing economy stable unless balancing is in scope. Record before/after examples and dependencies, not vague improvement claims.

## Community life — dn-community-life
- Inspect life.js ticket lifecycle, deadlines, C() state and job integration, verify current signatures. New event specifies stable ID, affected resident, technical cause, evidence/hint, options, effects and expiry.
- Correct action depends on clue and underlying state; e.g. poor indoor WiFi vs upstream overload requires different resolution. Wrong response reduces mood/cash or extends downtime; outage recovery comes from technical repair, not dialogue alone.
- Enforce bounded active queue, cooldown and no duplicate debt/reward; pending visit shares technician capacity. Preserve current eight event types and historical data.
- Seed only one scenario: verify correct/wrong action, expiry, pause, recovery and serializable state. Register focused QA-041 case; run QA-040 only if shared ticket lifecycle changed.

## Datacenter — dn-datacenter-simulation
- Inspect expansion.js/workspace.js data structures, existing rack/host/VM APIs and shared workload calculations. Define units: vCPU, RAM, disk, power, cooling. Check totals and reserved resources before allocation.
- VM provisioning requires available host capacity and valid prerequisites. No negative free RAM/disk, duplicate VM ID, instant completion for timed jobs or healthy service on exhausted resources. Model UPS/cooling failures via actual health dependency and recovery.
- Focused fixture: exact-fit allocation succeeds; one unit over capacity fails unchanged; failing shared host affects dependent service; recovery restores only valid workloads. Preserve old host/VM identifiers, save compatibility. QA-022 and affected engineering case.

## DevOps/SRE — dn-devops-sre
- Inspect workspace.js timed pipeline, current release/version, service health, incidents and metrics. Define explicit stage progression (queued/build/test/deploy/healthy or failed) with simulated duration; no instant release version change before successful deployment.
- Retain last healthy release; failed deploy affects health and rollback restores verified version. Metrics derived from workload/error/saturation, not random decoration. Diagnosis evidence must distinguish symptom and cause.
- Example fixture: start deployment, advance existing clock, verify pending before completion, version changes once on success; injected failure retains previous healthy version, wrong mitigation incurs penalty, correct rollback recovers; paused time must not progress job.
- Use scoped QA-020/ focused pipeline/incident test. Do not install real Kubernetes or connect to production; all terminal actions are fictional simulation.

## Cloud/security — dn-cloud-security
- Read existing region, links, DB, replicas, LB, SOC and service-health logic. Use explicit service dependencies; if a link/region/DB fails, only dependent paths degrade unless redundancy truly exists. Capacity bottleneck must not disappear merely from adding LB.
- Model security as defensive fictional alerts, diagnosis and mitigation; no actual offensive tools, external scans or real infrastructure. Add bounded logs with meaningful evidence.
- Example: fixture with primary/backup region, fail primary and check independent alternate path, verify unhealthy when both unavailable, restore one and check recovery. DB saturation persists until capacity or workload changes. QA-023 targeted; no unrelated gameplay.

## Save — dn-save-compatibility
- Inspect localStorage key, fresh(), load/merge, save(), export/import and mode switching. Keep existing IDs, shape and default behavior. Validate all imported fields before replacing active save; malformed data must leave old save intact.
- If adding optional field, provide safe default for older save without resetting money, career, network or other modules. Any breaking schema migration requires approval. Never commit user saves.
- Use real origin reload for persistence; page.set_content proves only in-memory serialization. Test older fixture, new field default, export/import round-trip, corrupt input and mode switch. QA-050/051 only if state/persistence touched.

## UI, map and traffic — dn-art-direction, dn-world-builder, dn-traffic-engine, dn-game-ui
- Load dn-sprite-asset-pipeline, dn-camera-input, dn-game-feel or dn-game-ui-frontend as applicable. Trace actual draw order, pixel transforms and hitbox data; distinguish map art, world geometry, camera and UI.
- Traffic P0: reproduce office orange vehicle overlap. Mark asphalt polygons in canonical coordinates; define sprite ground anchor and footprint dimensions; validate corners AND edges/full shape against road union with clearance. Test route interpolation between samples, junctions and technician parking; if path cannot fit, stop or choose valid route. Never shift all cars blindly or hide overlap behind HUD.
- Hitboxes: compare actual roofs/ground polygons at multiple zooms; inverse rendered camera only. Road click does not activate a home. Preserve UI actions. Inspect normal and maximum zoom screenshots and motion frames; QA-011/012/013/014/070 as affected.
- Avoid full scene redesign, primitive replacement, excessive cards, green filters, fake animation or unapproved new engine.

## Performance and QA — dn-performance, dn-browser-qa
- Load dn-game-browser-performance/dn-game-playtest. Record device/browser/GPU, resolution, DPR, workload, zoom, speed, duration; compare same workload. Do not conflate simulation ticks with FPS or declare 120 FPS without measurement.
- Use targeted fixture and case IDs; static check is not gameplay acceptance. Missing browser or Docker → BLOCKED, not PASS. Full regression only justified broad impact or release. New feature: new focused test, not career restart.

## Project lead and handoff — dn-project-lead, dn-release-handoff
- Load dn-model-execution; plan one bounded task with existing symbols, expected diff and test IDs. On quota/context, durable checkpoint; two failed corrective attempts same blocker → BLOCKED. No parallel writers or repeated finished work.
- Read git diff, confirm stack lock and one Compose YAML per service, record actual test result, task ledger, run ID and HANDOFF. Commit only scoped changes on develop/feature; no auto-deploy or merge to main. Return loop control status.
