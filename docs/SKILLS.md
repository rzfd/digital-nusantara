# Digital Nusantara project skills

31 custom Agent Skills, no external dependency or third-party skill installation. All workflow rules originate in AGENTS.md and .agents/skills/. Claude uses .claude/skills/ discovery adapters; OpenCode supports compatibility discovery of .agents/skills/. Start at repository root. If skill discovery is unavailable, explicitly read the canonical SKILL.md. Do not install duplicate implementations or override the stack.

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

| **Browser game expansion** | **Use** |
|---|---|
| [dn-web-game-foundations](../.agents/skills/dn-web-game-foundations/SKILL.md) | Implement browser game systems and architecture without stack drift. |
| [dn-sprite-asset-pipeline](../.agents/skills/dn-sprite-asset-pipeline/SKILL.md) | Create and integrate isometric sprites, props, terrain and generated assets. |
| [dn-camera-input](../.agents/skills/dn-camera-input/SKILL.md) | Implement smooth camera pan/zoom, hit-testing, pointer and touch input. |
| [dn-game-feel](../.agents/skills/dn-game-feel/SKILL.md) | Improve responsiveness, natural movement, animation, easing and gameplay feedback. |
| [dn-npc-ai](../.agents/skills/dn-npc-ai/SKILL.md) | Implement NPCs, technician behavior, pathfinding, schedules and dialogue. |
| [dn-procedural-world](../.agents/skills/dn-procedural-world/SKILL.md) | Design terrain dressing, new region layout and seeded procedural generation. |
| [dn-game-ui-frontend](../.agents/skills/dn-game-ui-frontend/SKILL.md) | Build premium game UI/UX, contextual HUD, menus and responsive frontend. |
| [dn-game-playtest](../.agents/skills/dn-game-playtest/SKILL.md) | Use structured browser playtest, visual regression and focused QA. |
| [dn-audio-design](../.agents/skills/dn-audio-design/SKILL.md) | Implement optional game audio and ambient feedback only for approved scope. |
| [dn-game-design-docs](../.agents/skills/dn-game-design-docs/SKILL.md) | Write actionable game design, economy, progression and level specifications. |
| [dn-rendering-effects](../.agents/skills/dn-rendering-effects/SKILL.md) | Improve Canvas rendering, lighting, shadows, water, and effects; actual shaders gated. |
| [dn-playcanvas-migration](../.agents/skills/dn-playcanvas-migration/SKILL.md) | GATED future 3D browser-game asset, scene and performance pipeline. |
| [dn-docker-deployment](../.agents/skills/dn-docker-deployment/SKILL.md) | Validate independent Docker services and deployment changes. |
| [dn-game-browser-performance](../.agents/skills/dn-game-browser-performance/SKILL.md) | Profile CPU/GPU, frame timing, asset loading and browser memory. |
| [dn-model-execution](../.agents/skills/dn-model-execution/SKILL.md) | Strict portable task execution for any model, including limited-context agents. |

## Routing
- All tasks: dn-project-lead, dn-model-execution and relevant subsystem skills. Gameplay architecture: dn-web-game-foundations.
- Map/motion: dn-art-direction, dn-world-builder, dn-traffic-engine, dn-camera-input, dn-game-feel, dn-browser-qa as applicable. Assets: dn-sprite-asset-pipeline. NPC: dn-npc-ai.
- Business and networking: dn-network-simulation, dn-b2b-industries, dn-company-economy and dn-community-life as applicable.
- Engineering: dn-datacenter-simulation, dn-devops-sre, dn-cloud-security.
- State changes: dn-save-compatibility. Performance changes: dn-performance.
- Before handoff: dn-browser-qa and dn-release-handoff.

Use `python scripts/check_skills.py` to validate catalog and adapters. Discovery depends on client version and permissions; explicit reading is always mandatory. No provider-specific override.

For repeated model invocations, follow [LOOP_PROTOCOL.md](LOOP_PROTOCOL.md) and the task ledger. Project lead selects/resumes one bounded task; release handoff writes durable status and control output. No separate looping skill or provider-specific override is needed.


Read [model execution playbook](MODEL_EXECUTION.md) and [reference mapping](SKILL_SOURCES.md). Load only applicable skills per iteration. Use dn-game-playtest for browser QA and dn-docker-deployment for container changes; dn-playcanvas-migration is GATED until owner approval. Existing specialist skills remain canonical.

For the original 16 skills, use [detailed subsystem playbook](SUBSYSTEM_PLAYBOOK.md) for concrete state transitions, validation, edge cases, and test recipes; no unrelated modules should be loaded or tested.
