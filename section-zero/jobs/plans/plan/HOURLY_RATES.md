THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 27/h · gap/side-quest 8/h
# HOURLY RATES — generated 2026-12-17T07:05:44Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (06:05–07:05 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 5 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 14 | 15 | 15 | 0 | 17 | 0 |
| graduation | ravi | 11 | 10 | 12 | 1 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 25 | 25 | 27 | 1 | 17 | 0 |

DONE by type in window: PDF-SEGMENT (graduation) 6, PDF-SEG-CONTEXT (graduation) 5, PDF-PANEL-IMAGE (graduation) 4, OPS-LANE-WAKEUP (graduation) 3, ASSET-ADOPT (graduation) 3, PDF-SEG-DRAFT (graduation) 2, PDF-LEGIBILITY (graduation) 2, PDF-ASSEMBLE (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 19 | 18 | 21 | 1 |
| graduation | noema | 5 | 5 | 5 | 0 |
| graduation | ambiguous | 1 | 2 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 8

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 8 units, 93 worker-min in window
- objquest75 d64-real-shape-major+cal-cross-review-checks n-2380 15m
- queueR375 deviation-glossary-binding+261/429+r1476 n-2381 10m
- queueR376 hold-release-evidence-gate+r1476 n-2383 10m
- queueR377 lane-pair-duplicate-session-gate+r1487 n-2385 10m
- queueR378 a138-pages-chain-mint-gate+d61d57d55+r1492 n-2387 10m
- objquest76 object-dashboard-drop34+d64-fix-prepared n-2389 20m
- mintall-census pdf-mint-all-reservoir-census n-2390 8m
- queueR379 d64-one-sided-presence+r1492 n-2391 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 11, Context wake 11, Execute resp 4, Execute wake 3, Forward resp 3, Forward wake 3, Learning resp 2, Learning wake 2, Production resp 12, Production wake 12, Reviews resp 2, Reviews wake 2, TestB resp 10, TestB wake 10

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
