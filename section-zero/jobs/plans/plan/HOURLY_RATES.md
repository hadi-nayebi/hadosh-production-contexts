THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 7/h · gap/side-quest 5/h
# HOURLY RATES — generated 2026-12-17T04:11:54Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (03:11–04:11 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 0 | 0 | 1 | 0 | 2 | 0 |
| graduation | ravi | 2 | 2 | 6 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 2 | 2 | 7 | 0 | 2 | 0 |

DONE by type in window: PDF-FRESH-CHECK (graduation) 4, PDF-PANEL-IMAGE (graduation) 2, ASSET-ADOPT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 2 | 2 | 6 | 0 |
| graduation | ambiguous | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 5 units, 139 worker-min in window
- objquest29 isolation-consumer+drop29+supervision n-2355 50m
- queueR329 d59-deadline-drain-census+rootcause-view+r1365-1379 n-2357 27m
- wakeup2228 r1380-wakeup-gate-verify+d59-star-split n-2356 5m
- objquest30 deviation-headline-binding+drop30+supervision n-2361 27m
- queueR330 d59-check-review-star-counting+r1380-1394 n-2363 30m
Proxy (lane TLDR files in window, NOT gap units): Context resp 17, Context wake 17, Execute resp 7, Execute wake 8, Forward resp 9, Forward wake 9, Learning resp 4, Learning wake 4, Production resp 19, Production wake 19, Reviews resp 3, Reviews wake 4, TestB resp 20, TestB wake 21

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
