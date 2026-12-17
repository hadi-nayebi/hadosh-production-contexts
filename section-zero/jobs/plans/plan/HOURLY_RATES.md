THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 5/h · gap/side-quest 19/h
# HOURLY RATES — generated 2026-12-17T08:00:04Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (07:00–08:00 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 1 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 1 | 2 | 0 | 16 | 2 |
| graduation | ravi | 6 | 6 | 3 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 8 | 7 | 5 | 0 | 16 | 2 |

DONE by type in window: PDF-SEG-DRAFT (graduation) 2, PDF-SEG-CONTEXT (graduation) 1, PDF-FRESH-CHECK (graduation) 1, PDF-ASSEMBLE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 6 | 6 | 3 | 0 |
| graduation | noema | 1 | 0 | 1 | 0 |
| graduation | ambiguous | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 19 units, 269 worker-min in window
- reservoir-verify production-reservoir-consumer-mint-on-empty n-2393 12m
- objquest77 object-dashboard-drop35+d64-verified n-2394 20m
- hadi-correction-0141 hadi-no-multi-day-plan-production-already-happening-pdf-focus+r1501 n-2395 6m
- objquest78 deviation-twin-bound+headline-262/431 n-2399 20m
- objquest79 pipeline-review-overdue-red-line n-2400 20m
- objquest80 mint-queue-gate-red-line n-2401 20m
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
Proxy (lane TLDR files in window, NOT gap units): Context resp 6, Context wake 7, Execute resp 1, Forward wake 1, Learning resp 1, Learning wake 2, Production resp 9, Production wake 9, TestB resp 8, TestB wake 8

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
