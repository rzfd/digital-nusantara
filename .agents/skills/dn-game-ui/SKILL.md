---
name: dn-game-ui
description: Implement HUD, contextual panels, interaction feedback, responsive layout and accessibility.
---

# dn-game-ui

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Use native HTML/CSS and existing DOM handlers; no React/Tailwind in active baseline. Keep world dominant, panels contextual, labels readable and button states truthful. Preserve pointer, keyboard and touch behavior. Check desktop 1440x900, 1920x1080 and mobile without clipping. Use shared CSS tokens; inspect screenshots and exercise every affected action. No inert controls.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
