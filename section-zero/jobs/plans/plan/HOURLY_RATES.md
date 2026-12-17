THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 16/h · gap/side-quest 7/h
# HOURLY RATES — generated 2026-12-17T09:14:06Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (08:14–09:14 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 16 | 15 | 6 | 1 | 7 | 0 |
| graduation | ravi | 6 | 5 | 10 | 1 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 22 | 20 | 16 | 2 | 7 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 22 · peak concurrent active instances in window 5 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

DONE by type in window: PDF-PANEL-IMAGE (graduation) 7, PDF-LEGIBILITY (graduation) 5, PDF-ASSEMBLE (graduation) 2, PDF-SEG-CONTEXT (graduation) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 6 | 5 | 10 | 1 |
| graduation | noema | 13 | 13 | 5 | 0 |
| graduation | ambiguous | 3 | 2 | 1 | 1 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 7 units, 75 worker-min in window
- objquest90 dashboard-drop37 n-2416 10m
- queueR384 mintcrit-pass2-r1555-list n-2417 10m
- watchdog0318 wakeup-r1-stamp+raise10-audit n-2418 12m
- watchdog0333 panel-image-v10-render+d45d46-read n-2419 13m
- objquest91 critique-preempts n-2420 10m
- queueR385 mintcrit-pass2-r1567-list n-2423 10m
- objquest92 dashboard-drop38 n-2424 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 14, Context wake 16, Execute resp 5, Execute wake 8, Forward resp 6, Forward wake 8, Learning resp 5, Learning wake 5, Production resp 15, Production wake 15, Reviews resp 2, Reviews wake 2, TestB resp 15, TestB wake 15

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
