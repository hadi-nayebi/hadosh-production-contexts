# GATE-REVIEW-CLAIM-AT-MINT-1245 (row 50614, lane learning, L-803)

STATS: json_writes=0 gaps_closed=0 plan_ready=no rows_finished=1
CLAIMS:
- claimable() holds pending review-verdict rows naming targets (reviews_row / ctx/<row>.md / rows N/M / N/M) with live review_claimed_by <30m other lane; own-lane and GATE-family pass; stats held + overflow names hold.
- Mint check in lane_queue.py (rowmint.py untouched, out of scope): mint_review_target_block() + CLI check-review-targets <lane> <text> exit30 refused / exit0 pass.
- Planted REVIEW-TARGET-CLAIM-GATE: 49927-style teamwork row naming 6472+6784 learning-claimed 5m ago not claimable, mint+CLI refused; unclaimed/31m-expired/own-lane/GATE pass.
- Fixed pre-existing --test FAIL: DUPFM planted target "x" collided with UPDF-FIX-U99 stale check; unique dupfm-x.
consumer-check: python3 plans/context/lane_queue.py --test -> TEST PASS exit0; --test-review-claim PASS exit0; real check-review-targets teamwork 6472/6784 PASS 13:17 (claim 12:43, 34m expired per <30m spec)
