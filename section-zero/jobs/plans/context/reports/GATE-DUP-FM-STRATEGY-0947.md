# GATE-DUP-FM-STRATEGY-0947 (row 48079, learning 2026-12-14 10:16 EST)
STATS: gaps_closed=0 json_writes=0
CLAIMS: lane_queue.parse freshest duplicate updated either order (DUP-FM-FRESHEST PASS); jobcommit dup_fm_keys exit31 (DUP-FM-GATE-TEST PASS); jobcommit --test PASS; strategy --test PASS; lane_queue --test overall FAIL pre-existing noema-claimable mismatch reproduced without dup rows.
consumer-check: python3 plans/context/lane_queue.py learning; python3 plans/context/jobcommit.py --test
