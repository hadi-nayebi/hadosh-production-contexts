# GATE-REVIEW-ALLOC-0113 producer report (row 33618, 2026-12-14 01:49 EST)
STATS: new_items=2 sourced_items=2 gaps_closed=0 json_writes=0
CLAIMS:
1. plans/context/strategy.py review_eligible_by_lane counts done-unreviewed rows per reviewer lane excluding producer lane/owner/claimer, no-target and live-claim rows (lane_queue._review_skip_reason); measure() publishes review_eligible to STRATEGY.json/NUMBERS.json and --dry prints it.
2. review_alloc zeroes dispatcher_review_slots when dispatcher eligible=0 and action names taker lanes (reviews/context/...); planted --test PASS: all-dispatcher backlog 5 -> dispatcher eligible 0 slots 0 action names reviews+context; +1 context row -> dispatcher eligible 1 slots 2.
consumer: python3 plans/context/strategy.py --dry shows review-eligible per lane.
