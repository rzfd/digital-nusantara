# Digital Nusantara — Street Life Edition v0.7.2

Browser-first Indonesian IT engineering and infrastructure tycoon. Start in a kampung, build an ISP, serve businesses, operate data centers and expand nationally.

**Status:** playable integrated alpha; Canvas 2D artwork-based, not full 3D. Baseline runtime files and assets imported from the v0.7.2 source ZIP.

![Current playable map](web/assets/maps/kampung.webp)

## Quick start

No npm, database, backend or VPS GPU required.

```bash
git clone https://github.com/rzfd/digital-nusantara.git
cd digital-nusantara
python3 -m http.server 8080 --bind 127.0.0.1 --directory web
```

Open http://localhost:8080. Alternatively open web/standalone.html directly. For VPS/Tailscale see [deployment](docs/DEPLOYMENT.md). Refresh after editing; this server does not provide HMR.

- Career: start with Rp5 million, survey homes, build ODP, configure and activate fiber; 17 main contracts.
- Sandbox: Karier → Mulai sandbox IT; Rp30 million and an established local network. Export save first; switching replaces current progress.
- Warga & CS: resident complaints, payments, competitor offers, community events.
- Bisnis B2B: 12 contracts from warung and QRIS/POS to banking, healthcare and e-commerce.
- Engineering: company, DC/VMs, DevOps, SRE, cloud, security and national expansion.

## Development contract

Every agent, regardless of model/provider, MUST follow [AGENTS.md](AGENTS.md). Claude Code also reads [CLAUDE.md](CLAUDE.md); OpenCode reads AGENTS.md. Explicitly load AGENTS.md when the client does not auto-discover it.

Read [locked stack](docs/TECH_STACK.md), [GDD](docs/GDD.md), [art direction](docs/ART_DIRECTION.md), [QA](docs/QA.md), [known issues](docs/KNOWN_ISSUES.md), [roadmap](docs/ROADMAP.md) and [handoff](docs/HANDOFF.md). Historical release notes are in [BASELINE](docs/BASELINE.md).

## Checks
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m playwright install chromium
python scripts/build_standalone.py
python tests/regression.py
```
On Ubuntu install browser OS dependencies if needed using `python -m playwright install --with-deps chromium`. Tests require browser execution permission; see QA. Never claim a skipped test passed.

The repository is public at import time. Do not commit secrets, customer data, credentials or private infrastructure details. All businesses and engineering workloads in the game are fictional/simplified.

## Layout

Runtime: `web/`; core: `web/src/core/`; world: `web/src/world/`; engineering and B2B: `web/src/systems/`; images: `web/assets/`; CSS: `web/styles/`. Docs, scripts and tests are outside the webroot. Do not serve the whole repository.
