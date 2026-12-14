# GATE-DL-QUEUE-HEAD-1744 producer report (row 56526, teamwork audit131 2026-12-14 17:50 EST)
STATS: new_items=1 sourced_items=1 gaps_closed=1 json_writes=0
CLAIMS:
1. lane_queue.py priority_key sorts pending rows due<=30m/past first (deadline_of, any id, earliest dl) in every lane queue; before, dispatcher head10 was T0 locks, 55444/55564 dl17:45 + 41451..41571 dl18:00 absent.
2. Planted DL-QUEUE-HEAD PASS (DASH-DUE-1 leads claimable(dispatcher), TX-REOWNED-FAR does not); OVERFLOW-DEADLINE PASS; full --test FAIL only pre-existing PDF-PRIORITY/APPLY-PRIORITY.
3. Live dispatcher head after fix: 52807,55444,53289,41451,41491,41531,41571,39691.
