# ESC-QUEUE-REGEN-0240 producer report (row 34646, 2026-12-14 02:42 EST)
STATS: NOEMA_NEXT regen 02:42, 12 rows, grep -c 20308 = 0, skipped held=1 frozen=2; backlog 35 total / 34 flippable (frozen 1 + settled 0); FLIPPABLE-BACKLOG PASS, STRATEGY-TEST PASS.
CLAIMS:
- noema_next.py _dead now skips HELD waiting_for rows and any beat RANGE touching frozen B041-B048 (20308 beat B037-B048 leaked via exact-beat check at #4 in 02:30 regen); regenerated hq/NOEMA_NEXT.md has 20308 absent, #4 now 21675 SKEL-U05-CAPTION-KEYS. Source: grep -c 20308 plans/hq/NOEMA_NEXT.md = 0.
- strategy.py flippable_backlog() reports non-frozen (lane_queue._frozen_beat, ranges count), non-settled (fm effective/verdict/settled or HELD) backlog separately in STRATEGY.json, STRATEGY.md, NUMBERS.json and stdout; review_mode still keys on total backlog. Planted test in strategy.py --test: FLIPPABLE-BACKLOG PASS {'backlog_flippable': 1, 'backlog_frozen': 2, 'backlog_settled': 2}.
- STRATEGY.json regen shows both numbers: backlog 35, backlog_flippable 34, backlog_frozen 1, backlog_settled 0, review NORMAL.
