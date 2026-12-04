# Digital Nusantara — Business Expansion Edition v0.6

Browser-based integrated engineering tycoon, based on Engineering Edition v0.4. No npm dependency. Rendering remains Canvas 2D isometric + SVG/CSS.

## Run
Open `standalone.html` in a browser, or run `python3 -m http.server 8080` from this directory and open http://localhost:8080. The served version is preferable for browser local storage. Export/import JSON is available in the game.

## Play
- Career: begin with Rp5 million, survey homes, build distribution, connect fiber, activate service. 17 existing career contracts remain.
- Sandbox: Karier > Mulai sandbox IT replaces your current progress with an established RT/RW network and Rp30 million. Export save before changing modes.
- Warga & CS: unlocks automatically as a gameplay system after at least two active customers. New tickets are scheduled every 30–45 simulation seconds after the initial check; max 3 open/working tickets. Click the Warga & CS button (bottom left). A small exclamation mark on the map identifies an affected house. Click Lihat lokasi to focus the house.
- Inspect information and choose a response. A technician visit shares the construction job queue. A ticket can be extended once by 30 simulated seconds. Open tickets expire after 75 simulated seconds by default. Working tickets wait for technicians. Pause also pauses ticket time; speed affects time.
- Customer personalities, mood, company reputation, service quality, discount, outstanding balances and ticket history persist in state. Low mood reduces simulated revenue by 15%; promo discounts reduce individual recurring revenue by 20% for two in-game days. Billing events withhold accrued revenue rather than deducting it twice. Customer tab lets you collect outstanding debt after resolving the billing ticket.
- Eight events: local WiFi, gaming latency, overdue payment, competitor discount, actual outage, congestion, event hotspot, roadworks. Hotspot requires 25 Mbps headroom and active connection, shares crew queue, and pays Rp160,000 gross on success. Roadworks can trigger a feeder/power incident via the existing incident generator. Network complaints resolve automatically when the underlying condition clears.
- Drama toggle pauses new customer events, not existing tickets or normal infrastructure incidents. No actual competitor churn simulation yet. All dialogues and diagnostic data are fictional/simplified.

## Tests
`tests/community.py`: Chromium Playwright, all 8 event flows via UI with seeded scenarios and accelerated job completion, timeout, scheduled creation, JSON serialization; zero page errors. `tests/smoke.py`: existing sandbox career progression and 4 engineering incident drills; zero page errors. The tests use `set_content` and do not prove cross-session localStorage persistence. Full career from day 1, 3D migration, mobile, FPS benchmarks not covered. Test scripts expect `/usr/bin/chromium` and Python Playwright; adapt executable path on other machines.

## Business Expansion Edition v0.6
Adds 12 fictional B2B customers across UMKM, F&B, QRIS/POS, retail, logistics, education, healthcare, hospitality, banking and payment/e-commerce. Open **Bisnis B2B** in the bottom engineering toolbar. Peta opens the interactive schematic commercial district; click a building to select its contract. Career gates and the old residential progression remain. Existing saves gain a fresh B2B state automatically.

Survey a tender, choose FTTH/dedicated/dual access, purchase required simulated controls (VLAN segmentation, QoS, VPN, firewall, independent backup), schedule construction in the shared crew queue, set a unique VLAN and pass commissioning. FTTH depends on the assigned ODP; dedicated/dual access is abstracted. Active contracts consume shared uplink and, when applicable, managed application capacity. Revenue accrues only while healthy, with recurring operating costs and modeled SLA penalties. B2B complaints have telemetry, wrong-action costs, and queued repair; random events can be disabled, and each active contract has a manual training incident. Uplink upgrades to 2 and 5 Gbps and up to 8 DB nodes support expanded demand.

All rates, SLA percentages, fees, names, incidents and service requirements are fictional balancing values, not real procurement or banking/payment compliance requirements. QRIS is modeled as merchant POS connectivity and payment confirmation, not actual payment processing or QR issuance. Network controls are simplified state flags, not actual routers or firewalls. Map is schematic; construction animations on the old world use the office destination for B2B tasks. No 3D migration or performance benchmark.

`tests/business.py` checks all 12 tenders through the browser UI using sandbox plus seeded late-game infrastructure, accelerated technician jobs, two incident types, incorrect mitigation, overload, 2/5 Gbps upgrade, map selection, JSON serialization and zero page errors. It does not establish full career balance or persistent storage across sessions. Prior `smoke.py` and `community.py` remain available for regression tests.

## Artwork Edition
The approved Kampung Sukamaju illustration is now the interactive local map. The WebP is derived from that exact illustration, with baked HUD labels cleaned or covered by live labels. `artwork.js` maps 36 customer sites and 5 distribution points to image coordinates, routes visible cables over an approximate street graph, and draws moving vehicles and technician jobs. The base career, community, company, B2B and engineering modules are retained from v0.6. The local view is 2D artwork, not a 3D scene; cars and scenery in the original artwork are static, while additional traffic is animated. The city, national and business workspaces remain schematic. Two illustrated service buildings also serve as customer-site targets. Camera pan has additional margins to reach sites hidden by the HUD. `standalone.html` embeds all code and imagery; no external dependencies. For modular development run `python3 -m http.server 8080` from this directory. Smoke tested through Chromium set_content (file URL navigation is blocked by the test environment): map click, survey, ODP install/configuration, fiber, activation, zoom, and opening B2B. All other career modules were retained but not fully regression-tested in this build. Browser local storage availability depends on browser/origin; manual export/import remains available.


## Traffic patch
Vehicles use transparent cutouts from the map illustration. Traffic uses a constant projected speed and a lane offset; artwork still contains baked vehicles. All prior simulation logic remains unchanged.

## Street Life update (v0.7.2)
- Recalibrated seven road centerlines to the illustrated map; eight civilian cars use four closed, rounded circuits with left-side lane offsets and frame-time based acceleration/braking. Simplified yielding checks for nearby traffic.
- Technician vans follow only the projected road part of the route (not fiber drops or house interiors). They remain at the road-side endpoint during the work phase.
- Corrected several building/ODP anchors and replaced oversized house hit circles with tight polygons. Removed twelve baked car images by sampling adjacent pavement; previous label-removal blur remains in the artwork.
- Tested in Chromium with `python tests/streets.py` (requires Playwright and Chromium). Circuit continuity, lane offset, movement/pause, one road click, four roof clicks, ODP build/config, fiber installation and activation passed. Full career/B2B regression and FPS not re-run. Traffic is still sprite-based; not a full traffic or physics simulator, and technician return journeys are not simulated.
- Run `python3 -m http.server 8080` or open `standalone.html` directly. Existing game save key retained.
