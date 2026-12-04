"""Build offline standalone from canonical modular files; never edit generated output."""
from pathlib import Path
import base64
import re

root = Path(__file__).resolve().parents[1]
html = (root / "index.html").read_text(encoding="utf-8")
css = (root / "style.css").read_text(encoding="utf-8")
html = html.replace('<link rel="stylesheet" href="style.css">', '<style>' + css + '</style>')
for name in ("game", "artwork", "expansion", "workspace", "life", "business"):
    js = (root / (name + ".js")).read_text(encoding="utf-8")
    if name == "artwork":
        for asset, mime in [("kampung.webp", "image/webp")] + [(f"car-{i}.png", "image/png") for i in range(4)]:
            uri = "data:" + mime + ";base64," + base64.b64encode((root / asset).read_bytes()).decode("ascii")
            js = re.sub(r"(['\"])" + re.escape(asset) + r"\1", lambda m: m[1] + uri + m[1], js)
    tag = '<script src="' + name + '.js"></script>'
    assert tag in html, f"missing script tag: {name}"
    html = html.replace(tag, '<script>' + js + '</script>')
assert '<link rel="stylesheet" href="style.css">' not in html
(root / "standalone.html").write_text(html, encoding="utf-8")
print("Built standalone.html")
