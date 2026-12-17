THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 16/h · gap/side-quest 10/h
# HOURLY RATES — generated 2026-12-17T07:23:10Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (06:23–07:23 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 5 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 6 | 7 | 13 | 0 | 11 | 0 |
| graduation | ravi | 8 | 7 | 3 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 14 | 14 | 16 | 0 | 11 | 0 |

DONE by type in window: PDF-SEGMENT (graduation) 4, PDF-SEG-CONTEXT (graduation) 4, PDF-LEGIBILITY (graduation) 2, OPS-LANE-WAKEUP (graduation) 2, ASSET-ADOPT (graduation) 2, PDF-SEG-DRAFT (graduation) 1, PDF-ASSEMBLE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 11 | 11 | 8 | 0 |
| graduation | noema | 2 | 2 | 6 | 0 |
| graduation | ambiguous | 1 | 1 | 2 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 3

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 10 units, 151 worker-min in window
- objquest76 object-dashboard-drop34+d64-fix-prepared n-2389 20m
- mintall-census pdf-mint-all-reservoir-census n-2390 8m
- queueR379 d64-one-sided-presence+r1492 n-2391 10m
- mintall-pdf pdf-reservoir-100-fills-hadi-0146 n-2392 15m
- reservoir-verify production-reservoir-consumer-mint-on-empty n-2393 12m
- objquest77 object-dashboard-drop35+d64-verified n-2394 20m
- hadi-correction-0141 hadi-no-multi-day-plan-production-already-happening-pdf-focus+r1501 n-2395 6m
- objquest78 deviation-twin-bound+headline-262/431 n-2399 20m
- objquest79 pipeline-review-overdue-red-line n-2400 20m
- objquest80 mint-queue-gate-red-line n-2401 20m
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 10, Forward resp 1, Forward wake 1, Learning resp 1, Learning wake 1, Production resp 11, Production wake 11, Reviews resp 1, Reviews wake 1, TestB resp 10, TestB wake 10

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
