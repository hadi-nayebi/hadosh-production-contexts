THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 30/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T02:02:39Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (01:02–02:02 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 28 | 19 | 22 | 0 | 2 | 16 |
| graduation | ravi | 5 | 4 | 8 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 33 | 23 | 30 | 0 | 3 | 16 |

PARALLEL: claimed now 16 held by 16 named claimer(s) · distinct named claimers claiming in window 33 · peak concurrent active instances in window 17 (12 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 391

DONE by type in window: PDF-SEG-IMAGE (graduation) 11, PDF-SEG-DRAFT (graduation) 6, PDF-SEG-CONTEXT (graduation) 4, PDF-PANEL-IMAGE (graduation) 4, PDF-SEGMENT (graduation) 3, PDF-ASSEMBLE (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 11 | 10 | 16 | 0 |
| graduation | noema | 17 | 12 | 13 | 0 |
| graduation | ambiguous | 5 | 1 | 0 | 0 |
| graduation | unknown | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 6

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 12, Context wake 12, Production resp 14, Production wake 14, TestB resp 13, TestB wake 13

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
