"""Run project checks; return nonzero on failed or blocked checks."""
import argparse
from pathlib import Path
import subprocess
import sys
root = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("--static", action="store_true", help="Only stack, skills and bundle; not gameplay")
args = parser.parse_args()
checks = [["scripts/check_stack.py"], ["scripts/check_skills.py"], ["scripts/build_standalone.py", "--check"]]
if not args.static:
    checks += [[f"tests/{name}.py"] for name in ("regression","engineering","business","community")]
failed = []
for check in checks:
    print("RUN:", " ".join(check), flush=True)
    if subprocess.run([sys.executable,*check],cwd=root).returncode:
        failed.append(" ".join(check))
if failed:
    print("FAILED/BLOCKED:", "; ".join(failed))
    sys.exit(1)
print("PASS:", "static checks only" if args.static else "available regression suite; not full release matrix")
