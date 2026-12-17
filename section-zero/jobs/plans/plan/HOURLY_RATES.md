THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 6/h · gap/side-quest 2/h
# HOURLY RATES — generated 2026-12-17T05:53:36Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (04:53–05:53 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 9 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 1 | 0 | 0 | 0 | 24 | 0 |
| graduation | ravi | 23 | 22 | 6 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 24 | 22 | 6 | 0 | 24 | 0 |

DONE by type in window: PDF-SEGMENT (graduation) 2, PDF-SEG-CONTEXT (graduation) 2, PDF-ASSEMBLE (graduation) 1, ASSET-ADOPT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 24 | 22 | 6 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 2 units, 55 worker-min in window
- queueR333 pdf-focus-asset-adopt-slot-exit-c173-release-evidence+r1415-1418 n-2372 25m
- objquest33 cal-chain-current-versions+panel-v9-fills+drop32+r1424-1431 n-2374 30m
Proxy (lane TLDR files in window, NOT gap units): Context resp 15, Context wake 15, Production resp 14, Production wake 14, TestB resp 12, TestB wake 13

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
