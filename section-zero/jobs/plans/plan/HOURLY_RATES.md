THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 7/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T21:43:22Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (20:43–21:43 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 3 | 0 | 0 | 0 | 33 | 3 |
| graduation | ravi | 16 | 11 | 7 | 0 | 11 | 4 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 19 | 11 | 7 | 0 | 44 | 7 |

PARALLEL: claimed now 7 held by 7 named claimer(s) · distinct named claimers claiming in window 19 · peak concurrent active instances in window 9 (7 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 376

DONE by type in window: PDF-LEGIBILITY (graduation) 4, PDF-FRESH-CHECK (graduation) 2, PDF-SEG-DRAFT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 16 | 11 | 7 | 0 |
| graduation | ambiguous | 3 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 6, Context wake 7, Production resp 5, Production wake 6, TestB resp 6, TestB wake 7

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
