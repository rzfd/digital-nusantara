"""Read-only task selection for bounded development iterations (Python stdlib)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "docs/TASKS.json").read_text(encoding="utf-8"))
assert data["schema_version"] == 1 and data["max_failed_attempts"] == 2
tasks = data["tasks"]
by_id = {t["id"]: t for t in tasks}
assert len(by_id) == len(tasks), "Duplicate task ID"
order = {"P0": 0, "P1": 1, "P2": 2, "GATED": 3}
for t in tasks:
    assert t["priority"] in order
    assert t["status"] in {"TODO", "IN_PROGRESS", "DONE", "BLOCKED", "GATED"}
    assert isinstance(t["attempts"], int) and t["attempts"] >= 0
    assert t["acceptance"] and t["skills"]
    assert all(d in by_id and d != t["id"] for d in t["requires"])
    if t["status"] == "DONE":
        assert t["evidence"], f"Missing completion evidence: {t['id']}"
    if t["status"] == "BLOCKED":
        assert t["blocker"], f"Missing blocker: {t['id']}"
    if t["status"] == "IN_PROGRESS":
        assert t["checkpoint"], f"Missing checkpoint: {t['id']}"
    if t["priority"] == "GATED":
        assert t["status"] == "GATED", "Owner approval must explicitly revise gated entry"
def visit(key, seen):
    assert key not in seen, f"Cyclic dependency: {key}"
    for d in by_id[key]["requires"]:
        visit(d, seen | {key})
for key in by_id:
    visit(key, set())
def ready(t):
    return (t["priority"] != "GATED" and t["attempts"] < data["max_failed_attempts"]
            and all(by_id[d]["status"] == "DONE" for d in t["requires"]))
active = [t for t in tasks if t["status"] == "IN_PROGRESS"]
if len(active) > 1:
    result = {"control": "STOP_ERROR", "reason": "Multiple active tasks: reconcile ledger before continuing", "task": None}
elif active and not ready(active[0]):
    result = {"control": "STOP_ERROR", "reason": "Active task dependencies/retry budget invalid; reconcile status", "task": active[0]}
else:
    pending = sorted((t for t in tasks if t["status"] == "TODO" and ready(t)), key=lambda t: order[t["priority"]])
    task = active[0] if active else (pending[0] if pending else None)
    if task:
        result = {"control": "CONTINUE_NEXT_ITERATION", "task": task}
    elif any(t["status"] in {"TODO", "BLOCKED"} for t in tasks):
        result = {"control": "WAITING_FOR_DEPENDENCY", "task": None}
    elif any(t["status"] == "GATED" for t in tasks):
        result = {"control": "NEEDS_OWNER_APPROVAL", "task": None}
    else:
        result = {"control": "QUEUE_EMPTY", "task": None}
print(json.dumps(result, indent=2))
