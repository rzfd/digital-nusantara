# Current handoff — append on every completed work session
Date: 2026-12-04. Baseline: Street Life v0.7.2. Import preserves 14 runtime files/assets from the original ZIP by Git blob SHA. Historical README retained as BASELINE.md; new project documentation and initial portable smoke gate added. Active tech stack is frozen; future PlayCanvas migration gated. Repository public at import.

Verified during import: runtime blob hashes match original ZIP; node --check passed on all original JS. Browser HTTP test blocked by environment policy. New regression gate not executed during import. Historical Chromium results in BASELINE.md are not fresh results.

Next exact task: reproduce the orange vehicle on sidewalk in front of office; define actual road mask and vehicle footprint, implement lane clearance and test routes visually and geometrically. Do not replace map or switch engine. Run full baseline regression and save-origin tests in local/VPS environment before declaring fixed.

## Repository and skills cleanup — 2026-12-04
Base c48e1f4042f51ea47bd3bbb1469ef7948d04e26c. Structural commit f5560ba7f6b61b50ea46554a3f9ce86fd2b0ddd5. Runtime moved to web/, 16 canonical skills plus Claude discovery adapters; no gameplay logic, map geometry, asset bytes or engine migration. Index and artwork references updated; embedded sprites externalized to existing four PNGs. Offline build regenerated. Tests and deployment paths updated; use --directory web.
Evidence: locally transformed index, artwork and standalone hashes match uploaded Git blobs; six JS syntax checks pass; four sprite byte matches verified; system Chromium standalone startup, map and four sprite loads plus click target initialization passed without page errors. HTTP ERR_BLOCKED_BY_ADMINISTRATOR; full career, road footprint, origin persistence, FPS, agent discovery and new complete runner not verified. 
Next: P0 actual road mask/office vehicle overlap; load dn-traffic-engine, dn-world-builder and dn-browser-qa. Reorganization is not a gameplay bug fix.

## Continuous multi-model workflow
The owner clarified that agents will run in a repeated loop. Added LOOP_PROTOCOL.md, TASKS.json and read-only next_task.py; task statuses now come from the ledger, not this prose. Existing P0 road mask task remains TODO as DN-001. No gameplay code or stack changed. The actual provider rotation/runner is external and has not been configured or tested here. Use bounded iterations, checkpoints, two-attempt retry budget and explicit stop states.

## Impact-based testing — owner decision 2026-12-04
New features/fixes require only affected tests and dependent checks, not career restart/full replay per iteration. Added QA_WORKFLOW.md, 20 initial case IDs, append-only CSV result ledger and targeted verify.py flags. No gameplay changes; no current gameplay results invented. Full release matrix remains reserved for release/justified broad risk. Actual browser suite not rerun for this QA-policy change.

## Dockerization — owner decision 2026-12-04
Added independent deploy/compose/web-dev.yaml, web-prod.yaml and qa.yaml, one service per file and matching Dockerfiles, Nginx config, .dockerignore, sample environment variables and deployment layout guard. No gameplay logic or game engine changed. Docker Compose is now explicitly authorized for deployment; no real database/backend. Default loopback, explicit Tailscale option, QA one-shot and isolated. Added QA-080/081/082/083 to test catalog. Docker CLI/daemon unavailable in current environment; actual Compose config, image pull/build, service health and QA execution NOT RUN/BLOCKED until VPS validation. Do not restart unrelated services or deploy main automatically. Next gameplay task remains DN-001.

## Browser game skill expansion — 2026-12-04
Added 15 original browser-game skills and matching Claude adapters (31 canonical skills total), MODEL_EXECUTION.md with source map, concrete patterns, plan/review/checkpoint gates and SKILL_SOURCES.md with upstream reference mapping. No external plugin installed, no engine migration, no gameplay change. PlayCanvas remains GATED DN-008. Skill catalog and validator updated; actual discovery by each client and Python guard execution remain unverified. Next gameplay task DN-001; load relevant traffic, camera, world, game feel and QA skills, not entire catalog. No full gameplay regression for documentation-only change.

## Detailed subsystem recipes
Added SUBSYSTEM_PLAYBOOK.md for the original 16 skills: concrete state transitions, validation/failure cases, example fixtures and selective QA for networking, B2B, economy, resident life, datacenter, DevOps/SRE, cloud/security, save, visuals and handoff. Required relevant section via AGENTS.md and MODEL_EXECUTION.md. Docs-only, no game/runtime tests required; skill discovery and Python validator execution still unverified.

## Hermes worker priority — owner decision
OpenCode/DeepSeek first, Claude Code/Sonnet 5.5 high second, Codex third. Added HERMES_ORCHESTRATION.md and HERMES_WORKER_POLICY.json and linked AGENTS/LOOP_PROTOCOL. Policy only, not native plugin config; exact DeepSeek and Codex model IDs are unspecified, and host ACP sessions, effort, cancellation and failover remain untested. No gameplay, Docker or runtime changes; no full regression needed.

## E-commerce network operations — planned expansion (2026-12-05)
Owner suggested managing e-commerce networks. Added ECOMMERCE_NETWORK.md, queued DN-009/010/011 (existing contract id 11, no 13th contract), added planned QA-032/033/034; GDD and roadmap link the planned feature. Base 33ce8a213102b0afecd43a2c73737f7fca75fdf7, develop. No runtime, art, save schema, Docker or stack change. Ledger selection and unique test IDs validated locally from fetched text; full checkout unavailable for stack/skill guards; no gameplay tests run, no results appended. Next task remains DN-001; new work depends on DN-006 then sequential stages. No autonomous runner started.

## Cloud provider partnerships and advertising — planned expansion (2026-12-05)
Owner requested provider cooperation and ads. Interpreted ads as in-game marketing and optional simulated merchant ad serving, not real monetization. Added CLOUD_PARTNERS_ADS.md, DN-012/013/014/015 with dependencies, QA-035/036/042/043, and GDD/roadmap links. Base 4876a73fdec2b54cc994a20d96158b20e7b6eeff, develop. Existing E().cloud and contracts remain unchanged. Ledger selector and CSV unique IDs validated locally from fetched text. Full checkout not available, so stack/skill guards and gameplay tests not run; no fake results appended. No runtime, Docker, engine or save changes. P0 DN-001 remains next. No autonomous runner started.

## Long-term grinding — design target (2026-12-05)
Owner asked for very long progression. Added LONG_TERM_PROGRESSION.md, DN-016 scoped audit/pilot, QA-061 planned case and GDD/roadmap links. Proposed 400–600 active hours to national / 800–1,200 optional mastery; not measured, no guarantee or wall-clock gate. Base 35699b106d1c95e26aadd7b99ec8294fcf762b9f, develop. Ledger and CSV validated from fetched text. Full checkout absent; no stack/skill guards or gameplay test run, no fake TEST_RUNS rows. No runtime, existing saves, Docker or stack change. DN-001 remains next.

## Balancing-first priority — owner direction 2026-12-05
Reordered DN-016 to first P1 (requires DN-001/002/003); DN-006/007/012 depend on it so new gameplay modules wait. Added source-based baseline audit and pilot metrics to LONG_TERM_PROGRESSION.md; actual player timings not measured. Base 160d960292335e87cf9c09e8afdef9d4eebe9796; no code, economy constants, Docker, save or engine change. Validated ledger and selector from fetched text; no gameplay/stack/skill tests run because full checkout not present. P0 DN-001 remains next; DN-016 is not DONE.

## 3D asset production brief — owner direction 2026-12-05
Owner requested Blender 3D asset list, visible level upgrades and Git handoff. Added 112 stable model/kit/clip families in ASSET_3D_CATALOG.csv, ASSET_3D_UPGRADES.md with 16 upgrade families, modular production and GLB handoff; roadmap link. Assets are PLANNED; no delivered files asserted. Base 751f5d4c5adcd3a45c63850da0f3fb0837f0609e. Owner direction is full 3D eventually; DN-008 remains GATED pending reviewed migration plan, no engine/runtime or dependency change. No gameplay balancing, asset import or FPS test run; validated catalogue structure and unique IDs. Existing task order, stack and Docker unchanged.

## Blender P0 assets — batch 0 + 1 (ENV) — 2026-12-05
- Date / agent / branch / base: 2026-12-05, Claude Code (Opus 5.5) from the Blender design workspace, feature/blender-assets-p0 from origin/develop 2d569db.
- Scope (owner-approved): only P0 rows of ASSET_3D_CATALOG.csv; batch 0 style test house_small approved by owner after roof colour + eave revision; batch 1 = all ENV P0 rows. No web/, scripts/, deploy/ change; no engine integration (DN-008 still gated).
- Changed: assets-src/3d/ (pipeline scripts, README, INDEX.csv, 35 ENV asset folders: .blend/.glb/_preview.png/.meta.json), docs/ASSET_3D_CATALOG.csv ENV-001/002/004/005/008/009/012/013/014/015 PLANNED -> DELIVERED with family asset_path.
- Provenance: all geometry/textures generated by bpy/numpy scripts in assets-src/3d/scripts; no downloaded assets, no AI model generators.
- Commands: `blender --background --factory-startup --python assets-src/3d/scripts/dn_build.py -- <name>` per asset (via run_assets.sh), 35/35 OK, ~20 s each; `python assets-src/3d/scripts/dn_catalog.py --write --only ENV`; `python scripts/check_skills.py` PASS; `PYTHONUTF8=1 python scripts/check_stack.py` PASS (without PYTHONUTF8 the script fails on Windows cp1252 decode — environment issue, not changed).
- Evidence: per-asset isometric preview PNG + meta.json (bounds, tris, materials, textures, sockets). Tris: houses 506–1938, roads 52–116, trees 292–1830, largest file 3.4 MB; ENV total ~89 MB (no file > 25 MB, no LFS).
- Known issues / risks: GLB not imported/validated in PlayCanvas (orientation, scale, normals, UVs, pivots, alpha leaf cards); no browser frame-time measurement; textures are embedded per asset (no shared atlas yet) so repo grows ~2 MB per building; gang (sidewalk_alley v03) gutter extends 0.18 m below ground; road T/cross tiles have no centre dashes inside the junction tile.
- Blender crash note: exporting glTF from a freshly created scene (scenes.new + temp_override) crashed Blender 5.3 in BKE_base_eval_flags; exporter now runs on the active scene of a fresh headless process.
- Next exact task: batch 2 (NET P0 rows), then BIZ, VEH, NPC+ANIM; owner review of delivered previews before any PASS/APPROVED.

## Blender P0 assets — batch 2 (NET) — 2026-12-05
- Same branch/workflow as batch 0+1. 22 assets: fiber_pole, power_pole, odp_pole L1/L2/L3 (8/16/32 port), odc, olt L1-L5 (4/8/16/32 port, modular chassis), network_rack (42U with patch panel/switch/OLT/router/ODF/UPS), router L1-L5 (SOHO/SMB/Enterprise/Core/Backbone), ont, switch, fiber_cable (10 m span, sockets anchor_a/b), cable_spool, toolbox.
- Catalog NET-001/002/003/005/006/007/008/009/010/011/017/018 PLANNED -> DELIVERED. 22/22 headless builds OK (8-14 s each). Tris 38-568; rack devices use 19-inch width (0.483 m with ears), 1U = 44.5 mm.
- Known issues: rack devices are props (not interior kits); fiber_cable is a fixed 10 m span (game may scale X or draw procedural cable between sockets); not engine-validated.

## Blender P0 assets — batch 3 (BIZ) — 2026-12-05
- BIZ-001 isp_office, OFFICE family L1-L5: L1 ISP rumahan (house + yard sign + antenna mast, new), L2 ruko, L3 kantor kecil Nusantara Net (the office on the approved map), L4 3-storey regional IT building, L5 National HQ (2-storey podium + 9-storey tower, helipad, antenna mast, new). 5/5 headless builds OK; tris 1018-2842 (within 500-8000 large-building target).
- Catalog BIZ-001 PLANNED -> DELIVERED. Door/fiber/parking sockets are approximate placement anchors; footprint grows per level (L4 22x20 m, L5 38x39 m incl. plaza) — gameplay placement/clearance not validated.

## Blender P0 assets — batch 4 (VEH) — 2026-12-05
- 7 assets: tech_motor FLEET L1 (rear rack + toolbox + cable coil) and L2 (large logo box), resident_motor, private_car v01 white / v02 metallic grey / v03 older maroon sedan, isp_van FLEET L4. FLEET L3 pickup and L5 truck are not P0 rows and were not built.
- Vehicles rotated to face -Y (glTF +Z) like every other asset. Wheels split into `<name>_visual_wheel_*` with pivot on the axle; `socket_steer*` on front axles; motors also have `socket_seat`, `socket_rider_root` (character root for ride_motor clip) and `socket_rider_hands`. Right-hand drive: `socket_door_driver` on -X side.
- Catalog VEH-001/002/003/004 PLANNED -> DELIVERED. 7/7 builds OK; tris 362-1776. Not engine-validated (wheel spin axis = local X in Blender).

## Blender P0 assets — batch 5 (NPC + ANIM) — 2026-12-05
- 8 characters on one shared rig `dn_rig_human` (11 bones): technician, net_engineer, customer_service (STAFF L1 only), resident_man v01/v02, resident_woman v01 (hijab)/v02, merchant. 498-666 tris each, ~1.66-1.72 m tall. Each GLB carries 1 skin + 6 glTF animations (idle 48f, walk 24f, carry 24f, install_fiber 48f, repair_odp 48f, ride_motor 24f; 24 fps, loop, no root motion), verified by parsing the GLB JSON chunk. Sockets: hand_r, hand_l, head_top.
- 6 ANIM rows delivered as single-clip GLBs (technician model + one clip) with a 2x2 frame-grid preview. ride_motor: put character root on the motor's `socket_rider_root` (0, 0.18, 0) facing the same way; checked visually against the tech motor in a combined test render (hands near grips, approximate).
- Catalog NPC-001/002/009/011/012/014 and ANIM-001/002/007/008/009/012 PLANNED -> DELIVERED. With this batch all 39 P0 rows are DELIVERED (owner review pending; nothing marked PASS/APPROVED).
- Known issues: blocky stylised proportions (box limbs, no fingers/face rig); STAFF L2-L5 tiers not built; animation blending, foot sliding and walk speed (~1.3 m/s intended) not engine-validated; ride_motor hand/grip contact approximate.
- Next exact task: owner review of P0 previews (assets-src/3d/**/_preview.png) and an engine import test (PlayCanvas, gated under DN-008) before any PASS; P1/P2 rows wait for owner request.

## Blender P1 ENV kit — 2026-12-06
- Date / agent / branch / base: 2026-12-06, Claude Code (Opus 5.5) from the Blender design workspace, feature/blender-assets-p0 on top of ce9a3e7.
- Scope (owner request 2026-12-06 "kerjain kit lingkungan P1"): only ENV-003 house_modern, ENV-006 mushola, ENV-007 balai_rw, ENV-010 bridge, ENV-011 river_modular, ENV-016 field_lot. Other P1/P2 rows untouched. No web/, scripts/, deploy/ change; no engine integration (DN-008 still gated).
- Changed: assets-src/3d/scripts/dn_kits_env_p1.py (new builders), dn_registry_p1.py (registrations, hooked from dn_build.py), lib/air_kampung.py (copy of the design-workspace water texture baker, generic bake()), README.md (P1 grid notes), INDEX.csv, 12 asset folders under assets-src/3d/env/{house_modern,mushola,balai_rw,bridge,river_modular,field_lot}/; docs/ASSET_3D_CATALOG.csv the 6 rows above PLANNED -> DELIVERED (verified by diff: exactly 6 rows changed).
- Assets: house_modern v01 1-storey minimalist (grey gable roof, flat carport canopy), v02 2-storey (flat roof + parapet, upper floor over carport, water tank), v03 tropical modern (wide terracotta hip roof, stone cladding, glass sliding door, wooden pergola carport); mushola 8x8 m (existing design-library builder); balai_rw 11x7.5 m open hall with chairs, freestanding name sign and flag pole; bridge v01 concrete road bridge for the 8 m road tile (16 m span, dash pattern aligned with road tiles), v02 pedestrian suspension bridge for the 2 m gang; river_modular v01 straight / v02 bend (-Y -> +X) / v03 T confluence; field_lot v01 sawah (4 paddy plots, dykes, concrete irrigation channel, scarecrow), v02 empty lot (dry grass, rubble, boundary stakes, "TANAH DIJUAL" sign, no phone number).
- Grid: river, bridge and field tiles are 16 x 16 m (2 x 2 road tiles), pivot at tile centre, z = 0 = ground. River water level z = -0.40, identical bank profile on every tile edge, random ripple/streak detail faded out within 1.8 m of the edge so tiles join; no collider on river/empty lot (mark as non-walkable / buildable in the game grid). Bridges sit on river v01 with the same origin.
- Provenance: all geometry/textures generated by bpy/numpy scripts; no downloaded assets, no AI model generators.
- Commands: `bash assets-src/3d/scripts/run_assets.sh dn_env_river_modular dn_env_bridge dn_env_field_lot dn_env_balai_rw dn_env_mushola dn_env_house_modern` 12/12 OK (rivers ~60 s, others 9-13 s); `python assets-src/3d/scripts/dn_catalog.py --write --only ENV`; `python scripts/check_skills.py` PASS; `PYTHONUTF8=1 python scripts/check_stack.py` PASS.
- Evidence: per-asset preview PNG + meta.json. Tris: houses 390-802, mushola 2376, balai 2414, bridges 960/1440, rivers 2050, field lots 194/1928. Largest file 3.6 MB; new files ~47 MB total (no file > 25 MB, no LFS).
- Fixed during build: preview shadow catcher at z = 0 hid sub-ground surfaces (river/sawah/bridge piers) -> per-asset preview lowers the catcher; grass tuft colliders (`grass_collider.001` names) were merged into the empty-lot visual -> removed in the builder.
- Known issues / risks: water texture is baked per tile (static; flow animation needs an engine shader/flow-map); river tile grass edge does not yet match a game base-ground texture (not defined); T confluence with a 10 m wide river leaves only small corner banks; GLBs not imported/validated in PlayCanvas; no browser frame-time measurement; lib/air_kampung.textures() needs the design-only analisis_reference module (bake() used here does not).
- Revision 2026-12-06 (owner: narrower tributary, add waves): river tiles now meander (S-curve, offset and slope zero at tile edges), banks get an analytic wavy offset faded to zero 3 m from the edge, water gets dashed wave crests across the flow (highlight + normal + roughness). v03 tributary narrowed to ~5 m water (distance scaled x2); new v04 = straight narrow creek (~5 m) that mates with the v03 west edge (ENV-011 now 4 variants, target was 3). Rebuilt 4/4 OK (~60 s each). Seam check: chained layout render (v04-v04-v03-v01-v02-v01 + both bridges) shows no visible joins (design workspace renders/p1_sungai_layout.png, not committed).
- Width tiers 2026-12-06 (owner approved "boleh" to the proposed progression kampung -> kelurahan -> kota): river v05 transition creek ~5 m -> river ~10 m (16 m tile); v06 transition river ~10 m -> big river ~22 m (32 x 32 m tile = 4 x 4 road tiles) with a concrete weir (water drops -0.40 -> -1.20 m, foam downstream); v07 big river with sloped concrete revetment (talud), inspection path, pipe railing, drain outlets (32 m tile); bridge v03 = 32 m road bridge with 2 piers for v07 (bridge_road generalised: v01 GLB unchanged, meta gains piers_x_m). Builds OK: v05 56 s, v06 191 s, v07 189 s, bridge v03 12 s; tris v06 4248, v07 1486, bridge v03 1888. Chained progression render v04 -> v05 -> v01 -> v06 -> v07 with all 3 bridges joins without visible seams (design workspace renders/p1_sungai_berurut.png, not committed). ENV-011 now 7 variants, ENV-010 3 variants.
- Known: 32 m tiles need a 4 x 4 road-tile slot in the game grid; v06 waterfall face points downstream (+Y) so it is hidden from the default camera unless the tile is rotated; weir/foam static.
- Next exact task: owner review of the 17 P1 previews before any PASS/APPROVED; remaining P1/P2 rows wait for owner request.

## Blender remaining P1/P2 rows — 2026-12-06 (in progress)
- Owner request 2026-12-06 "gas bikin semuanya": build every remaining PLANNED P1/P2 row, batch by batch, one commit per batch, same branch feature/blender-assets-p0. Builders: assets-src/3d/scripts/dn_kits_p1_*.py, registry dn_registry_p2.py (hooked from dn_build.py). All brands fictional (NUSA / NUSANTARA NET); no real logos, QR codes or bank data.
- Batch 6 BIZ+ADS: coffee_shop, minimarket, school (design-library sekolah), clinic (design-library klinik; lib/build_properti.py synced with the design workspace freestanding-sign fix), bank_branch, logistics_warehouse, qris_pos (random-square pattern, not a QR), ADS L1-L5 (ECOM-009 spanduk/billboard, ECOM-010 LED/dual digital/giant LED), promo_booth. 13/13 builds OK. Fixed: painted metal sheet made non-metallic (shaded side rendered black); warehouse office block offset 6 cm (coplanar wall z-fight rendered black).
- Batch 7 NET: odp_wall (ODP L1 wall), fiber_terminal, manhole, microwave_antenna, repeater, TOWER L1-L5 (12 m pole, 20 m monopole, 30 m lattice = design-library bts_tower, 42 m lattice, 52 m backbone hub). 10/10 builds OK; tris 108-5212.
- Batch 8 VEH: pickup (FLEET L3), angkot (route sign fictional), ambulance (emissive light bar), logistics_truck (FLEET L5 truk instalasi: flatbed, folded crane, 2 cable drums), courier_car (NUSA EKSPRES), city_bus 12 m (TRANS NUSANTARA, doors on the left). Built facing +X then rotated to -Y with dn_kits_veh._finish_vehicle (wheels split, pivots on axles, steer sockets). 6/6 OK; tris 1812-3032. Push note: one push failed with a transient 'remote end hung up'; a plain retry succeeded.
- Next exact task: remaining batches (NPC+ANIM, DC, BIZ P2 + ECOM P2), then owner review of previews before any PASS/APPROVED.

## Session template
- Date / agent / branch / base commit:
- User request / accepted scope:
- Changed files and reason:
- Decisions and approval references:
- Selected case IDs / impact rationale / skipped scopes:
- Commands run / exact pass-fail-blocked results / run ID:
- Visual evidence paths / viewport / FPS evidence:
- Known regressions / remaining risks:
- Next exact task / commit:
