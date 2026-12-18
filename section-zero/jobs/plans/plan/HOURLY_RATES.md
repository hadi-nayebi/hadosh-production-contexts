THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 26/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T01:45:50Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (00:45–01:45 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 21 | 15 | 18 | 0 | 9 | 13 |
| graduation | ravi | 13 | 10 | 8 | 0 | 1 | 3 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 34 | 25 | 26 | 0 | 10 | 16 |

PARALLEL: claimed now 16 held by 16 named claimer(s) · distinct named claimers claiming in window 34 · peak concurrent active instances in window 16 (12 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 388

DONE by type in window: PDF-SEG-IMAGE (graduation) 6, PDF-SEG-DRAFT (graduation) 6, PDF-SEG-CONTEXT (graduation) 4, PDF-PANEL-IMAGE (graduation) 4, PDF-ASSEMBLE (graduation) 4, PDF-SEGMENT (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 19 | 15 | 16 | 0 |
| graduation | noema | 11 | 9 | 9 | 0 |
| graduation | ambiguous | 3 | 0 | 0 | 0 |
| graduation | unknown | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 7

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 13, Context wake 13, Production resp 12, Production wake 12, TestB resp 14, TestB wake 14

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
