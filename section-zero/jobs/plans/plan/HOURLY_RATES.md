THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 24/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T05:57:47Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (04:57–05:57 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 5 | 5 | 15 | 0 | 2 | 0 |
| graduation | ravi | 5 | 4 | 9 | 0 | 1 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 10 | 9 | 24 | 0 | 3 | 1 |

PARALLEL: claimed now 1 held by 1 named claimer(s) · distinct named claimers claiming in window 5 · peak concurrent active instances in window 12 (8 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 452
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 24 vs 2 ↑ · gap units 0 vs 0 = · starts 10 vs 13 ↓ · peak parallel 12 vs 13 ↓ — improved in 1/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 9 noema 15 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-PANEL-IMAGE (graduation) 7, PDF-LEGIBILITY (graduation) 6, PDF-FRESH-CHECK (graduation) 3, PDF-SEG-CONTEXT (graduation) 2, OPS-LANE-RESPOND (graduation) 2, PDF-SEGMENT (graduation) 1, PDF-SEG-DRAFT (graduation) 1, PDF-RAISE10 (graduation) 1, PDF-ASSEMBLE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 7 | 6 | 12 | 0 |
| graduation | noema | 3 | 3 | 11 | 0 |
| graduation | unknown | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 16, Context wake 16, Production resp 15, Production wake 15, TestB resp 15, TestB wake 15

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
