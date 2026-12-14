# ESC-FM-UNDATED-0440: undated done beats dated pending in merge_row (row 40211, dl 05:10)

STATS: pre-fix planted J/K/L FAIL (9/12: J/K status pending, L done-unreviewed) and direct merge_row probe pending both ways; post-fix test_stamp_loss.py RESULT ALL PASS 12/12 exit 0, case H dated-newer pending still reopens dated done.

CLAIMS:
- plans/context/jobguard.py merge_fm: `_done_wins(done_t, other_t)` — terminal done wins vs pending/done-unreviewed unless the other side is strictly newer and both sides are dated; undated done beats dated pending/done-unreviewed in both directions (planted J local, K remote, L done-unreviewed in plans/context/tests/test_stamp_loss.py).
- consumer-check: `python3 plans/context/tests/test_stamp_loss.py` (branchsync.reconcile -> jobguard.merge_row, the branchsync/pusher consumer path) -> PASS A-L, RESULT ALL PASS 12/12.
- Reviewer check: rerun that test; J/K/L status done, H status pending.
