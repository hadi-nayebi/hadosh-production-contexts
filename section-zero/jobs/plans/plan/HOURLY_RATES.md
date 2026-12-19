THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 0/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-19T06:21:30Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (05:21–06:21 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | ravi | 1 | 0 | 0 | 0 | 0 | 1 |
| **production total** | both | 1 | 0 | 0 | 0 | 0 | 1 |
| **graduation total** | both | 0 | 0 | 0 | 0 | 0 | 0 |

PARALLEL: claimed now 1 held by 1 named claimer(s) · distinct named claimers claiming in window 1 · peak concurrent active instances in window 1 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 569
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 0 vs 0 = · gap units 0 vs 0 = · starts 1 vs 0 ↑ · peak parallel 1 vs 0 ↑ — improved in 2/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 0 noema 0 · gap ravi 0 noema 0 unknown 0

DONE by type in window: none

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 17, Context wake 17, Execute wake 9, Forward wake 8, Learning wake 3, Production resp 18, Production wake 18, Reviews wake 2, TestB resp 16, TestB wake 17

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
