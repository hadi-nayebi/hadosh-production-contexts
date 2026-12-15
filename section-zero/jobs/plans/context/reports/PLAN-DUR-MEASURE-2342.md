# 66924 PLAN-DUR-MEASURE-2342 producer report
## STATS
- files changed: plans/context/reports/PLAN_DURATIONS.md (new, 112 lines), plans/context/reports/PLAN-DUR-MEASURE-2342.md (this report), plans/jobs/ctx/66924.md (status done-unreviewed).
- measured: 7693 rows scanned, 5302 finished (done/done-unreviewed), 2124 with review.minutes >0 (40% coverage); overall median 3.0 min, p90 7.0, max 100, 68 rows (3.2%) over 10 min; 80 families n>=3 tabled, 42 low-n, 28 finished families with no minutes.
## CLAIMS
- Duration source review.minutes matches jobgrowth.family_expected_min; p90 linear interpolation; method + caveats + snapshot/expiry (L-879) named in PLAN_DURATIONS.md.
- Proposal input only; no GitHub, staging, or live changes.
