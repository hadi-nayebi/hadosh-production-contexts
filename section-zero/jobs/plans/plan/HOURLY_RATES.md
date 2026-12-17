THROUGHPUT (last 60 min): production 2/h · graduation 9/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T21:17:40Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (20:17–21:17 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 1 | 1 | 2 | 0 | 0 | 0 |
| graduation | noema | 2 | 0 | 0 | 0 | 27 | 3 |
| graduation | ravi | 11 | 10 | 9 | 0 | 15 | 2 |
| **production total** | both | 1 | 1 | 2 | 0 | 0 | 0 |
| **graduation total** | both | 13 | 10 | 9 | 0 | 42 | 5 |

PARALLEL: claimed now 5 held by 5 named claimer(s) · distinct named claimers claiming in window 14 · peak concurrent active instances in window 6 (5 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 369

DONE by type in window: PDF-LEGIBILITY (graduation) 4, PDF-FRESH-CHECK (graduation) 4, PDF-SEG-CONTEXT (production) 2, PDF-SEG-DRAFT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 1 | 1 | 2 | 0 |
| graduation | ravi | 11 | 10 | 8 | 0 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
| graduation | unknown | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 5, Context wake 5, Production resp 5, Production wake 6, TestB resp 5, TestB wake 6

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
