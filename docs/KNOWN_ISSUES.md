# Known issues — baseline
1. P0: Cars occasionally overlap sidewalk/front of Kantor Nusantara Net; owner screenshot showed an orange car in the wrong position. Existing routes were calibrated manually, not validated against a true road mask. Add road mask plus footprint/clearance and verify at zoom; fix before new scenery.
2. P0: Artwork-based depth is flat; occlusion by houses/trees and pedestrian parking/walking not fully modeled.
3. Some cleaned labels/vehicles leave blur in artwork. Do not cover issues with new generic art.
4. 2.5D only; buildings/vegetation are baked into image, not movable 3D meshes. Later city/business/national map is schematic.
5. Full career from day one and all modules together have not been freshly regression-tested after v0.7.2. Persistent save and mobile/FPS are unverified.
6. Competitor offers exist; actual churn, technician leave, and broader business drama remain planned.
7. Separate approved landing artwork is not included in this import; do not substitute a different design without approval.
8. Existing UI still has green accents; owner requests natural environment and less green. Improve incrementally under visual contract, not wholesale redesign.
