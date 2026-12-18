THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 13/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T05:14:55Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (04:14–05:14 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 11 | 8 | 8 | 0 | 0 | 5 |
| graduation | ravi | 4 | 3 | 5 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 15 | 11 | 13 | 0 | 1 | 5 |

PARALLEL: claimed now 5 held by 5 named claimer(s) · distinct named claimers claiming in window 14 · peak concurrent active instances in window 7 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 435
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 13 vs 5 ↑ · gap units 0 vs 0 = · starts 15 vs 10 ↑ · peak parallel 7 vs 10 ↓ — improved in 2/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 5 noema 8 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-PANEL-IMAGE (graduation) 5, PDF-FRESH-CHECK (graduation) 4, PDF-LEGIBILITY (graduation) 3, PDF-SEG-CONTEXT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 5 | 5 | 6 | 0 |
| graduation | noema | 8 | 6 | 7 | 0 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 5, Context wake 6, Production resp 3, Production wake 4, Reviews wake 1, TestB resp 6, TestB wake 8

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
