"""Fail on common stack drift and missing baseline files."""
from pathlib import Path
import re
import subprocess
import sys
root = Path(__file__).resolve().parents[1]
web = root / "web"
required = ["web/index.html","web/styles/game.css","web/src/core/game.js","web/src/world/artwork.js","web/src/systems/expansion.js","web/src/systems/workspace.js","web/src/systems/life.js","web/src/systems/business.js","web/assets/maps/kampung.webp","web/standalone.html","web/assets/vehicles/car-0.png","web/assets/vehicles/car-1.png","web/assets/vehicles/car-2.png","web/assets/vehicles/car-3.png"] + ["AGENTS.md", "CLAUDE.md", "docs/TECH_STACK.md", "docs/HANDOFF.md", "requirements-dev.txt"]
for path in required:
    assert (root / path).is_file(), f"Missing baseline file: {path}"
for path in ["index.html","style.css","game.js","artwork.js","expansion.js","workspace.js","life.js","business.js","kampung.webp","standalone.html","car-0.png","car-1.png","car-2.png","car-3.png"]:
    assert not (root / path).exists(), f"Runtime file moved back into root: {path}"
forbidden = {"package.json","package-lock.json","pnpm-lock.yaml","yarn.lock","bun.lock","bun.lockb","tsconfig.json","vite.config.js","vite.config.ts","next.config.js","next.config.ts","docker-compose.yml","compose.yml","compose.yaml"}
for directory in (root, web, web / "src"):
    assert not any((directory / p).exists() for p in forbidden), f"Unapproved framework configuration in {directory}"
assert (root / "requirements-dev.txt").read_text().strip() == "playwright==1.57.0"
for path in re.findall(r'(?:src|href)="([^"]+)"', (web / "index.html").read_text()):
    assert (web / path).is_file(), f"Missing asset: {path}"
for path in sorted((web / "src").rglob("*.js")):
    subprocess.run(["node","--check",str(path)],check=True)
subprocess.run([sys.executable, str(root / "scripts/check_deploy.py")], check=True)
print("PASS: stack, paths and JS syntax; architectural review still required")
