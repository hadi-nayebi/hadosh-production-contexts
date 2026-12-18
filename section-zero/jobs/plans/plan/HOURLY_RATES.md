THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 21/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-18T00:53:41Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (23:53–00:53 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 23 | 18 | 15 | 1 | 24 | 14 |
| graduation | ravi | 9 | 7 | 6 | 0 | 6 | 2 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 32 | 25 | 21 | 1 | 30 | 16 |

PARALLEL: claimed now 16 held by 16 named claimer(s) · distinct named claimers claiming in window 32 · peak concurrent active instances in window 17 (7 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 380

DONE by type in window: PDF-LEGIBILITY (graduation) 6, PDF-ASSEMBLE (graduation) 5, PDF-SEG-DRAFT (graduation) 3, PDF-FRESH-CHECK (graduation) 3, PDF-SEG-IMAGE (graduation) 2, PDF-PANEL-IMAGE (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 16 | 14 | 11 | 0 |
| graduation | noema | 14 | 11 | 10 | 1 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 7

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 10, Production resp 9, Production wake 9, TestB resp 9, TestB wake 9

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
