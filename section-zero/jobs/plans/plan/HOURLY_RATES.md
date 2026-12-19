THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 4/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-19T10:27:35Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (09:27–10:27 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 1 | 1 | 0 | 1 | 0 |
| graduation | ravi | 4 | 4 | 3 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 6 | 5 | 4 | 0 | 1 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 6 · peak concurrent active instances in window 2 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 574
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 4 vs 9 ↓ · gap units 0 vs 0 = · starts 6 vs 12 ↓ · peak parallel 2 vs 3 ↓ — improved in 0/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 3 noema 1 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-SEG-CONTEXT (graduation) 1, PDF-LEGIBILITY (graduation) 1, PDF-FRESH-CHECK (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 5 | 5 | 4 | 0 |
| graduation | noema | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 17, Context wake 18, Execute wake 7, Forward wake 6, Learning wake 2, Production resp 18, Production wake 18, Reviews wake 1, TestB resp 19, TestB wake 19

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
