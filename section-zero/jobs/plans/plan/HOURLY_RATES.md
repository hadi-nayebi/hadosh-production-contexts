THROUGHPUT (last 60 min): production 4/h · graduation 3/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T08:28:45Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (07:28–08:28 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 4 | 4 | 4 | 0 | 0 | 0 |
| graduation | noema | 3 | 3 | 3 | 1 | 1 | 0 |
| graduation | ravi | 3 | 1 | 0 | 0 | 0 | 0 |
| **production total** | both | 4 | 4 | 4 | 0 | 0 | 0 |
| **graduation total** | both | 6 | 4 | 3 | 1 | 1 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 10 · peak concurrent active instances in window 4 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 482
SUPERVISING (current vs prior 60 min): production done 4 vs 1 ↑ · graduation done 3 vs 1 ↑ · gap units 0 vs 0 = · starts 10 vs 6 ↑ · peak parallel 4 vs 2 ↑ — improved in 4/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 0 noema 3 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-LEGIBILITY (production) 4, PDF-RAISE10 (graduation) 1, OPS-LANE-WAKEUP (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 4 | 4 | 4 | 0 |
| graduation | ravi | 3 | 1 | 0 | 0 |
| graduation | noema | 1 | 1 | 2 | 0 |
| graduation | ambiguous | 1 | 1 | 0 | 1 |
| graduation | unknown | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 4

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 12, Context wake 12, Production resp 13, Production wake 13, TestB resp 11, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
