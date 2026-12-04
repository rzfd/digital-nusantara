"""Validate canonical skill names and Claude adapters without dependencies."""
from pathlib import Path
import re
root = Path(__file__).resolve().parents[1]
canonical = {p.parent.name: p for p in (root / ".agents/skills").glob("*/SKILL.md")}
adapters = {p.parent.name: p for p in (root / ".claude/skills").glob("*/SKILL.md")}
expected = set(["dn-project-lead","dn-art-direction","dn-world-builder","dn-traffic-engine","dn-network-simulation","dn-b2b-industries","dn-company-economy","dn-community-life","dn-datacenter-simulation","dn-devops-sre","dn-cloud-security","dn-game-ui","dn-save-compatibility","dn-performance","dn-browser-qa","dn-release-handoff","dn-web-game-foundations","dn-sprite-asset-pipeline","dn-camera-input","dn-game-feel","dn-npc-ai","dn-procedural-world","dn-game-ui-frontend","dn-game-playtest","dn-audio-design","dn-game-design-docs","dn-rendering-effects","dn-playcanvas-migration","dn-docker-deployment","dn-game-browser-performance","dn-model-execution"])
assert set(canonical) == expected, "Missing or unexpected canonical skill"
assert set(adapters) == expected, "Claude adapter set differs from canonical"
for name, path in canonical.items():
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) and len(name) <= 64
    text = path.read_text(encoding="utf-8")
    meta = text.split("---", 2)[1]
    assert f"\nname: {name}\n" in meta and re.search(r"\ndescription: .+", meta)
    assert "AGENTS.md" in text and "HANDOFF.md" in text
    adapter = adapters[name].read_text(encoding="utf-8")
    assert adapter.split("---", 2)[1] == meta
    assert f".agents/skills/{name}/SKILL.md" in adapter
print(f"PASS: {len(canonical)} canonical skills and matching Claude adapters")
