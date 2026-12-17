THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 7/h · gap/side-quest 4/h
# HOURLY RATES — generated 2026-12-17T03:52:52Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (02:52–03:52 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 2 | 2 | 0 | 2 | 0 |
| graduation | ravi | 2 | 3 | 5 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 4 | 5 | 7 | 0 | 2 | 0 |

DONE by type in window: ASSET-ADOPT (graduation) 4, PDF-PANEL-IMAGE (graduation) 2, PDF-FRESH-CHECK (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 2 | 3 | 5 | 0 |
| graduation | noema | 1 | 1 | 1 | 0 |
| graduation | ambiguous | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 4 units, 96 worker-min in window
- queueR328 stamp-deadline-mint-block+A87+r1362-1364 n-2349 14m
- objquest29 isolation-consumer+drop29+supervision n-2355 50m
- queueR329 d59-deadline-drain-census+rootcause-view+r1365-1379 n-2357 27m
- wakeup2228 r1380-wakeup-gate-verify+d59-star-split n-2356 5m
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 18, Execute resp 4, Execute wake 7, Forward resp 7, Forward wake 7, Learning resp 4, Learning wake 4, Production resp 18, Production wake 20, Reviews resp 3, Reviews wake 3, TestB resp 18, TestB wake 19

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
