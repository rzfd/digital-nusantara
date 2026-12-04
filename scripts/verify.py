"""Impact-based checks. Default is static only; full suite is explicit."""
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import time
import uuid

root = Path(__file__).resolve().parents[1]
scopes = ("world", "traffic", "network", "ui", "engineering", "business", "community", "save", "performance")
checks = {
    "QA-001": ("static", ["scripts/check_stack.py"]),
    "QA-002": ("static", ["scripts/check_skills.py"]),
    "QA-003": ("static", ["scripts/build_standalone.py", "--check"]),
    "QA-010": ("world,traffic,network,ui", ["tests/regression.py"]),
    "QA-020": ("engineering", ["tests/engineering.py"]),
    "QA-030": ("business", ["tests/business.py"]),
    "QA-040": ("community", ["tests/community.py"]),
}
p = argparse.ArgumentParser(description=__doc__)
mode = p.add_mutually_exclusive_group()
mode.add_argument("--static", action="store_true")
mode.add_argument("--full", action="store_true", help="Explicit release/broad regression only")
mode.add_argument("--scope", nargs="+", choices=scopes)
mode.add_argument("--case", nargs="+", choices=tuple(checks), help="Select exact existing automated cases")
p.add_argument("--task", default="UNASSIGNED")
p.add_argument("--agent", default="manual")
p.add_argument("--plan", action="store_true", help="Show selection; do not execute or log")
p.add_argument("--record", action="store_true", help="Append actual run results to tracked CSV")
p.add_argument("--timeout", type=int, default=180)
args = p.parse_args()
if args.timeout < 1:
    p.error("timeout must be positive")
if args.record and args.task == "UNASSIGNED":
    p.error("--record requires --task")
chosen = {"QA-001", "QA-002", "QA-003"}
if args.full:
    chosen.update(checks)
elif args.scope:
    chosen.update(k for k, (tags, _) in checks.items() if set(tags.split(",")) & set(args.scope))
elif args.case:
    chosen.update(args.case)
for k in checks:
    if k in chosen:
        print(k, " ".join(checks[k][1]), flush=True)
if args.scope and set(args.scope) & {"save", "performance"}:
    print("NOTE: save/performance need dedicated manual or new focused cases; no existing automatic case certifies them.")
if args.plan:
    sys.exit(0)
def git(*a):
    r = subprocess.run(["git", *a], cwd=root, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "UNKNOWN"
base = git("rev-parse", "HEAD")
dirty = git("status", "--porcelain")
worktree = "UNKNOWN" if dirty == "UNKNOWN" else ("DIRTY" if dirty else "CLEAN")
run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
logdir = root / "artifacts" / "qa" / run_id
logdir.mkdir(parents=True, exist_ok=True)
rows = []
failed = False
for key, (scope, cmd) in checks.items():
    if key not in chosen:
        continue
    start = time.monotonic()
    status, note = "FAIL", ""
    try:
        proc = subprocess.run([sys.executable, *cmd], cwd=root, capture_output=True, text=True, errors="replace", timeout=args.timeout)
        output = proc.stdout + "\n" + proc.stderr
        status = "PASS" if proc.returncode == 0 else "FAIL"
        note = f"exit={proc.returncode}"
        if proc.returncode and any(x in output for x in ("ERR_BLOCKED_BY_ADMINISTRATOR", "No module named 'playwright'", "Executable doesn't exist", "Host system is missing dependencies")):
            status, note = "BLOCKED", "Environment failure; see log"
    except subprocess.TimeoutExpired as err:
        def as_text(v):
            return v.decode(errors="replace") if isinstance(v, bytes) else (v or "")
        output = as_text(err.stdout) + "\n" + as_text(err.stderr)
        status, note = "BLOCKED", "Execution timeout; inspect before retry"
    except OSError as err:
        output, status, note = str(err), "BLOCKED", "Cannot execute check"
    evidence = logdir / (key + ".txt")
    evidence.write_text(output, encoding="utf-8")
    # Capture the existing regression mode; standalone is not real-origin persistence.
    if key == "QA-010":
        import os
        note += "; DN_TEST_MODE=" + os.getenv("DN_TEST_MODE", "http")
    rows.append([run_id, datetime.now(timezone.utc).isoformat(), args.task, args.agent, base, worktree, key, scope, status, round(time.monotonic()-start, 2), str(evidence.relative_to(root)), note])
    failed |= status != "PASS"
    print(key, status, note, flush=True)
if args.record:
    with (root / "docs/qa/TEST_RUNS.csv").open("a", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rows)
print("Selected checks only; unselected and manual cases are NOT RUN. No full release certification.")
sys.exit(1 if failed else 0)
