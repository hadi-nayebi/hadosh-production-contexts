# ESC-FM-MERGE-0400 — fm-status merge-reject (dispatcher worker, 2026-12-14 04:12 EST)

STATS: row 38117 claimed_by dispatcher dl04:30, flipped done-unreviewed 04:12 EST; files changed plans/context/jobguard.py + plans/context/tests/test_stamp_loss.py + jobs/ctx/38117.md + this report; test_stamp_loss.py 9/9 PASS exit 0; gaps_closed=0 json_writes=0.

CLAIMS:
- Hole reproduced pre-fix: base status done, local done updated 2026-12-13 22:20 EST, remote pending same updated -> merge_row returned status pending, because merge_fm's single-side-vs-base rule let the regression side win fm status.
- Fix in merge_fm (plans/context/jobguard.py): a `done` side whose `updated` is same-or-newer than a done-unreviewed/pending side (or dated while the other side is undated) wins status outright, checked before the base rules; symmetric local/theirs.
- Strictly newer pending still wins (deliberate reopen/redo after the done stamp), so legitimate flips back are not blocked.
- Planted cases in plans/context/tests/test_stamp_loss.py: F refuse done-same-updated vs pending, G refuse done-newer vs done-unreviewed, H pass strictly-newer pending reopens, I refuse symmetric remote-done vs local pending; body lines from both sides survive in each case.
- consumer-check: `python3 plans/context/tests/test_stamp_loss.py` (through branchsync.reconcile, the consumer feeding pusher plan_batch; merge_row also called by pusher.merge_moved) -> PASS A-I, RESULT ALL PASS 9/9, exit 0; py_compile jobguard.py + test OK.
