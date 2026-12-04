# Locked technology decisions
Status: owner requested a consistent stack across multiple agents. This document locks the active baseline and the proposed future target; it does not authorize migration.

| Layer | Active (v0.7.2) | Approved target direction (migration gated) |
|---|---|---|
| Language | vanilla JavaScript ES2022 | TypeScript strict |
| Runtime | browser | browser |
| World rendering | Canvas 2D + WebP artwork + transparent sprites | PlayCanvas only, GLB/glTF assets, WebGL2 fallback |
| UI | native HTML/CSS, SVG schematics | React DOM + plain CSS design tokens |
| Build/dev | static Python HTTP server; manual refresh | Vite + npm lockfile |
| Simulation | existing JS state, game clock | TypeScript pure simulation, Web Workers if profiling justifies |
| Save | existing localStorage key + JSON import/export | versioned local save; IndexedDB only after explicit migration |
| QA | Python Playwright 1.57.0 + Chromium, Node 22 syntax check | preserve regression suite, add typed tests only with approved migration |
| Hosting | Docker Compose v2: separate Python dev, Nginx prod and one-shot Playwright QA | static Vite build + Nginx in separate Compose service |
| Backend | none | none until owner approves account/cloud/multiplayer scope |

No agent may add another engine, CSS framework, package manager, backend, DB, or duplicate state manager by preference. Node 22 is for syntax checks and eventual tooling, not a required runtime server. Python 3.11+ for tooling; dev dependency pinned in requirements-dev.txt. Existing runtime is dependency-free. Do not run automatic major upgrades. Once migration is approved, pin exact npm versions, commit package-lock.json, use npm ci, and record rationale/compatibility in an ADR. Do not install PlayCanvas now simply because it is the selected future engine.

Migration gate: owner approval; preserve v0.7.2 tag/branch; reproduce one kampung vertical slice with approved visual quality; prove save compatibility, all regression checks and browser performance; compare side-by-side before replacing default renderer. No second permanent renderer without approval. React owns UI, PlayCanvas owns scene, simulation owns state; no duplicated authority. Vite is not the game engine.

## Layout lock
Runtime is under `web/`, split into `src/core`, `src/world`, `src/systems`, `styles`, and `assets`. Serve only web/. Generated offline build: `web/standalone.html`. No new runtime dependencies.

## Docker deployment lock (owner approved)
One service per YAML under deploy/compose/, one Dockerfile per role under deploy/docker/. No root or aggregate Compose YAML. Approved services: web-dev, web-prod, qa. No backend/database/Redis unless approved for real gameplay needs. Browser runtime/engine unchanged. See docs/DEPLOYMENT.md. Tags are version-selected, not digests; release digest pinning and image upgrades require review.
