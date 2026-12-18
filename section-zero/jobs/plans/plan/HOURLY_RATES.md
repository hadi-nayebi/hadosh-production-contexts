THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 9/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T06:42:18Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (05:42–06:42 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (plan/coverage.json 06:13Z); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 7 | 7 | 6 | 1 | 0 | 1 |
| graduation | ravi | 2 | 3 | 3 | 0 | 2 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 9 | 10 | 9 | 1 | 2 | 1 |

PARALLEL: claimed now 1 held by 1 named claimer(s) · distinct named claimers claiming in window 6 · peak concurrent active instances in window 4 (8 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 454
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 9 vs 21 ↓ · gap units 0 vs 0 = · starts 9 vs 9 = · peak parallel 4 vs 14 ↓ — improved in 0/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 3 noema 6 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-FRESH-CHECK (graduation) 3, OPS-LANE-RESPOND (graduation) 2, PDF-RAISE10 (graduation) 1, PDF-PANEL-IMAGE (graduation) 1, PDF-ASSEMBLE (graduation) 1, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 5 | 6 | 6 | 0 |
| graduation | noema | 3 | 3 | 3 | 0 |
| graduation | ambiguous | 1 | 1 | 0 | 1 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 3

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 20, Context wake 20, Execute wake 1, Production resp 18, Production wake 19, TestB resp 17, TestB wake 18

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
