THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 9/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T14:52:11Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (13:52–14:52 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 5 | 3 | 5 | 0 | 0 | 0 |
| graduation | ravi | 3 | 3 | 4 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 8 | 6 | 9 | 0 | 0 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 7 · peak concurrent active instances in window 3 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 523
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 9 vs 5 ↑ · gap units 0 vs 0 = · starts 8 vs 5 ↑ · peak parallel 3 vs 2 ↑ — improved in 3/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 4 noema 5 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-LEGIBILITY (graduation) 9

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 3 | 3 | 4 | 0 |
| graduation | noema | 5 | 3 | 5 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 17, Context wake 17, Execute wake 5, Forward wake 1, Production resp 17, Production wake 17, TestB resp 15, TestB wake 15

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
