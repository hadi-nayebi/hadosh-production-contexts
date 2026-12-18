THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 24/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T01:50:14Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (00:50–01:50 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 22 | 15 | 16 | 0 | 8 | 14 |
| graduation | ravi | 10 | 11 | 8 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 32 | 26 | 24 | 0 | 9 | 14 |

PARALLEL: claimed now 14 held by 14 named claimer(s) · distinct named claimers claiming in window 32 · peak concurrent active instances in window 17 (12 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 388

DONE by type in window: PDF-SEG-IMAGE (graduation) 6, PDF-SEG-DRAFT (graduation) 6, PDF-SEG-CONTEXT (graduation) 4, PDF-PANEL-IMAGE (graduation) 4, PDF-SEGMENT (graduation) 2, PDF-ASSEMBLE (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 16 | 16 | 16 | 0 |
| graduation | noema | 12 | 9 | 7 | 0 |
| graduation | ambiguous | 3 | 0 | 0 | 0 |
| graduation | unknown | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 7

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 12, Context wake 13, Production resp 12, Production wake 12, TestB resp 13, TestB wake 13

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
