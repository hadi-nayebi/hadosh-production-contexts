THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 21/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T05:27:27Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (04:27–05:27 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 8 | 7 | 14 | 0 | 3 | 5 |
| graduation | ravi | 4 | 3 | 7 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 12 | 10 | 21 | 0 | 4 | 5 |

PARALLEL: claimed now 5 held by 5 named claimer(s) · distinct named claimers claiming in window 10 · peak concurrent active instances in window 9 (8 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 462
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 21 vs 5 ↑ · gap units 0 vs 0 = · starts 12 vs 7 ↑ · peak parallel 9 vs 11 ↓ — improved in 2/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 7 noema 14 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-PANEL-IMAGE (graduation) 7, PDF-LEGIBILITY (graduation) 6, PDF-FRESH-CHECK (graduation) 4, PDF-SEG-CONTEXT (graduation) 2, PDF-SEGMENT (graduation) 1, PDF-SEG-DRAFT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 5 | 5 | 9 | 0 |
| graduation | noema | 6 | 5 | 11 | 0 |
| graduation | ambiguous | 1 | 0 | 0 | 0 |
| graduation | unknown | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 9, Context wake 9, Production resp 8, Production wake 8, Reviews wake 1, TestB resp 6, TestB wake 11

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
