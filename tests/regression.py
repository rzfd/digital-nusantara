"""Initial portable smoke gate. HTTP is default; standalone fallback does not test persistence."""
import functools
import http.server
import os
from pathlib import Path
import threading
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
ART = ROOT / "artifacts"
ART.mkdir(exist_ok=True)
mode = os.getenv("DN_TEST_MODE", "http")
assert mode in ("http", "standalone")
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT / "web"))
with http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler) as server:
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            options = {"headless": True}
            if os.getenv("CHROMIUM_EXECUTABLE"):
                options["executable_path"] = os.environ["CHROMIUM_EXECUTABLE"]
            browser = pw.chromium.launch(**options)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            if mode == "http":
                page.goto(f"http://127.0.0.1:{server.server_port}/index.html")
            else:
                page.set_content((ROOT / "web" / "standalone.html").read_text(encoding="utf-8"))
            page.wait_for_function("artImage.complete && artImage.naturalWidth && clickable.length>40")
            page.wait_for_timeout(500)
            page.screenshot(path=str(ART / "initial.png"))
            assert page.evaluate("trafficRoutes.length===4 && traffic.length===8")
            assert page.evaluate("trafficRoutes.every(t=>dist2(t.samples[0],t.samples.at(-1))<.01)")
            # The water must animate without painting over the bridge or banks.
            assert page.evaluate((ROOT / "tests/river.js").read_text())
            page.wait_for_function("artCars.every(im=>im.complete && im.naturalWidth)")
            assert page.evaluate((ROOT / "tests/map_bounds.js").read_text()) == 45
            for width, height in [(1360,1228),(390,844),(1920,800)]:
                page.set_viewport_size({"width":width, "height":height})
                page.wait_for_function("vw === innerWidth && vh === innerHeight")
                page.evaluate("zoom(.01);target.x=10000;target.y=-10000;draw()")
                covers = "cam.x<=.01 && cam.y<=.01 && cam.x+artW*cam.z>=vw-.01 && cam.y+artH*cam.z>=vh-.01"
                assert page.evaluate(covers)
                assert page.evaluate("target.x===(vw-artW*target.z)/2 && target.y===(vh-artH*target.z)/2")
                page.evaluate("zoom(10);target.x=-10000;target.y=10000;draw()")
                assert page.evaluate(covers)
            page.set_viewport_size({"width":1440,"height":900})
            page.evaluate("resize()")
            before = page.evaluate("traffic.map(t=>t.d)")
            page.wait_for_timeout(650)
            assert page.evaluate("traffic.map(t=>t.d)") != before
            page.evaluate("paused=true")
            page.wait_for_timeout(120)
            before = page.evaluate("traffic.map(t=>t.d)")
            page.wait_for_timeout(350)
            assert page.evaluate("traffic.map(t=>t.d)") == before
            page.evaluate("paused=false")
            def point(expr):
                coords = page.evaluate(f"(()=>{{let q=artPoint({expr});return [cam.x+q[0]*cam.z,cam.y+q[1]*cam.z]}})()")
                page.mouse.click(*coords)
                page.wait_for_timeout(80)
            point("[480,360]")
            assert page.evaluate('selected?.type!=="house"')
            for i in (0, 1, 3, 12):
                point(f"artHouses[{i}]")
                assert page.evaluate(f'selected?.type==="house"&&selected.id==={i}'), i
                page.locator('[data-action="survey"]').click()
            point("artCab[0]")
            assert page.evaluate('selected.type==="cab"&&selected.id===0')
            page.locator('[data-action="build"]').click()
            page.evaluate("s.jobs.forEach(j=>j.left=.01)")
            page.wait_for_function('s.cab[0].status==="ready"')
            page.locator('[data-action="configCab"]').click()
            point("artHouses[0]")
            page.locator('[data-action="connect"]').click()
            page.evaluate("s.jobs.forEach(j=>j.left=.01)")
            page.wait_for_function('s.houses[0].status==="wired"')
            page.locator('[data-action="activate"]').click()
            assert page.evaluate("active(0)")
            page.screenshot(path=str(ART / "connected.png"))
            page.locator("[data-biz-open]").click()
            assert page.evaluate("bizOpen")
            assert not errors, errors
            browser.close()
            print(f"PASS: {mode}, traffic continuity/pause, four hit targets, ODP, fiber, activation, B2B menu. Not full career/road-footprint/save coverage.")
    finally:
        server.shutdown()
