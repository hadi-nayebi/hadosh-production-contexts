# GATE-STALE-REDO-0643 producer report (row 45806, 2026-12-14 07:17 EST, learn0713-1214)
STATS: new_items=1 sourced_items=1 gaps_closed=0 json_writes=0
CLAIMS:
1. plans/context/lane_queue.py stale_flag() exempts pending redo rows: redo_of fm naming a done original, or id ending -R with cause (L-751).
2. Planted test: VERIFY-REDO-1-R + VERIFY-REDO-2-R unflagged, VERIFY-DUP-2 (same target+beat, no redo_of) still STALE? — STALE-REDO-EXEMPT PASS, lane_queue.py --test TEST PASS exit0.
3. Live check: reviews queue rows 45145/45192/45239 show 0 STALE? after fix.
