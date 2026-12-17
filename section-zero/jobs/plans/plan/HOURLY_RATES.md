THROUGHPUT (last 60 min): production 1/h · graduation 14/h · gap/side-quest 13/h
# HOURLY RATES — generated 2026-12-17T08:32:06Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (07:32–08:32 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 1 | 1 | 1 | 0 | 0 | 0 |
| graduation | noema | 1 | 0 | 0 | 0 | 21 | 3 |
| graduation | ravi | 5 | 4 | 14 | 1 | 0 | 0 |
| **production total** | both | 1 | 1 | 1 | 0 | 0 | 0 |
| **graduation total** | both | 6 | 4 | 14 | 1 | 21 | 3 |

PARALLEL: claimed now 3 held by 3 named claimer(s) · distinct named claimers claiming in window 6 · peak concurrent active instances in window 11 (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

DONE by type in window: PDF-LEGIBILITY (graduation) 6, PDF-PANEL-IMAGE (graduation) 5, PDF-SEG-CONTEXT (production) 1, PDF-SEG-DRAFT (graduation) 1, PDF-ASSEMBLE (graduation) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 1 | 1 | 1 | 0 |
| graduation | ravi | 5 | 4 | 14 | 1 |
| graduation | ambiguous | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 13 units, 141 worker-min in window
- objquest84 object-dashboard-drop36 n-2405 15m
- lanepickup1 cal-first-test-lane-picker+r1500 n-2406 10m
- objquest85 pipeline-pickup-funnel n-2407 12m
- queueR380 a138-mint-holes-empty-pages-dup-segment n-2408 10m
- objquest86 mint-queue-repin n-2409 12m
- queueR381 d45-evidence-read-design-log n-2410 10m
- objquest87 pipeline-funnel-production n-2411 12m
- queueR382 workclaim-slug-traversal-gate n-2412 10m
- objquest88 pipeline-funnel-pending n-2413 10m
- queueR383 nested-missing-placeholder-gate n-2414 10m
- objquest89 pipeline-singleton n-2415 10m
- objquest90 dashboard-drop37 n-2416 10m
- queueR384 mintcrit-pass2-r1555-list n-2417 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 11, Execute resp 1, Forward resp 2, Forward wake 3, Learning resp 1, Learning wake 1, Production resp 12, Production wake 12, TestB resp 11, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
