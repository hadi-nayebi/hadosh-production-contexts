THROUGHPUT (last 60 min): production 1/h · graduation 1/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T07:51:33Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (06:51–07:51 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| production | pool | 4 | 2 | 1 | 0 | 1 | 2 |
| graduation | noema | 3 | 1 | 1 | 0 | 0 | 1 |
| graduation | ravi | 3 | 1 | 0 | 0 | 0 | 0 |
| **production total** | both | 4 | 2 | 1 | 0 | 1 | 2 |
| **graduation total** | both | 6 | 2 | 1 | 0 | 0 | 1 |

PARALLEL: claimed now 3 held by 3 named claimer(s) · distinct named claimers claiming in window 9 · peak concurrent active instances in window 4 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 464
SUPERVISING (current vs prior 60 min): production done 1 vs 0 ↑ · graduation done 1 vs 6 ↓ · gap units 0 vs 0 = · starts 10 vs 8 ↑ · peak parallel 4 vs 3 ↑ — improved in 3/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 0 noema 1 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-LEGIBILITY (production) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| production | ravi | 4 | 2 | 1 | 0 |
| graduation | ravi | 3 | 1 | 0 | 0 |
| graduation | noema | 1 | 1 | 1 | 0 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): production pool->ravi 4

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 13, Context wake 13, Production resp 10, Production wake 11, TestB resp 8, TestB wake 8

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
