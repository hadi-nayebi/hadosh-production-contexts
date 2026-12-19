THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 14/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-19T12:24:51Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (11:24–12:24 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (plan/coverage.json 11:54Z); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 6 | 6 | 7 | 0 | 2 | 0 |
| graduation | ravi | 7 | 7 | 7 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 13 | 13 | 14 | 0 | 2 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 13 · peak concurrent active instances in window 2 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 585
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 14 vs 10 ↑ · gap units 0 vs 0 = · starts 13 vs 11 ↑ · peak parallel 2 vs 2 = — improved in 2/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 7 noema 7 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-SEG-CONTEXT (graduation) 10, PDF-SEG-DRAFT (graduation) 2, PDF-SEG-IMAGE (graduation) 1, PDF-PANEL-IMAGE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 7 | 7 | 7 | 0 |
| graduation | noema | 6 | 6 | 7 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 19, Context wake 20, Forward wake 1, Production resp 19, Production wake 19, TestB resp 16, TestB wake 18

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
