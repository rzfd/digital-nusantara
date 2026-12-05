# Digital Nusantara — Blender asset catalog & upgrade levels

Owner direction: prepare original Blender assets for eventual full 3D isometric browser game, with visibly distinct upgrade tiers. Asset source is produced externally; this catalog is a production brief, not a claim that assets already exist. No modeling or engine migration in this commit. Existing gameplay, simulation, 17 career/12 B2B IDs, balancing-first direction, and save compatibility remain requirements. PlayCanvas is the existing approved target; DN-008 remains gated until reviewed migration plan and migration acceptance requirements are satisfied. Asset P0/P1/P2 below are art-production priorities, not the code TASKS priority.

## Machine-readable inventory
[ASSET_3D_CATALOG.csv](ASSET_3D_CATALOG.csv) lists 112 model/kit and animation families. Stable asset IDs; variants are starter targets per family, not a count of every upgrade mesh. Upgrade families link to this document; reuse shared source objects/materials/clips. Blank asset_path means no delivered file. Status PLANNED until actual .blend/.glb or clip delivery and review. Do not assign fake PASS or create placeholder assets as completed models.

| Priority | Production wave |
|---|---|
| P0 | Kampung playable vertical slice: terrain/roads, homes, warung, trees, ODP/fiber, office, technical props, traffic and technician/NPC basics |
| P1 | Business and engineering: larger offices and residences, clinics/banks/shops/schools, data center and NOC, equipment, transport, character work animations |
| P2 | National infrastructure: regional/national DC, partner cloud campus, larger buildings, e-commerce/fulfillment, ads, logistics, advanced modular upgrades |

## Upgrade tiers — visible geometry, not simply a color swap
| Upgrade family | L1 | L2 | L3 | L4 | L5 |
|---|---|---|---|---|---|
| OFFICE | ISP rumahan | Ruko | Kantor kecil | Gedung IT regional | National HQ |
| DC | Server room | Mini DC | Regional DC | Enterprise DC | Hyperscale DC |
| CLOUD | Private server | Private cloud | Hybrid cloud | Multi-cloud | National cloud |
| TOWER | Tiang sederhana | Menara kecil | Tower regional | Tower besar | Backbone hub |
| NOC | Meja monitoring | Ruang kecil | Operations center | NOC + SOC | National command center |
| WAREHOUSE | Gudang kecil | Regional warehouse | Fulfillment center | Automated warehouse | National logistics hub |
| ADS | Spanduk | Billboard | LED billboard | Digital advertising network | National ad platform |
| ODP | 8 port | 16 port | 32 port | — | — |
| OLT | 4 port | 8 port | 16 port | 32 port | Modular chassis |
| ROUTER | SOHO | SMB | Enterprise | Core | Backbone |
| SERVER | Mini PC | Tower | Rack-mounted | Blade | High-density cluster |
| STORAGE | HDD | NAS | SAN | All-flash | Distributed storage |
| UPS | Mini UPS | Tower UPS | Rack UPS | Industrial UPS | Redundant UPS |
| COOLING | Kipas | AC | Precision cooling | Hot/cold aisle | Liquid cooling |
| FLEET | Motor teknisi | Motor + box | Pickup | Van teknisi | Truk instalasi |
| STAFF | Junior | Associate | Engineer | Senior | Lead |

CLOUD/ADS and network capacity are primarily simulation/service tiers, not five physically separate buildings; use appropriate modular props, room upgrades and readable contextual status. STAFF tiers can use common rig with equipment/uniform/accessory changes, not forced taller character models. FLEET is a fleet procurement ladder, not a magical transform of an old vehicle. Non-player-owned scenery (houses/trees/road) uses variants and regional environment, not artificial player upgrades. Example internet access progression 100 Mbps → 500 Mbps → 1 Gbps → 10 Gbps → 100 Gbps is provisional game design, not a claim of balance or current implementation.

## World progression
Kampung → Kelurahan → Kecamatan → Kota → Metropolitan → Nasional. Each area introduces more varied customer needs, business contracts and infrastructure. Preserve Indonesian architectural identity, trees, terracotta roofs, natural river/grass, left-side traffic and neutral HUD. World and UI changes require actual reviewed browser visuals.

## Visual upgrade building recipe
- Base modular footprint + optional extension modules: additions such as floor stacks, AC/cooling, server room, antenna, genset, battery, security fence, solar panel and auxiliary buildings.
- Level-specific silhouette/accessories must remain readable from normal isometric zoom; avoid costly micro-detail that cannot be seen.
- Keep doors, parking, sidewalks, road margins, ODP anchors, cable sockets, vehicle/npc docking points and selection/collision bounds consistent. A footprint change requires valid placement/clearance in gameplay; no hidden overlaps. Use separate collision primitives and anchor metadata.
- Upgrades have real costs, resources, workforce, capacity and meaningful trade-offs; no free instant capacity or visual-only success. Exact capacity, price, duration, unlock criteria and economy must be measured in DN-016 and later scoped design; never code numbers blindly from this brief.

## Blender handoff standard (provisional production budgets)
- Maintain original editable .blend; export game-ready .glb; deliver textures/atlas dependencies and license/provenance notes. Use meters, consistent dimensions, ground-aligned pivot and positive scale. Apply transforms where appropriate; verify orientation in actual engine rather than assuming axes.
- Naming: dn_<category>_<slug>_l01_v01; use l00 for non-upgrade scenery, v01 etc for variants. Optional submesh naming: visual, collider, socket_fiber, socket_door, socket_parking; name LOD and animation clips consistently.
- Reuse materials and texture atlases; target 512–1024 px as starting budget. Stylized semi-realistic with restrained PBR and baked detail. Initial triangle targets: houses 500–2,000; large buildings 2,000–8,000; vehicles 1,000–3,000; characters 1,500–4,000. These are per-model planning estimates, not a guaranteed browser performance budget.
- Vehicles: separate wheels and steering pivots; character shared rig, idle/walk/run/sit/typing/phone/carry/install/repair/climb/rack work/ride clips. Keep clip loop/root-motion conventions consistent; locomotion driven by simulation.
- Include screenshot from isometric camera, bounds/dimensions, triangle count, texture dimensions, material count, variant/level, collider description, animation clip durations and known issues. Validate GLB import, scale, normals, UVs, orientation, pivots and animation in engine; measure browser frame time before locking LOD/instancing. 120 FPS remains a target subject to actual hardware measurement.
- Asset production can proceed now in parallel independently of code. Start P0 only; do not wait for all art or blindly build hundreds of levels. Preserve the stable 2D baseline until reviewed 3D vertical slice and save/performance/QA gates. Docker per-service YAML remains unchanged.
