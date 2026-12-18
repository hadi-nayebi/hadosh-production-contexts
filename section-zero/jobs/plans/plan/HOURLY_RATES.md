THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 18/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T02:29:28Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (01:29–02:29 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 21 | 12 | 13 | 0 | 1 | 4 |
| graduation | ravi | 6 | 5 | 5 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 27 | 17 | 18 | 0 | 2 | 4 |

PARALLEL: claimed now 4 held by 4 named claimer(s) · distinct named claimers claiming in window 26 · peak concurrent active instances in window 18 (12 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 393
SUPERVISING (current vs prior 60 min): production done 0 vs 0 = · graduation done 18 vs 23 ↓ · gap units 0 vs 0 = · starts 27 vs 31 ↓ · peak parallel 18 vs 13 ↑ — improved in 1/5 angles
Buckets done/h by side: production ravi 0 noema 0 · graduation ravi 5 noema 13 · gap ravi 0 noema 0 unknown 0

DONE by type in window: PDF-SEG-IMAGE (graduation) 7, PDF-SEG-DRAFT (graduation) 3, PDF-SEG-CONTEXT (graduation) 3, PDF-SEGMENT (graduation) 2, PDF-PANEL-IMAGE (graduation) 1, PDF-ASSEMBLE (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 7 | 6 | 6 | 0 |
| graduation | noema | 16 | 10 | 11 | 0 |
| graduation | ambiguous | 4 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 11, Context wake 11, Execute wake 1, Production resp 16, Production wake 17, TestB resp 12, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
