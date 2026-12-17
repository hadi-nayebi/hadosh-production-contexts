THROUGHPUT (last 60 min): production 1/h · graduation 15/h · gap/side-quest 9/h
# HOURLY RATES — generated 2026-12-17T08:47:12Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (07:47–08:47 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 1 | 1 | 1 | 0 | 0 | 0 |
| graduation | noema | 6 | 3 | 2 | 1 | 18 | 2 |
| graduation | ravi | 4 | 5 | 13 | 1 | 0 | 0 |
| **production total** | both | 1 | 1 | 1 | 0 | 0 | 0 |
| **graduation total** | both | 10 | 8 | 15 | 2 | 18 | 2 |

PARALLEL: claimed now 2 held by 2 named claimer(s) · distinct named claimers claiming in window 11 · peak concurrent active instances in window 5 (7 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

DONE by type in window: PDF-LEGIBILITY (graduation) 7, PDF-PANEL-IMAGE (graduation) 5, PDF-SEG-CONTEXT (production) 1, PDF-SEG-CONTEXT (graduation) 1, PDF-ASSEMBLE (graduation) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 1 | 1 | 1 | 0 |
| graduation | ravi | 4 | 5 | 13 | 1 |
| graduation | noema | 3 | 2 | 2 | 0 |
| graduation | ambiguous | 3 | 1 | 0 | 1 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 9 units, 97 worker-min in window
- objquest87 pipeline-funnel-production n-2411 12m
- queueR382 workclaim-slug-traversal-gate n-2412 10m
- objquest88 pipeline-funnel-pending n-2413 10m
- queueR383 nested-missing-placeholder-gate n-2414 10m
- objquest89 pipeline-singleton n-2415 10m
- objquest90 dashboard-drop37 n-2416 10m
- queueR384 mintcrit-pass2-r1555-list n-2417 10m
- watchdog0318 wakeup-r1-stamp+raise10-audit n-2418 12m
- watchdog0333 panel-image-v10-render+d45d46-read n-2419 13m
Proxy (lane TLDR files in window, NOT gap units): Context resp 14, Context wake 15, Execute resp 3, Execute wake 2, Forward resp 3, Forward wake 4, Learning resp 4, Learning wake 4, Production resp 15, Production wake 15, Reviews resp 1, Reviews wake 1, TestB resp 15, TestB wake 15

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
