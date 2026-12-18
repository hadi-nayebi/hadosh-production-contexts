THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 5/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T09:05:34Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (08:05–09:05 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 4 | 2 | 3 | 0 | 2 | 2 |
| graduation | ravi | 5 | 5 | 2 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 9 | 7 | 5 | 0 | 2 | 2 |

PARALLEL: claimed now 2 held by 2 named claimer(s) · distinct named claimers claiming in window 9 · peak concurrent active instances in window 3 (9 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 492
SUPERVISING (current vs prior 60 min): production done 0 vs 5 ↓ · graduation done 5 vs 1 ↑ · gap units 0 vs 0 = · starts 9 vs 10 ↓ · peak parallel 3 vs 4 ↓ — improved in 1/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 2 noema 3 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-LEGIBILITY (graduation) 2, PDF-RAISE10 (graduation) 1, PDF-FRESH-CHECK (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 5 | 5 | 2 | 0 |
| graduation | noema | 4 | 2 | 2 | 0 |
| graduation | unknown | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 8, Context wake 8, Production resp 10, Production wake 11, TestB resp 9, TestB wake 9

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
