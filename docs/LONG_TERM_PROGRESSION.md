# Long-term grinding and economy pacing — target design (not measured)

Owner prefers very long progression, not a campaign completed in days. Proposed target: 400–600 hours of active play to establish national infrastructure and 800–1,200 hours for optional mastery across business lines. This is a design target, NOT current measured play time, guarantee, or mandatory wall-clock wait. Casual and expert completion differ; estimate from instrumented sessions and adjust. Preserve all 17 existing career IDs, 12 B2B IDs, existing save progress and sandbox; optional extensions never become forced career gates. No engine migration.

## Cumulative active-play target
| Phase | Hours | Typical repeatable decisions |
|---|---:|---|
| Technician / village | 0–10 | survey, scheduled installations, fault diagnosis, customer payment |
| Local ISP | 10–40 | ODP capacity, coverage, package pricing, technicians and support |
| Regional IT business | 40–100 | B2B contracts, staff, shifts, equipment, branch economics |
| Data center operator | 100–180 | rack and VM allocation, power/cooling, procurement and maintenance |
| Cloud / managed services | 180–300 | workload, DevOps/SRE, SOC, cloud choice and partner constraints |
| E-commerce / advertising | 300–400 | optional marketplace, promotions, traffic spikes and merchants |
| National infrastructure | 400–600 | region rollout, backbone, capacity, tenders, multi-region incidents |
| Mastery / endgame | 800–1,200 total | optional profitable portfolio, regional service quality and redundancy goals |

Hours are illustrative cumulative active time envelopes, not countdowns, hard locks or fixed quests; optional modules can be skipped without blocking existing career. National launch milestone is separate from mastery. Aim for meaningful unlocks within early sessions and optional repeatable objectives later, with no mandatory daily attendance, forced ads, monetization, real-time idle gates or punishment for having a life. No fake infinite work for the development agent loop.

## Growth by depth, not delay
- Existing daily income/cost and job queue: reinvest profit in equipment, staff and coverage. Increasing scale means shared bottlenecks and operating expenses, not artificially inflating waiting timers or making old work pointless. First 10 hours should provide tangible small upgrades. Later progression expands demand/regions and trade-offs.
- Grind activities vary: survey/install and repair, customer tickets, B2B provisioning, data center upgrades, cloud placement and incident drills, e-commerce traffic/ads campaigns where available. Each follows actual prerequisites, capacity, cost, staff, game time, reward and risk; no free customers, duplicated reward or endless popups.
- Manual-to-automation: unlock paid crews and scheduling/monitoring tools after successful manual work; grow from micromanaging one install to managing a portfolio. Automation respects budget, time, capacity, pause, and existing saves. Player can intervene; do not grant unlimited offline income or separate clocks.
- Introduce long-term objectives as optional, data-driven milestones; examples are coverage quality, operational profit over simulated days, reliability under demand, independent backup, capacity margin and portfolio diversification. Do not assume new systems or arbitrary prices exist. Gradual unlocks and visible reasons for blockers. No compulsory perfect SLA or one brittle incident blocking the entire campaign; viable recovery.
- Maintain repeatable late-game scenarios, not forced resets/prestige; no claim of infinite content. New region/scenario work requires scoped backlog and approved design. Actual expansion density and larger world remain bounded by the current map and approved art/stack.

## Measurement and balancing workflow (DN-016)
First audit actual economy rules and existing quest gates (core/game.js, expansion.js, business.js, life.js); capture current time units, income, job time, costs, prerequisites, unlocks and baseline saves. Build a deterministic short fixture or model for one early progression slice; estimate active time using measured session decisions, not elapsed simulated ticks or fabricated play hours. Compare new-player playtests, record sample/speed/idle time and first helpful milestone. Propose and implement a narrowly scoped balance change only within that slice: test exact affordability, progress and reward once, pause/speed, old save, cash flow recoverability and sandbox unchanged. Record observed timing, assumptions/uncertainty; do not extrapolate as proof of 400–600 hours. Split later balancing into concrete task IDs after actual evidence; all cross-module balance changes require explicit impact analysis and preserve the original 17/12 IDs. QA-061 scoped pacing fixture; QA-050 if state changes. Broad full career replay only release or justified broad balance impact; never repeat for each task. No fake time estimates presented as tested.

## Balancing-first gate — owner direction 2026-12-05
After P0 visual hit/road and baseline career/save verification (DN-001/002/003), prioritize DN-016 before new gameplay/business/engineering features. DN-006, DN-007 and DN-012 depend on the early balancing pilot, and downstream e-commerce/ads tasks inherit that dependency. Visual improvements are independent, but DN-016 is first P1 when ready. This is a measured pilot gate, not a claim that the full 400–600 hour content has already been built or tested.

### Static baseline audit (commit 160d960292335e87cf9c09e8afdef9d4eebe9796; no gameplay timing measured)
- core/game.js fresh(): Rp5,000,000, one technician, 100 Mbps, day 1 at 08:00, no installed customers.
- tick(dt): 12 game-minutes per simulated second; speed 1x/2x/4x. At uninterrupted 1x a full in-game day is 120 real seconds (at 4x, 30); initial partial day is 80 simulated seconds. Job ODP costs Rp650,000/7 simulated seconds; fiber Rp175,000/4 seconds; repair Rp250,000/8 seconds. Hire Rp400,000; maximum 5 technicians. These are source constants, not measured elapsed playtime.
- Base daily expense at start Rp30,000 (office/base 12k + technician 12k + 100 Mbps 6k). Six healthy 20 Mbps non-business subscriptions produce at most Rp24,000/day before demand throttling, other systems, and rewards; starting operations can run at a deficit. Check recovery via actual seeded fixture and avoid accidental deadlock.
- First three quest rewards total Rp850,000. One ODP plus six fiber jobs costs Rp1,700,000; arithmetic illustrative assumes eligible houses under same ODP, no extras, no daily accrual, no incidents. Cash after those costs/rewards would be Rp4,150,000 before daily operating flow. Actual placement and unlock constraints must be checked.
- life.js currently allows up to 3 concurrent active tickets; first generated event scheduled after 12 simulated seconds, later attempts every 30–45 simulated seconds; ticket deadline initially 75 simulated seconds. At 4x, events may feel crowded. Inspect actual generation eligibility and test pacing rather than changing all durations blindly.
- Existing progression has limited world capacity and 17 career/12 B2B contracts. Hundreds of hours cannot be validated from source constants; meaningful content and scalable delegation are required, not just multiplying all prices/timers.

### Pilot design and acceptance
Start in current career, compare same seeded prerequisites before/after. Goal candidates (tune after observing): first meaningful customer/customer network milestone within the first 5–10 active minutes; multiple practical decisions rather than uninterrupted idle time within a 15–30 minute session; new tasks or optional objectives introduced incrementally. At first stage test only one small balance lever based on evidence (e.g. job/event cadence or early economy), not all together. Record active/idle time, action counts by category, repeated actions, tasks completed, optional tasks, cash in/out, queue occupancy, throughput/quality, and player-reported frustration/fun (human feedback only, do not invent). Ensure a player can recover after reasonable mistakes, acquire first recurring income and make progress at different speeds; leave high-speed and pause available. Make hard-mode or long-term stretch objectives optional and don't slow casual early sessions artificially.

## Later phases
After early pilot and the applicable e-commerce/cloud/ads tasks, write separate scoped balance work items with real measurements and milestones. Avoid adding a task merely to keep the loop alive. No automatic engine upgrade, new backend, service, Docker config change or restart of saves.
