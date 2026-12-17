THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 6/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T21:51:05Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (20:51–21:51 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 3 | 0 | 0 | 0 | 36 | 1 |
| graduation | ravi | 19 | 11 | 6 | 0 | 9 | 5 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 22 | 11 | 6 | 0 | 45 | 6 |

PARALLEL: claimed now 6 held by 6 named claimer(s) · distinct named claimers claiming in window 22 · peak concurrent active instances in window 10 (6 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 377

DONE by type in window: PDF-LEGIBILITY (graduation) 4, PDF-SEG-DRAFT (graduation) 1, PDF-FRESH-CHECK (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 19 | 11 | 6 | 0 |
| graduation | ambiguous | 3 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 6, Context wake 6, Production resp 6, Production wake 6, TestB resp 7, TestB wake 7

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
