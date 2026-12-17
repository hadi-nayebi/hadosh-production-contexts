THROUGHPUT (last 60 min): production 0/h RED starved · graduation 3/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T20:00:42Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (19:00–20:00 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production starved: 0 owed-unminted gap(s), 1 minted-unclaimed (coverage.py live)

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 1 | 0 | 0 | 0 | 1 | 1 |
| graduation | noema | 2 | 0 | 0 | 0 | 33 | 2 |
| graduation | ravi | 7 | 5 | 3 | 0 | 22 | 1 |
| **production total** | both | 1 | 0 | 0 | 0 | 1 | 1 |
| **graduation total** | both | 9 | 5 | 3 | 0 | 55 | 3 |

PARALLEL: claimed now 4 held by 4 named claimer(s) · distinct named claimers claiming in window 10 · peak concurrent active instances in window 5 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 348

DONE by type in window: PDF-FRESH-CHECK (graduation) 2, PDF-LEGIBILITY (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 1 | 0 | 0 | 0 |
| graduation | ravi | 5 | 4 | 3 | 0 |
| graduation | noema | 2 | 0 | 0 | 0 |
| graduation | unknown | 2 | 1 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 3, Context wake 4, Production resp 4, Production wake 4, TestB resp 3, TestB wake 3

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
