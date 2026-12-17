THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 19/h · gap/side-quest 4/h
# HOURLY RATES — generated 2026-12-17T09:47:57Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (08:47–09:47 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 13 | 12 | 14 | 0 | 4 | 0 |
| graduation | ravi | 12 | 10 | 5 | 0 | 2 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 25 | 22 | 19 | 0 | 6 | 1 |

PARALLEL: claimed now 1 held by 1 named claimer(s) · distinct named claimers claiming in window 25 · peak concurrent active instances in window 4 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

DONE by type in window: PDF-ASSEMBLE (graduation) 8, PDF-PANEL-IMAGE (graduation) 4, PDF-LEGIBILITY (graduation) 4, PDF-SEGMENT (graduation) 2, PDF-SEG-CONTEXT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 12 | 10 | 5 | 0 |
| graduation | noema | 12 | 12 | 13 | 0 |
| graduation | ambiguous | 1 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 4 units, 40 worker-min in window
- queueR385 mintcrit-pass2-r1567-list n-2423 10m
- objquest92 dashboard-drop38 n-2424 10m
- queueR386 mintcrit-pass2-pending-ravi-rounds n-2428 10m
- queueR387 mintcrit-pass2-raise10-u6-ravi-r4 n-2430 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 11, Execute resp 9, Execute wake 9, Forward resp 6, Forward wake 7, Learning resp 2, Learning wake 4, Production resp 10, Production wake 10, Reviews resp 4, Reviews wake 4, TestB resp 10, TestB wake 11

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
