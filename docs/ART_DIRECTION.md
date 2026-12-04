# Visual contract
The approved local playable artwork is `web/assets/maps/kampung.webp` (1536 × 1024, derived from the owner-approved Indonesian kampung illustration). Preserve its natural detailed trees, grass, river, streets, terracotta roofs, warm lighting and perspective. This is the visual baseline, not an instruction to bake interactive HUDs into a picture.

## UI
World first, compact contextual HUD, restrained neutral charcoal/slate surfaces, warm off-white text, muted mint for success only, amber/red for actionable issues. Do not cover the map with panels or apply a green color wash. No generic AI slop: no excessive neon, gradients, pills, glass blur, identical card grids, oversized icons or unrelated visual styles. Maintain readable hierarchy. Landing page future reference: approved dark cinematic Digital Nusantara artwork, not a SaaS site; original separate landing image is not included in this baseline import.

## Map and motion
Single canonical map-coordinate system, one camera transform, accurate polygon hit targets and independent road geometry. Cars should match isometric perspective and sprite direction, speed and scale. Never use flat rectangles as vehicles. Actual road-surface mask, lane clearance, building/sidewalk exclusion, continuous arcs, left-side traffic, stop/yield behavior and frame-rate-independent motion. Validate both center and full sprite footprint; no driving across front steps/grass. Technician parks on legal roadside location and walks to destination when that feature exists. Separate fiber routes from vehicle routes. Depth-sort or use occlusion masks when assets permit. Do not fake full 3D or claim all collision/occlusion is implemented.

## Acceptance
Real browser captures at standard and maximum zoom; check intersections, office frontage, every house target, map edges, road turns, water and tree quality. For animation inspect consecutive frames or video, not a single screenshot. No visual regression merely to satisfy a unit test. Asset changes need documented provenance and owner review.
