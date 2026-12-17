THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 25/h · gap/side-quest 9/h
# HOURLY RATES — generated 2026-12-17T06:23:50Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (05:23–06:23 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 9 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 15 | 13 | 6 | 0 | 13 | 1 |
| graduation | ravi | 13 | 15 | 19 | 1 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 28 | 28 | 25 | 1 | 13 | 1 |

DONE by type in window: PDF-SEG-DRAFT (graduation) 5, PDF-PANEL-IMAGE (graduation) 5, PDF-SEGMENT (graduation) 4, PDF-SEG-CONTEXT (graduation) 4, PDF-ASSEMBLE (graduation) 2, ASSET-ADOPT (graduation) 2, PDF-LEGIBILITY (graduation) 1, PDF-FRESH-CHECK (graduation) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 21 | 22 | 25 | 1 |
| graduation | noema | 4 | 4 | 0 | 0 |
| graduation | ambiguous | 2 | 2 | 0 | 0 |
| graduation | unknown | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 8

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 9 units, 115 worker-min in window
- queueR372 c173-adjudication+rehold+context-cal-reactivate+r1419-1437 n-2375 15m
- objquest73 c173-rehold+dashboard-drop33+pin-path-prefix-flaw+r1437 n-2376 20m
- queueR373 batch-gate-rule21-mirror+r1438-1476 n-2377 10m
- objquest74 dashboard-correction+cal-claim-check+cross-review-oldest+d64 n-2378 15m
- queueR374 d64-star-maker-gate+drop33-truth+r1476 n-2379 10m
- objquest75 d64-real-shape-major+cal-cross-review-checks n-2380 15m
- queueR375 deviation-glossary-binding+261/429+r1476 n-2381 10m
- queueR376 hold-release-evidence-gate+r1476 n-2383 10m
- queueR377 lane-pair-duplicate-session-gate+r1487 n-2385 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 17, Context wake 18, Execute resp 3, Execute wake 4, Forward resp 2, Forward wake 3, Learning wake 1, Production resp 15, Production wake 15, Reviews resp 2, Reviews wake 3, TestB resp 16, TestB wake 16

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
