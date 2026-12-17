THROUGHPUT (last 60 min): production 4/h · graduation 6/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T20:52:44Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (19:52–20:52 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 4 | 4 | 4 | 0 | 0 | 0 |
| graduation | noema | 3 | 0 | 0 | 0 | 21 | 4 |
| graduation | ravi | 10 | 10 | 6 | 0 | 12 | 0 |
| **production total** | both | 4 | 4 | 4 | 0 | 0 | 0 |
| **graduation total** | both | 13 | 10 | 6 | 0 | 33 | 4 |

PARALLEL: claimed now 4 held by 4 named claimer(s) · distinct named claimers claiming in window 17 · peak concurrent active instances in window 6 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 346

DONE by type in window: PDF-LEGIBILITY (graduation) 3, PDF-FRESH-CHECK (graduation) 3, PDF-SEGMENT (production) 2, PDF-SEG-CONTEXT (production) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 4 | 4 | 4 | 0 |
| graduation | ravi | 10 | 10 | 5 | 0 |
| graduation | noema | 1 | 0 | 0 | 0 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
| graduation | unknown | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 4

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 4, Context wake 4, Production resp 5, Production wake 5, TestB resp 3, TestB wake 4

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
