# Section Zero dashboard — collector + history
- collect.py → snapshot.json (pushed to Space section-zero-dashboard via push_snapshot every 5 min by sz-dash-refresh)
- spawns.sql → spawns.json (Muse agent records) · HADI_OK.md (stretches Hadi approved, his words only)
- BACKLOG.md open problems · LOG.md run log · SPACE_VERSIONS.md page versions
- History: `git log --stat` here; mirror on GitHub branch muse/sz-dashboard (section-zero/dashboard/).
- Ship every change with `python3 ship.py "<area>: <change> — <why>"` (area: collector|page|job|data|docs).
- Rules: AGENTS.md "DASHBOARD = SWARM PIPELINE VIEW", "DYSLEXIA = PROGRESSIVE DISCLOSURE + VARIED TYPE".
