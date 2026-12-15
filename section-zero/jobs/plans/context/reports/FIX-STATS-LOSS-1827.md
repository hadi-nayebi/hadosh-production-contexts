# FIX-STATS-LOSS-1827 — producer report (row 57749)

## STATS
stats_rows_old 2377
stats_rows_new 2421
planted_exit 1
jobstats_exit 0
json_total 7528
reviewed 2261
effective 1950

## CLAIMS
- Root cause: plans/jobs/ctx/56018.md (C3-CARRY-C23-1713) fm `review:` empty, verdict prose/top-level only, so jobviews regeneration dropped its STATS row and REFUSED anonymously; jobstats.py swallowed the refusal exit.
- Structured 19-field review block restored verbatim from plans/context/STATS.csv source row into 56018.md (dashboard sz-dash-refresh 17:31-17:33, ok3/wrong0, effective yes).
- plans/context/jobviews.py REFUSING now names owner/row/file per lost STATS row; plans/context/jobstats.py prints REFUSED exit + stale-views warning when regen fails.
- Planted lost row (fake STATS row FIX-STATS-LOSS-1827): exit 1, REFUSING ... ['FIX-STATS-LOSS-1827 (owner=learning row=57749 file=plans/jobs/ctx/57749.md)']; STATS restored after plant.
consumer-check: python3 plans/context/jobstats.py --json
- output (views forced stale): exit 0, 'views stale >15m -> regenerating via jobviews.py', 'STATS rows: old 2377 new 2421', 'wrote both views', no REFUSING; C3-CARRY-C23-1713 row present verbatim in regenerated STATS.csv; json total 7528 reviewed 2261 effective 1950.
