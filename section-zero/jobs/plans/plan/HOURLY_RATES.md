THROUGHPUT (last 60 min): production 1/h · graduation 11/h · gap/side-quest 14/h
# HOURLY RATES — generated 2026-12-17T08:21:25Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (07:21–08:21 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 1 | 1 | 1 | 0 | 0 | 0 |
| graduation | noema | 3 | 0 | 0 | 0 | 18 | 3 |
| graduation | ravi | 5 | 4 | 11 | 1 | 0 | 0 |
| **production total** | both | 1 | 1 | 1 | 0 | 0 | 0 |
| **graduation total** | both | 8 | 4 | 11 | 1 | 18 | 3 |

DONE by type in window: PDF-PANEL-IMAGE (graduation) 5, PDF-LEGIBILITY (graduation) 3, PDF-SEG-CONTEXT (production) 1, PDF-SEG-DRAFT (graduation) 1, PDF-FRESH-CHECK (graduation) 1, PDF-ASSEMBLE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 1 | 1 | 1 | 0 |
| graduation | ravi | 5 | 4 | 11 | 1 |
| graduation | noema | 1 | 0 | 0 | 0 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 14 units, 181 worker-min in window
- objquest81 check-types-w-font n-2402 20m
- objquest82 pdf-assemble-v14-caption-default n-2403 20m
- objquest83 pipeline-stale-fill-double-count n-2404 20m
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
Proxy (lane TLDR files in window, NOT gap units): Context resp 8, Context wake 8, Execute resp 1, Forward resp 1, Forward wake 1, Learning resp 1, Learning wake 1, Production resp 10, Production wake 10, TestB resp 9, TestB wake 9

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
