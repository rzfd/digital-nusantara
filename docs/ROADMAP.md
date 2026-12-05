# Roadmap and order of work
All existing modules stay available; do not remove content to split releases.

P0 — preserve v0.7.2 baseline, fix actual lane/footprint/sidewalk issue at office and throughout map, add hitbox/road-mask QA, real save tests, portable local dev. Establish visual evidence.
P1 — layered sprites, natural vehicle/motor/pedestrian movement, technician legal parking and walking, more varied natural terrain and vegetation, neutral HUD refinements; preserve artwork.
P1 — deepen connected career economics, contracts for each industry, staffing, customer churn, realistic consequences, humor and automation. Keep sandbox.
P1/P2 — [e-commerce network operations](ECOMMERCE_NETWORK.md), DN-009 → DN-010 → DN-011 after DN-006; preserve P0 order and existing payment/e-commerce contract.
P2 — deeper server rack, VM, deployment, Kubernetes, SRE, database, cloud, defensive SOC, regional expansion. Maintain all existing gameplay and test integration.
Gated — PlayCanvas 3D migration only with explicit approval per TECH_STACK. One approved playable vertical slice first, then expand. No v1.0 claim before quality gates.

Work across modules when requested; P0 priorities must not be skipped merely to add features. Report real completion, never invented percentages.

Loop scheduling uses [TASKS.json](TASKS.json) and [LOOP_PROTOCOL.md](LOOP_PROTOCOL.md). Do not restart completed tasks because a different agent has context. Split large roadmap items into bounded tasks with acceptance criteria; do not treat the roadmap as an infinite work queue.
