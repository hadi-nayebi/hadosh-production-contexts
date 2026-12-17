THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 5/h · gap/side-quest 5/h
# HOURLY RATES — generated 2026-12-17T04:22:35Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (03:22–04:22 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 0 | 0 | 0 | 0 | 2 | 0 |
| graduation | ravi | 2 | 2 | 5 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 2 | 2 | 5 | 0 | 2 | 0 |

DONE by type in window: PDF-FRESH-CHECK (graduation) 3, PDF-PANEL-IMAGE (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 2 | 2 | 5 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 5 units, 139 worker-min in window
- objquest29 isolation-consumer+drop29+supervision n-2355 50m
- queueR329 d59-deadline-drain-census+rootcause-view+r1365-1379 n-2357 27m
- wakeup2228 r1380-wakeup-gate-verify+d59-star-split n-2356 5m
- objquest30 deviation-headline-binding+drop30+supervision n-2361 27m
- queueR330 d59-check-review-star-counting+r1380-1394 n-2363 30m
Proxy (lane TLDR files in window, NOT gap units): Context resp 20, Context wake 20, Execute resp 6, Execute wake 7, Forward resp 9, Forward wake 9, Learning resp 3, Learning wake 3, Production resp 20, Production wake 20, Reviews resp 2, Reviews wake 3, TestB resp 20, TestB wake 20

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
