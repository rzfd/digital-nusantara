# Docker deployment — locked service isolation

Owner decision 2026-12-04: Docker Compose is mandatory for VPS deployment. **One service per YAML, one service per container role, separate Dockerfile.** No root compose.yaml, no umbrella Compose file, no multi-service YAML or automatically generated aggregate. Invoke each file independently with `docker compose -f`. Independent Compose project names avoid orphan-container cleanup across service roles. Do not add databases, Redis, API or agent containers unless required by an approved feature.

## Layout and service roles

| File | Service | Host port | Runtime |
|---|---|---:|---|
| deploy/compose/web-dev.yaml | web-dev | 5173 | Python static HTTP, read-only bind of web/, refresh manually |
| deploy/compose/web-prod.yaml | web-prod | 8080 | Nginx, immutable web/ copy at build |
| deploy/compose/qa.yaml | qa | none | On-demand Python Playwright 1.57.0, Chromium, Node 22 |

Each role has a corresponding Dockerfile under deploy/docker/. Production and development run independently. QA is a one-shot job, never a permanent background service. The game itself remains dependency-free browser Canvas 2D; no GPU VPS requirement. Future PlayCanvas migration remains gated.

## Setup

Install Docker Engine and Compose v2 plugin on the VPS using approved host procedures. Do not change existing Docker daemon settings, restart unrelated services or deploy automatically. Check available RAM/disk and ports first. Execute all commands from repository root; each YAML resolves its build context and bind paths relative to deploy/compose. Defaults bind only to localhost. For an explicit configuration copy deploy/.env.example to an ignored root .env or export variables; never commit actual values.

```bash
git clone https://github.com/rzfd/digital-nusantara.git
cd digital-nusantara
git switch develop
python3 scripts/check_deploy.py --compose
docker compose -f deploy/compose/web-dev.yaml up -d --build
docker compose -f deploy/compose/web-dev.yaml ps
curl -fsS http://127.0.0.1:5173/index.html >/dev/null
```

Open http://localhost:5173. Editing web/ on the host is visible on browser refresh; no HMR. For private Tailscale access either use an SSH tunnel (preferred: keep bind 127.0.0.1) or explicitly bind to Tailscale IPv4:

```bash
export DN_DEV_BIND="$(tailscale ip -4)"
test -n "$DN_DEV_BIND" || exit 1
docker compose -f deploy/compose/web-dev.yaml up -d
```

Access http://TAILSCALE_IP:5173. Verify ACL/firewall and Docker-published port behavior; do not assume UFW alone restricts Docker ports. Do not bind 0.0.0.0 unless separately approved. Alternatively keep loopback and use `ssh -L 5173:127.0.0.1:5173 user@TAILSCALE_HOST`.

## Stable production (explicit release only)

Use a separate clean checkout/worktree of approved main; do not run production from an unreviewed development branch. Only web/ is copied to Nginx image. On the host with approved release:

```bash
docker compose -f deploy/compose/web-prod.yaml up -d --build
docker compose -f deploy/compose/web-prod.yaml ps
curl -fsS http://127.0.0.1:8080/healthz
curl -fsS http://127.0.0.1:8080/index.html >/dev/null
```

Keep localhost binding behind approved reverse proxy/HTTPS for public use, or bind an approved Tailscale IPv4 via DN_PROD_BIND. Browser localStorage is origin-specific; preserve protocol/host/port or export/import saves before switching. Rollback by building from the last approved commit in a separate worktree. No automatic merge/deploy.

## Targeted QA (one-shot)

QA image contains browsers and can be significantly larger than game images. Build on demand. Runtime network is disabled (loopback remains available to browser tests), no published port, no Docker socket or host credentials passed as environment. Repository bind is writable for test evidence and CSV; run only trusted repository tests with host UID/GID. Never run unreviewed code against a sensitive checkout. Export UID/GID so reports are owned by the calling user:

```bash
export DN_UID="$(id -u)" DN_GID="$(id -g)"
docker compose -f deploy/compose/qa.yaml build
docker compose -f deploy/compose/qa.yaml run --rm qa
docker compose -f deploy/compose/qa.yaml run --rm qa \
  python scripts/verify.py --scope traffic --task DN-001 --agent codex --record
```

For a new narrow feature use a focused test command instead of whole-suite replay. Test results in docs/qa/TEST_RUNS.csv and artifacts/ remain on host. Do not launch QA while another agent writes the same checkout; one writer. Browser compatibility with container restrictions must be tested on VPS; do not disable safeguards or use privileged mode as a workaround without explicit approval.

## Operations

```bash
docker compose -f deploy/compose/web-dev.yaml logs -f --tail=100
docker compose -f deploy/compose/web-dev.yaml restart web-dev
docker compose -f deploy/compose/web-dev.yaml down
```

Production has its own corresponding commands; down affects only the named project. Do not use global docker prune, destructive volume cleanup, or remove unrelated containers. Compose settings define initial resource ceilings (dev/prod 128 MiB each, 0.5 CPU; QA 2 GiB, 2 CPU); these are limits, not measured consumption. Adjust only after measurement/owner approval. No runtime persistent server state; saves are client-side. Image versions are selected tags, not digest-locked; upgrades require review and testing. Prefer lock verified digests when preparing release.

## Required deployment-only tests

Run `python3 scripts/check_deploy.py --compose` on Docker host, then build/start only the changed service. Verify health, index and asset access, expected private port, non-root config, and QA result persistence as applicable. Record QA-080/081/082/083 in test ledger with actual evidence. Full gameplay regression is not needed for Compose-only changes. Static guard does not certify Docker runtime.

Local non-container fallback for troubleshooting only: `python3 -m http.server 5173 --bind 127.0.0.1 --directory web`. Offline web/standalone.html remains supported.
