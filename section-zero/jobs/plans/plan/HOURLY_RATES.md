THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 6/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-19T09:14:57Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (08:14–09:14 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (plan/coverage.json 09:04Z); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 5 | 5 | 1 | 0 | 0 | 0 |
| graduation | ravi | 7 | 6 | 5 | 1 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 12 | 11 | 6 | 1 | 0 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 11 · peak concurrent active instances in window 3 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 572
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 6 vs 0 ↑ · gap units 0 vs 0 = · starts 12 vs 0 ↑ · peak parallel 3 vs 0 ↑ — improved in 3/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 5 noema 1 · gap ravi 0 noema 0 unknown 0

DONE by type in window: OPS-LANE-RESPOND (graduation) 3, OPS-LANE-WAKEUP (graduation) 2, PDF-RAISE10 (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 9 | 8 | 6 | 1 |
| graduation | noema | 3 | 3 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 18, Execute wake 18, Forward wake 16, Learning wake 5, Production resp 17, Production wake 17, Reviews wake 5, TestB resp 19, TestB wake 20

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
