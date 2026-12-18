THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 25/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T01:16:51Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (00:16–01:16 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 23 | 16 | 17 | 1 | 18 | 11 |
| graduation | ravi | 8 | 8 | 8 | 0 | 3 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 31 | 24 | 25 | 1 | 21 | 11 |

PARALLEL: claimed now 11 held by 11 named claimer(s) · distinct named claimers claiming in window 31 · peak concurrent active instances in window 17 (7 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 381

DONE by type in window: PDF-ASSEMBLE (graduation) 5, PDF-SEG-DRAFT (graduation) 4, PDF-PANEL-IMAGE (graduation) 4, PDF-LEGIBILITY (graduation) 4, PDF-SEG-IMAGE (graduation) 3, PDF-SEG-CONTEXT (graduation) 3, PDF-SEGMENT (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 17 | 14 | 16 | 0 |
| graduation | noema | 11 | 9 | 9 | 1 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
| graduation | unknown | 1 | 1 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 10

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 13, Context wake 13, Execute wake 1, Production resp 10, Production wake 10, TestB resp 12, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
