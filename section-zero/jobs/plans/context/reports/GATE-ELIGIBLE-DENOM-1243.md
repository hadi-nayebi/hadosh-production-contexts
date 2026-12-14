# GATE-ELIGIBLE-DENOM-1243 (row 50708, lane learning)

STATS: json_writes=0 gaps_closed=0 plan_ready=no rows_finished=1
CLAIMS:
- strategy.py review-eligible denominator == claim-review handed set on same tree/instant: review_eligible() delegates to review_eligible_by_lane (divergent import-failure fallback removed), measure() passes its `now` (was None).
- decide() keeps review_alloc alloc: review_lanes no longer printed None beside eligible>0, learning/teamwork share-zeroing preserved, duplicate REVIEW-ALLOC action removed (cap action only 0<eligible<want); review_alloc takers named reviews/context/... canonical.
- Planted ELIGIBLE-DENOM-1243 in strategy --test: temp tree producer dispatcher x5 + noema x3 + frozen B042 + no-target + live-claimed; eligible == real lane_queue.claim_review_detailed(dry_run) handed per lane {context:8,learning:8,reviews:8,noema:5,teamwork:8,dispatcher:3} PASS.
consumer-check: python3 plans/context/strategy.py --test -> STRATEGY-TEST PASS exit0; live same-tree 13:16 EST backlog5 eligible {context:2,learning:2,reviews:2,noema:1,teamwork:2,dispatcher:0} == handed equal=True; strategy --dry eligible reviews2 lanes [context,learning,reviews,teamwork,noema]; claim-review reviews --dry-run would claim 2 backlog5.
