THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 3/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T03:25:02Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (02:25–03:25 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 9 | 4 | 1 | 1 | 4 | 8 |
| graduation | ravi | 8 | 7 | 2 | 0 | 1 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 17 | 11 | 3 | 1 | 5 | 9 |

PARALLEL: claimed now 9 held by 9 named claimer(s) · distinct named claimers claiming in window 14 · peak concurrent active instances in window 10 (8 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 421
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 3 vs 20 ↓ · gap units 0 vs 0 = · starts 17 vs 26 ↓ · peak parallel 10 vs 20 ↓ — improved in 0/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 2 noema 1 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-SEG-CONTEXT (graduation) 1, PDF-LEGIBILITY (graduation) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 8 | 7 | 2 | 1 |
| graduation | noema | 4 | 3 | 1 | 0 |
| graduation | ambiguous | 4 | 0 | 0 | 0 |
| graduation | unknown | 1 | 1 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 13, Context wake 13, Execute wake 1, Production resp 15, Production wake 15, TestB resp 12, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
