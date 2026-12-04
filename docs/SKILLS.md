# Digital Nusantara project skills

16 custom Agent Skills, no external dependency or third-party skill installation. All workflow rules originate in AGENTS.md and .agents/skills/. Claude uses .claude/skills/ discovery adapters; OpenCode supports compatibility discovery of .agents/skills/. Start at repository root. If skill discovery is unavailable, explicitly read the canonical SKILL.md. Do not install duplicate implementations or override the stack.

| Skill | Use |
|---|---|
| [dn-project-lead](../.agents/skills/dn-project-lead/SKILL.md) | Start or resume any Digital Nusantara task, plan scope and coordinate model handoff. |
| [dn-art-direction](../.agents/skills/dn-art-direction/SKILL.md) | Design or review visuals, colors, landing page, HUD and environment without generic AI slop. |
| [dn-world-builder](../.agents/skills/dn-world-builder/SKILL.md) | Edit maps, buildings, vegetation, ODP positions, hitboxes, camera pan/zoom or regional expansion. |
| [dn-traffic-engine](../.agents/skills/dn-traffic-engine/SKILL.md) | Fix cars, road masks, collision, routes, parking, occlusion, intersections or smooth motion. |
| [dn-network-simulation](../.agents/skills/dn-network-simulation/SKILL.md) | Implement ISP, FTTH, ODP, VLAN, QoS, routing, redundancy, upstream and capacity gameplay. |
| [dn-b2b-industries](../.agents/skills/dn-b2b-industries/SKILL.md) | Improve contracts for warung, QRIS/POS, coffee shops, banks, hospitals, logistics and enterprise. |
| [dn-company-economy](../.agents/skills/dn-company-economy/SKILL.md) | Implement hiring, inventory, sales, economy, pricing, rewards, progression and expansion. |
| [dn-community-life](../.agents/skills/dn-community-life/SKILL.md) | Develop customer personalities, funny resident events, complaints, bills, churn and technician drama. |
| [dn-datacenter-simulation](../.agents/skills/dn-datacenter-simulation/SKILL.md) | Develop racks, servers, CPU, RAM, storage, UPS, cooling, hypervisors and VMs. |
| [dn-devops-sre](../.agents/skills/dn-devops-sre/SKILL.md) | Implement CI/CD, containers, Kubernetes, metrics, logs, alerts, incident, rollback and RCA. |
| [dn-cloud-security](../.agents/skills/dn-cloud-security/SKILL.md) | Extend cloud, database, load balancers, regional DCs, national backbone and defensive SOC. |
| [dn-game-ui](../.agents/skills/dn-game-ui/SKILL.md) | Implement HUD, contextual panels, interaction feedback, responsive layout and accessibility. |
| [dn-save-compatibility](../.agents/skills/dn-save-compatibility/SKILL.md) | Modify game state, autosave, import/export, serialization or career/sandbox switching. |
| [dn-performance](../.agents/skills/dn-performance/SKILL.md) | Profile or optimize rendering, simulation, memory, loading or FPS. |
| [dn-browser-qa](../.agents/skills/dn-browser-qa/SKILL.md) | Run smoke, regression, visual, motion, integration and save tests or review a claimed fix. |
| [dn-release-handoff](../.agents/skills/dn-release-handoff/SKILL.md) | Review commits and hand over work across Codex, Claude, OpenCode or any model. |

## Routing
- All tasks: dn-project-lead and relevant subsystem skills.
- Map/motion: dn-art-direction, dn-world-builder, dn-traffic-engine, dn-browser-qa.
- Business and networking: dn-network-simulation, dn-b2b-industries, dn-company-economy and dn-community-life as applicable.
- Engineering: dn-datacenter-simulation, dn-devops-sre, dn-cloud-security.
- State changes: dn-save-compatibility. Performance changes: dn-performance.
- Before handoff: dn-browser-qa and dn-release-handoff.

Use `python scripts/check_skills.py` to validate catalog and adapters. Discovery depends on client version and permissions; explicit reading is always mandatory. No provider-specific override.

For repeated model invocations, follow [LOOP_PROTOCOL.md](LOOP_PROTOCOL.md) and the task ledger. Project lead selects/resumes one bounded task; release handoff writes durable status and control output. No separate looping skill or provider-specific override is needed.
