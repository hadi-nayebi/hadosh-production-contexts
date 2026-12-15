# GATE-REVIEW-STAGEQUEUED-1813 producer report
STATS: claimed=1 done=1 gaps_closed=1 json_writes=0 flipped=1 reviewed=4 minted=1
CLAIMS:
- Row 56954: lane_queue claim-review skips done-unreviewed rows whose id is in STAGE_QUEUE.jsonl (spool queued, not landed), named reason; cause 41691 claimed for review 18:14 queue=2 rem unit-05 890128d2 != spool cee7bfa8.
- Planted --test-review-claim exit0 CLAIMREVIEW-STAGEQUEUED PASS (queued skipped, drained handed out); live dry-run backlog0.
- Reviews flipped eff-yes: 41651 rem=spool 890128d2, 55444 rem 4f540de8, 37757 rem=spool 5adc25cb, 41691 partial queued.
- lane_queue --test PDF-PRIORITY FAIL pre-existing, untouched, named in row.
token GATE-REVIEW-STAGEQUEUED-1813
