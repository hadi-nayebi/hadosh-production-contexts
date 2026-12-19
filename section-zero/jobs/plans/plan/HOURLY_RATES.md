THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 10/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-19T09:34:20Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (08:34–09:34 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (plan/coverage.json 09:24Z); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 5 | 5 | 5 | 0 | 0 | 0 |
| graduation | ravi | 6 | 5 | 5 | 1 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 11 | 10 | 10 | 1 | 0 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 10 · peak concurrent active instances in window 3 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 573
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 10 vs 0 ↑ · gap units 0 vs 0 = · starts 11 vs 1 ↑ · peak parallel 3 vs 1 ↑ — improved in 3/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 5 noema 5 · gap ravi 0 noema 0 unknown 0

DONE by type in window: OPS-LANE-WAKEUP (graduation) 4, OPS-LANE-RESPOND (graduation) 4, PDF-RAISE10 (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 8 | 7 | 7 | 1 |
| graduation | noema | 3 | 3 | 3 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 19, Context wake 19, Execute wake 17, Forward wake 18, Learning wake 6, Production resp 20, Production wake 20, Reviews wake 5, TestB resp 20, TestB wake 20

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
