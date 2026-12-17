THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 12/h · gap/side-quest 12/h
# HOURLY RATES — generated 2026-12-17T07:30:54Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (06:30–07:30 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 5 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 4 | 3 | 9 | 0 | 10 | 1 |
| graduation | ravi | 8 | 7 | 3 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 12 | 10 | 12 | 0 | 11 | 1 |

DONE by type in window: PDF-SEGMENT (graduation) 4, PDF-SEG-CONTEXT (graduation) 3, PDF-SEG-DRAFT (graduation) 1, PDF-LEGIBILITY (graduation) 1, PDF-FRESH-CHECK (graduation) 1, PDF-ASSEMBLE (graduation) 1, ASSET-ADOPT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 8 | 8 | 5 | 0 |
| graduation | noema | 2 | 1 | 6 | 0 |
| graduation | ambiguous | 1 | 1 | 1 | 0 |
| graduation | unknown | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 12 units, 191 worker-min in window
- mintall-census pdf-mint-all-reservoir-census n-2390 8m
- queueR379 d64-one-sided-presence+r1492 n-2391 10m
- mintall-pdf pdf-reservoir-100-fills-hadi-0146 n-2392 15m
- reservoir-verify production-reservoir-consumer-mint-on-empty n-2393 12m
- objquest77 object-dashboard-drop35+d64-verified n-2394 20m
- hadi-correction-0141 hadi-no-multi-day-plan-production-already-happening-pdf-focus+r1501 n-2395 6m
- objquest78 deviation-twin-bound+headline-262/431 n-2399 20m
- objquest79 pipeline-review-overdue-red-line n-2400 20m
- objquest80 mint-queue-gate-red-line n-2401 20m
- objquest81 check-types-w-font n-2402 20m
- objquest82 pdf-assemble-v14-caption-default n-2403 20m
- objquest83 pipeline-stale-fill-double-count n-2404 20m
Proxy (lane TLDR files in window, NOT gap units): Context resp 8, Context wake 8, Execute resp 3, Forward resp 1, Forward wake 1, Learning wake 1, Production resp 11, Production wake 11, Reviews resp 1, Reviews wake 1, TestB resp 9, TestB wake 9

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
