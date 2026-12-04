# Browser game skill sources and mapping

These are upstream references, not installed plugins. Local skills are original adaptations of useful workflows for the locked Digital Nusantara stack. Some upstream defaults recommend Phaser, Three.js or React/Tailwind: they are not authorized here. Do not install external packages or execute upstream commands blindly. Before any vendor import review license, exact revision, dependency and compatibility.

| Previously discussed skill(s) | Canonical local route |
|---|---|
| game-studio, web-game-foundations | dn-project-lead, dn-web-game-foundations |
| sprite-pipeline, create-game-assets, imagegen | dn-sprite-asset-pipeline, dn-art-direction |
| game-ui-frontend, frontend-app-builder, frontend-design, game-ui-ux | dn-game-ui-frontend, dn-game-ui |
| camera-systems, input-systems | dn-camera-input, dn-world-builder |
| game-feel, physics-tuning | dn-game-feel, dn-traffic-engine |
| game-ai, dialogue-systems, behavior trees | dn-npc-ai, dn-community-life |
| procedural-gen, level-design | dn-procedural-world, dn-game-design-docs |
| performance-optimization | dn-game-browser-performance, dn-performance |
| shader-programming | dn-rendering-effects; actual shaders GATED |
| save-systems | dn-save-compatibility |
| audio-design | dn-audio-design |
| game-docs | dn-game-design-docs |
| game-playtest, frontend-testing-debugging | dn-game-playtest, dn-browser-qa |
| web-3d-asset-pipeline | dn-playcanvas-migration (GATED) |
| build-app, assemble-scene, light-scene, bake-lighting, load-assets, inspect-glb, calibrate-model, configure-animation, add-effects, reduce-draw-calls, verify-pixels, inspect-runtime, reuse-scripts, find-examples, apply-conventions, override-shader-chunks | dn-playcanvas-migration (GATED) |

Reference links: 
- https://github.com/openai/plugins/tree/main/plugins/game-studio
- https://github.com/openai/plugins/tree/main/plugins/build-web-apps
- https://github.com/anthropics/skills/tree/main/skills/frontend-design
- https://github.com/gamedev-skills/awesome-gamedev-agent-skills
- https://github.com/playcanvas/skills
- https://developer.playcanvas.com/user-manual/getting-started/use-playcanvas-skills/

Image generation requires an available image tool and a requested asset task; if unavailable, report the gap rather than invent art. No external plugin installation or PlayCanvas runtime is provisioned by this commit.
