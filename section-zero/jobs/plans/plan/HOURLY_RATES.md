THROUGHPUT (last 60 min): production 0/h RED starved · graduation 5/h · gap/side-quest 6/h
# HOURLY RATES — generated 2026-12-17T05:00:03Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (04:00–05:00 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production starved: 1 owed-unminted gap(s), 2 minted-unclaimed (coverage.py live)

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | ravi | 0 | 0 | 0 | 0 | 2 | 0 |
| graduation | noema | 2 | 1 | 1 | 0 | 9 | 0 |
| graduation | ravi | 7 | 6 | 4 | 0 | 3 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 2 | 0 |
| **graduation total** | both | 9 | 7 | 5 | 0 | 12 | 1 |

DONE by type in window: ASSET-ADOPT (graduation) 3, PDF-FRESH-CHECK (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 7 | 6 | 4 | 0 |
| graduation | noema | 1 | 0 | 0 | 0 |
| graduation | ambiguous | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 6 units, 180 worker-min in window
- queueR330 d59-check-review-star-counting+r1380-1394 n-2363 30m
- queueR331 rule22-asks-content-jobcommit+r1398-1402 n-2365 25m
- objquest31 stale-print-gate+drop31+supervision pending 45m
- queueR332 production-root-cause-c173-release-agreement+r1412-1414 n-2370 25m
- objquest32 c173-calibration-score+pdf-focus+r1412-1418 n-2371 30m
- queueR333 pdf-focus-asset-adopt-slot-exit-c173-release-evidence+r1415-1418 n-2372 25m
Proxy (lane TLDR files in window, NOT gap units): Context resp 16, Context wake 16, Execute resp 1, Execute wake 4, Forward resp 7, Forward wake 7, Learning resp 3, Learning wake 3, Production resp 17, Production wake 17, Reviews resp 3, Reviews wake 3, TestB resp 15, TestB wake 16

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
