# DASH-TREND-SPAWNS-AUTO-1844 — row 8695, 2026-12-14 02:17–02:23 EST

Automation already live; missing planted gate added. collect.py
trajectories() v84 derives hidden_files/tldr/trend_spawns.json from
dashboard spawns.json trend| rows every collect (one writer, no manual
transcription). Verified exact: derived 97 rows == trend_spawns rows,
queried_at equal (2026-12-14 02:14:22).

Added to goal tldr/dash/trend_gate.py (outside plans/, local goal file):
check_spawns() — age>30 min or rows<90 REFUSED, wired into the default
gate; --check-spawns standalone; --planted-test plants a 31-min-stale copy.

Two consecutive snapshots: 02:16:54 stale.workers=false
workers_age_min=2.8; 02:22:17 stale.workers=false workers_age_min=0.3
(spawns auto-refreshed between, no manual step).

consumer-check: python3 ~/workspace/goals/section-zero-polish-through-language-space/tldr/dash/trend_gate.py --check-spawns
ok: trend_spawns fresh age_min=1.6 rows=97 stale.workers=false
planted-test: planted stale (31m): REFUSED age_min=31.0 >30 rows=97; real ok

STATS new_items=1 sourced_items=4 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS:
1. Auto-writer exact: derived 97 rows == trend_spawns rows, queried_at equal — src: spawns.json vs trend_spawns.json compared this run
2. Two consecutive snapshots fresh (2.8m, 0.3m, stale.workers=false) — src: dashboard snapshot.json 02:16:54 + 02:22:17
3. Planted 31m stale refused by gate — src: trend_gate.py --planted-test output above
4. Consumer check passes fresh — src: trend_gate.py --check-spawns output above
