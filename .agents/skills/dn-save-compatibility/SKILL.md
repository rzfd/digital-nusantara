---
name: dn-save-compatibility
description: Modify game state, autosave, import/export, serialization or career/sandbox switching.
---

# dn-save-compatibility

Follow root AGENTS.md and docs/TECH_STACK.md first. Read docs/HANDOFF.md before edits. All paths are repository-root relative. This skill does not authorize stack changes or production access.

## Workflow
Locate current save key/schema and persisted IDs before edits. Keep old IDs and defaults; request approval for versioned migration. Validate imported state before replacing good saves. Preserve mode-switch warning and JSON export/import. Test old/new saves, invalid input, round-trip and reload at real HTTP origin; standalone set_content does not prove persistence.

## Exit gate
Record changes and actual tests in docs/HANDOFF.md. Explicitly report failures, skipped checks and blockers. No unmeasured visual, performance or release claims.
