# Roadmap and order of work
All existing modules stay available; do not remove content to split releases.

P0 — preserve v0.7.2 baseline, fix actual lane/footprint/sidewalk issue at office and throughout map, add hitbox/road-mask QA, real save tests, portable local dev. Establish visual evidence.
P1 — layered sprites, natural vehicle/motor/pedestrian movement, technician legal parking and walking, more varied natural terrain and vegetation, neutral HUD refinements; preserve artwork.
P1 — after P0, prioritize DN-016 measured early gameplay balance before adding new business/engineering features; dependent work waits for the pilot. See [long-term progression](LONG_TERM_PROGRESSION.md).
P1 — deepen connected career economics, contracts for each industry, staffing, customer churn, realistic consequences, humor and automation. Keep sandbox.
P1/P2 — [e-commerce network operations](ECOMMERCE_NETWORK.md), DN-009 → DN-010 → DN-011 after DN-006; preserve P0 order and existing payment/e-commerce contract.
P2 — deeper server rack, VM, deployment, Kubernetes, SRE, database, cloud, defensive SOC, regional expansion. Maintain all existing gameplay and test integration.
P1/P2 — [cloud partnerships and advertising](CLOUD_PARTNERS_ADS.md): DN-012 procurement, DN-013 hybrid failover, DN-014 acquisition campaigns, DN-015 simulated merchant ads. Optional; preserve existing career and contract IDs.
P1 — [long-term progression and grinding](LONG_TERM_PROGRESSION.md), DN-016: audit real pacing and balance one early slice; split further stages after evidence. Long-duration targets are unverified.
3D asset preparation — owner requested Blender models with upgrade levels. [Asset catalogue and upgrade brief](ASSET_3D_UPGRADES.md); P0 art slice first. Asset production is independent of the runtime migration gate.
Gated — PlayCanvas 3D migration only with explicit approval per TECH_STACK. One approved playable vertical slice first, then expand. No v1.0 claim before quality gates.

Work across modules when requested; P0 priorities must not be skipped merely to add features. Report real completion, never invented percentages.

Loop scheduling uses [TASKS.json](TASKS.json) and [LOOP_PROTOCOL.md](LOOP_PROTOCOL.md). Do not restart completed tasks because a different agent has context. Split large roadmap items into bounded tasks with acceptance criteria; do not treat the roadmap as an infinite work queue.
