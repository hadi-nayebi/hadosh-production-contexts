THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 24/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T00:04:50Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (23:04–00:04 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 19 | 14 | 11 | 0 | 36 | 11 |
| graduation | ravi | 5 | 3 | 13 | 0 | 7 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 24 | 17 | 24 | 0 | 43 | 11 |

PARALLEL: claimed now 11 held by 11 named claimer(s) · distinct named claimers claiming in window 24 · peak concurrent active instances in window 13 (7 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 371

DONE by type in window: PDF-FRESH-CHECK (graduation) 7, PDF-LEGIBILITY (graduation) 6, OPS-LANE-RESPOND (graduation) 4, PDF-SEG-IMAGE (graduation) 2, OPS-LANE-WAKEUP (graduation) 2, PDF-SEG-DRAFT (graduation) 1, PDF-SEG-CONTEXT (graduation) 1, PDF-PANEL-IMAGE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 9 | 7 | 14 | 0 |
| graduation | noema | 12 | 10 | 10 | 0 |
| graduation | ambiguous | 3 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 4

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 7, Context wake 7, Production resp 11, Production wake 12, TestB resp 7, TestB wake 8

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
