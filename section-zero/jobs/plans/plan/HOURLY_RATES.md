THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 12/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T06:19:24Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (05:19–06:19 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (plan/coverage.json 06:13Z); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 7 | 6 | 10 | 0 | 0 | 2 |
| graduation | ravi | 3 | 3 | 2 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 10 | 9 | 12 | 0 | 1 | 2 |

PARALLEL: claimed now 2 held by 2 named claimer(s) · distinct named claimers claiming in window 7 · peak concurrent active instances in window 8 (8 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 456
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 12 vs 15 ↓ · gap units 0 vs 0 = · starts 10 vs 15 ↓ · peak parallel 8 vs 13 ↓ — improved in 0/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 2 noema 10 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-PANEL-IMAGE (graduation) 2, PDF-LEGIBILITY (graduation) 2, PDF-FRESH-CHECK (graduation) 2, OPS-LANE-RESPOND (graduation) 2, PDF-SEGMENT (graduation) 1, PDF-SEG-CONTEXT (graduation) 1, PDF-RAISE10 (graduation) 1, PDF-ASSEMBLE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 5 | 5 | 5 | 0 |
| graduation | noema | 4 | 4 | 6 | 0 |
| graduation | ambiguous | 1 | 0 | 0 | 0 |
| graduation | unknown | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 18, Production resp 17, Production wake 19, TestB resp 16, TestB wake 16

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
