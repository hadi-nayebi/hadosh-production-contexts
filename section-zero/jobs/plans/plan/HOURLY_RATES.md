THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 5/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T05:02:35Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (04:02–05:02 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 10 | 7 | 5 | 0 | 1 | 5 |
| graduation | ravi | 3 | 1 | 0 | 0 | 2 | 2 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 13 | 8 | 5 | 0 | 3 | 7 |

PARALLEL: claimed now 7 held by 7 named claimer(s) · distinct named claimers claiming in window 12 · peak concurrent active instances in window 7 (11 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 443
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 5 vs 5 = · gap units 0 vs 0 = · starts 13 vs 14 ↓ · peak parallel 7 vs 8 ↓ — improved in 0/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 0 noema 5 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-PANEL-IMAGE (graduation) 3, PDF-FRESH-CHECK (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 4 | 3 | 1 | 0 |
| graduation | noema | 7 | 5 | 4 | 0 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 2, Context wake 2, Production resp 2, Production wake 2, TestB resp 4, TestB wake 4

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
