# Local and VPS development
Static game, client-side simulation, no server GPU or database. Separate dev and stable checkout. Baseline uses Python server with manual refresh; do not promise HMR. Keep server private, do not bind 0.0.0.0 unnecessarily.

```bash
git clone https://github.com/rzfd/digital-nusantara.git
cd digital-nusantara
git switch develop
python3 -m http.server 5173 --bind 127.0.0.1 --directory web
```
Local: http://localhost:5173. On a VPS either use SSH tunnel (`ssh -L 5173:127.0.0.1:5173 user@TAILSCALE_HOST`) or bind to Tailscale IP only:
```bash
python3 -m http.server 5173 --bind "$(tailscale ip -4)" --directory web
```
Access http://TAILSCALE_IP:5173. Ensure ACL/firewall permits only intended peers. Do not expose Python server publicly. Confirm free port and resource headroom. tmux is optional for keeping dev session alive; stop process when done.

Production: serve only the stable checkout's web/ directory with Nginx static site, HTTPS if public, no directory listing, no secret or save files in webroot. Use separate deployment directory and restrict served files to runtime assets. Do not deploy or restart existing VPS services without authorization. Backend unnecessary until scope changes. Browser rendering cost is on client; headless tests/coding agents consume VPS CPU/RAM. Do not claim resource usage without measurement.

Model switching: start agents in same repository root, read AGENTS.md and HANDOFF.md, use separate branches/worktrees for parallel tasks, avoid editing same files concurrently. Never pass provider secrets in source.

After reorganizing, restart the server with `--directory web` and keep the original host/port for origin-scoped saves. Never serve the entire repository.
