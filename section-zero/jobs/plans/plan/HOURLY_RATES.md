THROUGHPUT (last 60 min): production 3/h · graduation 4/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T08:53:42Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (07:53–08:53 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 1 | 1 | 3 | 0 | 0 | 0 |
| graduation | noema | 4 | 3 | 3 | 1 | 3 | 1 |
| graduation | ravi | 4 | 2 | 1 | 0 | 0 | 2 |
| **production total** | both | 1 | 1 | 3 | 0 | 0 | 0 |
| **graduation total** | both | 8 | 5 | 4 | 1 | 3 | 3 |

PARALLEL: claimed now 3 held by 3 named claimer(s) · distinct named claimers claiming in window 9 · peak concurrent active instances in window 3 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 489
SUPERVISING (current vs prior 60 min): production done 3 vs 2 ↑ · graduation done 4 vs 1 ↑ · gap units 0 vs 0 = · starts 9 vs 10 ↓ · peak parallel 3 vs 4 ↓ — improved in 2/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 1 noema 3 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-LEGIBILITY (production) 3, PDF-LEGIBILITY (graduation) 2, PDF-RAISE10 (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 1 | 1 | 3 | 0 |
| graduation | ravi | 4 | 2 | 1 | 0 |
| graduation | noema | 3 | 2 | 2 | 0 |
| graduation | ambiguous | 0 | 0 | 0 | 1 |
| graduation | unknown | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 10, Production resp 11, Production wake 11, TestB resp 12, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
