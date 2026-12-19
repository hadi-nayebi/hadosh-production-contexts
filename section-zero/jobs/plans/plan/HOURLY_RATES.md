THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 0/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-19T08:33:35Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (07:33–08:33 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (plan/coverage.json 08:28Z); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 0 | 0 | 0 | 0 | 4 | 0 |
| graduation | ravi | 1 | 1 | 0 | 0 | 3 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 1 | 1 | 0 | 0 | 7 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 1 · peak concurrent active instances in window 1 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 570
SUPERVISING (current vs prior 60 min): production done 0 vs 1 ↓ · graduation done 0 vs 0 = · gap units 0 vs 0 = · starts 1 vs 0 ↑ · peak parallel 1 vs 0 ↑ — improved in 2/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 0 noema 0 · gap ravi 0 noema 0 unknown 0

DONE by type in window: none

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 1 | 1 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 19, Execute wake 17, Forward wake 18, Learning wake 6, Production resp 15, Production wake 15, Reviews wake 5, TestB resp 18, TestB wake 18

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
