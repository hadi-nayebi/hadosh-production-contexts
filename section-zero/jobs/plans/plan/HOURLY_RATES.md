THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 8/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-19T18:25:14Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (17:25–18:25 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 1 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 6 | 6 | 5 | 0 | 0 | 0 |
| graduation | ravi | 4 | 4 | 3 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 10 | 10 | 8 | 0 | 0 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 10 · peak concurrent active instances in window 4 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 590
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 8 vs 3 ↑ · gap units 0 vs 0 = · starts 10 vs 4 ↑ · peak parallel 4 vs 2 ↑ — improved in 3/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 3 noema 5 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-SEG-CONTEXT (graduation) 8

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 6 | 6 | 5 | 0 |
| graduation | noema | 4 | 4 | 3 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 16, Context wake 16, Execute wake 2, Forward wake 4, Production resp 18, Production wake 19, TestB resp 18, TestB wake 18

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
