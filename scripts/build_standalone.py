"""Build deterministic offline HTML from the modular web runtime."""
from pathlib import Path
import base64
import re
import sys

web = Path(__file__).resolve().parents[1] / "web"
html = (web / "index.html").read_text(encoding="utf-8")
tag = '<link rel="stylesheet" href="styles/game.css">'
assert tag in html
html = html.replace(tag, "<style>" + (web / "styles/game.css").read_text(encoding="utf-8") + "</style>")
assets = [("assets/maps/kampung.webp", "image/webp")] + [(f"assets/vehicles/car-{i}.png", "image/png") for i in range(4)]
for path in ("src/core/game.js", "vendor/three/three-0.160.1.min.js", "src/world/equipment.js", "src/world/river.js", "src/world/artwork.js", "src/systems/expansion.js", "src/systems/workspace.js", "src/systems/life.js", "src/systems/business.js"):
    js = (web / path).read_text(encoding="utf-8")
    if path.startswith("vendor/three/"):
        license_text = (web / "vendor/three/LICENSE").read_text(encoding="utf-8")
        js = "/*!\n" + license_text + "*/\n" + js
    if path == "src/world/artwork.js":
        for asset, mime in assets:
            assert asset in js, f"missing asset reference: {asset}"
            js = js.replace(asset, "data:" + mime + ";base64," + base64.b64encode((web / asset).read_bytes()).decode("ascii"))
    tag = f'<script src="{path}"></script>'
    assert tag in html, f"missing script: {path}"
    html = html.replace(tag, "<script>" + js + "</script>")
assert not re.search(r'<script\s+src=', html)
target = web / "standalone.html"
if "--check" in sys.argv:
    assert target.read_bytes() == html.encode("utf-8"), "Standalone out of date; run python scripts/build_standalone.py"
    print("PASS: standalone matches modular source")
else:
    target.write_bytes(html.encode("utf-8"))
    print("Built web/standalone.html")
