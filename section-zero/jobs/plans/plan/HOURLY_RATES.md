THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 30/h · gap/side-quest 9/h
# HOURLY RATES — generated 2026-12-17T06:58:10Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (05:58–06:58 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 5 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 17 | 17 | 16 | 0 | 17 | 0 |
| graduation | ravi | 10 | 8 | 14 | 1 | 1 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 27 | 25 | 30 | 1 | 18 | 1 |

DONE by type in window: PDF-SEGMENT (graduation) 6, PDF-SEG-CONTEXT (graduation) 5, PDF-PANEL-IMAGE (graduation) 5, PDF-SEG-DRAFT (graduation) 3, OPS-LANE-WAKEUP (graduation) 3, ASSET-ADOPT (graduation) 3, PDF-LEGIBILITY (graduation) 2, PDF-ASSEMBLE (graduation) 2, PDF-FRESH-CHECK (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 20 | 18 | 24 | 1 |
| graduation | noema | 5 | 5 | 5 | 0 |
| graduation | ambiguous | 2 | 2 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 10

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 9 units, 110 worker-min in window
- queueR373 batch-gate-rule21-mirror+r1438-1476 n-2377 10m
- objquest74 dashboard-correction+cal-claim-check+cross-review-oldest+d64 n-2378 15m
- queueR374 d64-star-maker-gate+drop33-truth+r1476 n-2379 10m
- objquest75 d64-real-shape-major+cal-cross-review-checks n-2380 15m
- queueR375 deviation-glossary-binding+261/429+r1476 n-2381 10m
- queueR376 hold-release-evidence-gate+r1476 n-2383 10m
- queueR377 lane-pair-duplicate-session-gate+r1487 n-2385 10m
- queueR378 a138-pages-chain-mint-gate+d61d57d55+r1492 n-2387 10m
- objquest76 object-dashboard-drop34+d64-fix-prepared n-2389 20m
Proxy (lane TLDR files in window, NOT gap units): Context resp 12, Context wake 13, Execute resp 4, Execute wake 3, Forward resp 4, Forward wake 4, Learning resp 2, Learning wake 2, Production resp 12, Production wake 12, Reviews resp 2, Reviews wake 2, TestB resp 12, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
