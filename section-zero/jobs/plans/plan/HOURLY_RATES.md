THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 5/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T03:18:14Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (02:18–03:18 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 9 | 4 | 1 | 1 | 6 | 7 |
| graduation | ravi | 5 | 4 | 4 | 0 | 4 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 14 | 8 | 5 | 1 | 10 | 8 |

PARALLEL: claimed now 8 held by 8 named claimer(s) · distinct named claimers claiming in window 10 · peak concurrent active instances in window 9 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 413
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 5 vs 21 ↓ · gap units 0 vs 0 = · starts 14 vs 29 ↓ · peak parallel 9 vs 20 ↓ — improved in 0/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 4 noema 1 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-SEG-CONTEXT (graduation) 2, PDF-SEGMENT (graduation) 1, PDF-LEGIBILITY (graduation) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 6 | 5 | 4 | 1 |
| graduation | noema | 4 | 2 | 1 | 0 |
| graduation | ambiguous | 3 | 0 | 0 | 0 |
| graduation | unknown | 1 | 1 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 14, Context wake 14, Execute wake 1, Production resp 14, Production wake 15, TestB resp 15, TestB wake 15

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
