"""Static deployment layout guard; optional host Docker Compose config validation."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess

root = Path(__file__).resolve().parents[1]
folder = root / "deploy/compose"
expected = {"web-dev", "web-prod", "qa"}
p = argparse.ArgumentParser()
p.add_argument("--compose", action="store_true", help="Validate resolved Compose configuration on Docker host")
args = p.parse_args()
files = sorted([*folder.glob("*.yaml"), *folder.glob("*.yml")])
assert {f.name for f in files} == {s + ".yaml" for s in expected}, "Unexpected or missing service YAML; update only with owner approval"
for f in files:
    text = f.read_text(encoding="utf-8")
    assert re.search(r"^services:\s*$", text, re.M), f
    assert re.findall(r"^  ([a-z][a-z0-9-]*):[ \t]*$", text, re.M) == [f.stem], f"Expected exactly one service in {f}"
    assert not re.search(r"^\s*(privileged:\s*true|network_mode:\s*host|container_name:|include:|extends:)", text, re.M), f"Forbidden config in {f}"
    assert "/var/run/docker.sock" not in text
    assert (root / "deploy/docker" / (f.stem + ".Dockerfile")).is_file(), f"Missing Dockerfile: {f.stem}"
    if args.compose:
        if not shutil.which("docker"):
            raise SystemExit("BLOCKED: Docker CLI unavailable")
        result = subprocess.run(["docker", "compose", "-f", str(f), "config", "--services"], check=True, capture_output=True, text=True)
        assert result.stdout.splitlines() == [f.stem], f"Resolved services differ in {f}"
        subprocess.run(["docker", "compose", "-f", str(f), "config", "--quiet"], check=True)
assert (root / "deploy/nginx/nginx.conf").is_file()
print("PASS: one service per YAML, required Dockerfiles, static deployment guard" + (" and Compose config" if args.compose else "; Docker config/runtime NOT RUN"))
