THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 5/h · gap/side-quest 5/h
# HOURLY RATES — generated 2026-12-17T04:42:54Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (03:42–04:42 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 1 | 1 | 0 | 0 | 1 |
| graduation | ravi | 3 | 3 | 4 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 5 | 4 | 5 | 0 | 0 | 1 |

DONE by type in window: ASSET-ADOPT (graduation) 3, PDF-FRESH-CHECK (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 3 | 3 | 4 | 0 |
| graduation | noema | 1 | 0 | 0 | 0 |
| graduation | ambiguous | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 5 units, 152 worker-min in window
- objquest30 deviation-headline-binding+drop30+supervision n-2361 27m
- queueR330 d59-check-review-star-counting+r1380-1394 n-2363 30m
- queueR331 rule22-asks-content-jobcommit+r1398-1402 n-2365 25m
- objquest31 stale-print-gate+drop31+supervision pending 45m
- queueR332 production-root-cause-c173-release-agreement+r1412-1414 n-2370 25m
Proxy (lane TLDR files in window, NOT gap units): Context resp 19, Context wake 20, Execute resp 2, Execute wake 4, Forward resp 9, Forward wake 9, Learning resp 3, Learning wake 3, Production resp 19, Production wake 20, Reviews resp 3, Reviews wake 4, TestB resp 18, TestB wake 19

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
