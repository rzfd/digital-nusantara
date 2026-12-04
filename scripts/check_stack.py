"""Fail on common stack drift in the current baseline; not a replacement for review."""
from pathlib import Path
import subprocess
import sys
root=Path(__file__).resolve().parents[1]
required=['index.html','style.css','game.js','artwork.js','expansion.js','workspace.js','life.js','business.js','kampung.webp','standalone.html','AGENTS.md','CLAUDE.md','docs/TECH_STACK.md','docs/HANDOFF.md','requirements-dev.txt']
forbidden=['package.json','package-lock.json','pnpm-lock.yaml','yarn.lock','bun.lock','bun.lockb','tsconfig.json','vite.config.js','vite.config.ts','next.config.js','next.config.ts','docker-compose.yml','compose.yml','compose.yaml']
errors=[f'Missing baseline file: {f}' for f in required if not (root/f).is_file()]
errors += [f'Unapproved stack file: {f}' for f in forbidden if (root/f).exists()]
if (root/'requirements-dev.txt').read_text().strip()!='playwright==1.57.0':errors.append('Dev dependency drift; requires approved change to tech stack and this guard')
if errors:
 print('\n'.join(errors));sys.exit(1)
for f in required:
 if f.endswith('.js'):subprocess.run(['node','--check',str(root/f)],check=True)
print('PASS: baseline stack guard and JS syntax. Review still required for dependencies or renderer changes.')
