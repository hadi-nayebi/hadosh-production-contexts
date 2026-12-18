THROUGHPUT (last 60 min): production 4/h · graduation 4/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T08:49:38Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (07:49–08:49 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 2 | 4 | 4 | 0 | 0 | 0 |
| graduation | noema | 4 | 4 | 3 | 1 | 1 | 1 |
| graduation | ravi | 2 | 2 | 1 | 0 | 0 | 0 |
| **production total** | both | 2 | 4 | 4 | 0 | 0 | 0 |
| **graduation total** | both | 6 | 6 | 4 | 1 | 1 | 1 |

PARALLEL: claimed now 1 held by 1 named claimer(s) · distinct named claimers claiming in window 8 · peak concurrent active instances in window 4 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 489
SUPERVISING (current vs prior 60 min): production done 4 vs 1 ↑ · graduation done 4 vs 1 ↑ · gap units 0 vs 0 = · starts 8 vs 9 ↓ · peak parallel 4 vs 3 ↑ — improved in 3/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 1 noema 3 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-LEGIBILITY (production) 4, PDF-LEGIBILITY (graduation) 2, PDF-RAISE10 (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 2 | 4 | 4 | 0 |
| graduation | ravi | 2 | 2 | 1 | 0 |
| graduation | noema | 3 | 2 | 2 | 0 |
| graduation | ambiguous | 0 | 1 | 0 | 1 |
| graduation | unknown | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 11, Production resp 12, Production wake 12, TestB resp 12, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
