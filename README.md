# Digital Nusantara

**Street Life Edition v0.7.2 · Browser-first IT engineering tycoon**

Build an Indonesian ISP from RT/RW to B2B, data centers, DevOps, SRE, cloud and national infrastructure. Career and sandbox, 17 main contracts, 12 B2B contracts and community events.

![Current playable map](web/assets/maps/kampung.webp)

## Run in Docker (VPS default)

```bash
git clone https://github.com/rzfd/digital-nusantara.git
cd digital-nusantara
git switch develop
docker compose -f deploy/compose/web-dev.yaml up -d --build
```

Open http://localhost:5173 (or SSH tunnel/Tailscale as described in [deployment](docs/DEPLOYMENT.md)). One service per YAML: [web-dev](deploy/compose/web-dev.yaml), [web-prod](deploy/compose/web-prod.yaml), [qa](deploy/compose/qa.yaml). No aggregate Compose file. Production uses an approved stable checkout and QA runs on demand. Docker build and runtime still require validation on the target host.

## Play locally (fallback)

No npm, backend, database or VPS GPU required.

```bash
git clone https://github.com/rzfd/digital-nusantara.git
cd digital-nusantara
python3 -m http.server 8080 --bind 127.0.0.1 --directory web
```

Open http://localhost:8080. Offline: open [web/standalone.html](web/standalone.html) locally. Career starts with Rp5m; Karier → Mulai sandbox IT starts with Rp30m and replaces active progress (export save first).

## Repository layout

| Directory | Purpose |
|---|---|
| web/src/core/ | Game state, economy, clock |
| web/src/world/ | Map, coordinates, camera and vehicles |
| web/src/systems/ | Engineering, B2B and community |
| web/styles/ | Game UI CSS |
| web/assets/ | Map and vehicle sprites |
| docs/ | Product, stack, QA and handoff |
| .agents/skills/ | Canonical skills for Codex/OpenCode |
| .claude/skills/ | Claude discovery adapters |
| deploy/ | Independent Compose YAMLs, Dockerfiles and Nginx config |
| scripts/ | Build and quality gates |
| tests/ | Browser regressions |

## Development

Read [AGENTS.md](AGENTS.md), [31 project skills](docs/SKILLS.md), [model execution](docs/MODEL_EXECUTION.md), [stack lock](docs/TECH_STACK.md) and [handoff](docs/HANDOFF.md). Claude uses CLAUDE.md. Work on develop or feature branches; preserve main. No unapproved engine or dependency changes. Serve only web/, not the repository root.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m playwright install chromium
python scripts/verify.py --static
```

Targeted QA: `python scripts/verify.py --scope traffic --task DN-001 --agent codex --record`. Full suite only with `--full` when justified. See [QA workflow](docs/QA_WORKFLOW.md), [test catalog](docs/qa/TEST_CASES.csv), and [run history](docs/qa/TEST_RUNS.csv). Rebuild offline HTML after runtime changes: `python scripts/build_standalone.py`. Set CHROMIUM_EXECUTABLE for system Chromium if necessary. See [QA](docs/QA.md) and [tests](tests/README.md); do not label blocked checks passed.

## Reference

[Game design](docs/GDD.md) · [Art direction](docs/ART_DIRECTION.md) · [Roadmap](docs/ROADMAP.md) · [Known issues](docs/KNOWN_ISSUES.md) · [VPS deployment](docs/DEPLOYMENT.md) · [Baseline history](docs/BASELINE.md)

Integrated 2.5D alpha, not full 3D; PlayCanvas migration remains gated. Road footprints/occlusion, full career, origin persistence and FPS verification remain open. Public repository: never commit secrets or private customer data.

## Continuous multi-model development

Read [loop protocol](docs/LOOP_PROTOCOL.md) and [task ledger](docs/TASKS.json). Select or resume the next bounded task with `python3 scripts/next_task.py`. The external runner owns model rotation and iteration/time/cost limits; no autonomous runner is installed by this repository.
