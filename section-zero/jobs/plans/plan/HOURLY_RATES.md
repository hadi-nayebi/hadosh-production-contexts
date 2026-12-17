THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 17/h · gap/side-quest 6/h
# HOURLY RATES — generated 2026-12-17T09:27:08Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (08:27–09:27 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 18 | 17 | 12 | 1 | 5 | 0 |
| graduation | ravi | 6 | 5 | 5 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 24 | 22 | 17 | 1 | 5 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 24 · peak concurrent active instances in window 5 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

DONE by type in window: PDF-LEGIBILITY (graduation) 8, PDF-PANEL-IMAGE (graduation) 4, PDF-ASSEMBLE (graduation) 4, PDF-SEG-CONTEXT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 6 | 5 | 5 | 0 |
| graduation | noema | 15 | 15 | 11 | 0 |
| graduation | ambiguous | 3 | 2 | 1 | 1 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 6 units, 65 worker-min in window
- queueR384 mintcrit-pass2-r1555-list n-2417 10m
- watchdog0318 wakeup-r1-stamp+raise10-audit n-2418 12m
- watchdog0333 panel-image-v10-render+d45d46-read n-2419 13m
- objquest91 critique-preempts n-2420 10m
- queueR385 mintcrit-pass2-r1567-list n-2423 10m
- objquest92 dashboard-drop38 n-2424 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 13, Context wake 14, Execute resp 4, Execute wake 9, Forward resp 7, Forward wake 7, Learning resp 4, Learning wake 4, Production resp 13, Production wake 13, Reviews resp 2, Reviews wake 2, TestB resp 14, TestB wake 14

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
