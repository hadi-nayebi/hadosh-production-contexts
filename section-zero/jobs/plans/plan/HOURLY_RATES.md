THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 6/h · gap/side-quest 5/h
# HOURLY RATES — generated 2026-12-17T03:38:58Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (02:38–03:38 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 2 | 2 | 0 | 0 | 0 |
| graduation | ravi | 2 | 2 | 4 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 4 | 4 | 6 | 0 | 0 | 0 |

DONE by type in window: ASSET-ADOPT (graduation) 4, PDF-PANEL-IMAGE (graduation) 1, PDF-FRESH-CHECK (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 2 | 2 | 4 | 0 |
| graduation | noema | 1 | 1 | 1 | 0 |
| graduation | ambiguous | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 5 units, 110 worker-min in window
- queueR327 skill-bias-pipeline-consumer+r1337-1348 n-2345 14m
- queueR328 stamp-deadline-mint-block+A87+r1362-1364 n-2349 14m
- objquest29 isolation-consumer+drop29+supervision n-2355 50m
- queueR329 d59-deadline-drain-census+rootcause-view+r1365-1379 n-2357 27m
- wakeup2228 r1380-wakeup-gate-verify+d59-star-split n-2356 5m
Proxy (lane TLDR files in window, NOT gap units): Context resp 16, Context wake 17, Execute resp 6, Execute wake 9, Forward resp 6, Forward wake 7, Learning resp 5, Learning wake 5, Production resp 19, Production wake 19, Reviews resp 3, Reviews wake 3, TestB resp 18, TestB wake 18

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
