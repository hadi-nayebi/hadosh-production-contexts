THROUGHPUT (last 60 min): production 1/h · graduation 18/h · gap/side-quest 7/h
# HOURLY RATES — generated 2026-12-17T09:05:10Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (08:05–09:05 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 0 | 1 | 1 | 0 | 0 | 0 |
| graduation | noema | 14 | 12 | 6 | 1 | 10 | 0 |
| graduation | ravi | 4 | 2 | 12 | 1 | 2 | 2 |
| **production total** | both | 0 | 1 | 1 | 0 | 0 | 0 |
| **graduation total** | both | 18 | 14 | 18 | 2 | 12 | 2 |

PARALLEL: claimed now 2 held by 2 named claimer(s) · distinct named claimers claiming in window 18 · peak concurrent active instances in window 5 (8 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

DONE by type in window: PDF-PANEL-IMAGE (graduation) 8, PDF-LEGIBILITY (graduation) 7, PDF-SEG-CONTEXT (production) 1, PDF-SEG-CONTEXT (graduation) 1, PDF-ASSEMBLE (graduation) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 0 | 1 | 1 | 0 |
| graduation | ravi | 4 | 2 | 12 | 1 |
| graduation | noema | 10 | 10 | 5 | 0 |
| graduation | ambiguous | 4 | 2 | 1 | 1 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 7 units, 75 worker-min in window
- objquest90 dashboard-drop37 n-2416 10m
- queueR384 mintcrit-pass2-r1555-list n-2417 10m
- watchdog0318 wakeup-r1-stamp+raise10-audit n-2418 12m
- watchdog0333 panel-image-v10-render+d45d46-read n-2419 13m
- objquest91 critique-preempts n-2420 10m
- queueR385 mintcrit-pass2-r1567-list n-2423 10m
- objquest92 dashboard-drop38 n-2424 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 15, Context wake 16, Execute resp 5, Execute wake 6, Forward resp 3, Forward wake 7, Learning resp 4, Learning wake 5, Production resp 16, Production wake 16, Reviews resp 3, Reviews wake 3, TestB resp 16, TestB wake 16

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
