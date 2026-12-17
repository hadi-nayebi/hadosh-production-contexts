THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 28/h · gap/side-quest 10/h
# HOURLY RATES — generated 2026-12-17T06:27:32Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (05:27–06:27 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 9 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 17 | 15 | 9 | 0 | 11 | 1 |
| graduation | ravi | 13 | 13 | 19 | 1 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 30 | 28 | 28 | 1 | 11 | 1 |

DONE by type in window: PDF-SEG-DRAFT (graduation) 5, PDF-PANEL-IMAGE (graduation) 5, PDF-SEGMENT (graduation) 4, PDF-SEG-CONTEXT (graduation) 4, ASSET-ADOPT (graduation) 3, PDF-LEGIBILITY (graduation) 2, PDF-ASSEMBLE (graduation) 2, OPS-LANE-WAKEUP (graduation) 2, PDF-FRESH-CHECK (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 22 | 22 | 27 | 1 |
| graduation | noema | 5 | 4 | 0 | 0 |
| graduation | ambiguous | 2 | 2 | 1 | 0 |
| graduation | unknown | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 9

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 10 units, 125 worker-min in window
- queueR372 c173-adjudication+rehold+context-cal-reactivate+r1419-1437 n-2375 15m
- objquest73 c173-rehold+dashboard-drop33+pin-path-prefix-flaw+r1437 n-2376 20m
- queueR373 batch-gate-rule21-mirror+r1438-1476 n-2377 10m
- objquest74 dashboard-correction+cal-claim-check+cross-review-oldest+d64 n-2378 15m
- queueR374 d64-star-maker-gate+drop33-truth+r1476 n-2379 10m
- objquest75 d64-real-shape-major+cal-cross-review-checks n-2380 15m
- queueR375 deviation-glossary-binding+261/429+r1476 n-2381 10m
- queueR376 hold-release-evidence-gate+r1476 n-2383 10m
- queueR377 lane-pair-duplicate-session-gate+r1487 n-2385 10m
- queueR378 a138-pages-chain-mint-gate+d61d57d55+r1492 n-2387 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 18, Execute resp 4, Execute wake 4, Forward resp 3, Forward wake 3, Learning resp 2, Learning wake 2, Production resp 15, Production wake 15, Reviews resp 3, Reviews wake 3, TestB resp 16, TestB wake 17

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
