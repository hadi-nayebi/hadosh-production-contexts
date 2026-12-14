# ESC-LIVE-PROMO-DIVERGE producer report (row 31722, 2026-12-14 01:51 EST)
STATS: new_items=2 sourced_items=2 gaps_closed=0 json_writes=0
CLAIMS:
1. plans/hq/ALLOCATION.md ALLOC-LIVE-PROMO-0151 decides canonical structure = live unit compartments; no merge/rebase/cherry-pick/fast-forward (live bd6daae vs staging c911876, 240/17, base cc698c6, 19 vs 24 fragments, measured 00:12 in row 31722); curated per-change live commits by main only, tool-capability merge dl 2026-12-14 04:00 EST, staging rebuild from live dl 2026-12-14 06:00 EST, both owner main.
2. plans/context/live_promote.py is the executable promotion gate (never GitHub/push); --selftest PASS 9 cases incl. 6 planted refusals; no-op manifest dry-run PASS on base bd6daae. Live branch untouched; first real curated change through gate still owed by main.
consumer-check: python3 plans/context/live_promote.py --selftest -> SELFTEST PASS 9 cases (noop + curated tool pass, 6 planted refusals exit 2); noop manifest check PASS exit 0
consumer: python3 plans/context/live_promote.py --selftest
