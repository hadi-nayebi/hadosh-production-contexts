THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 3/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T19:50:29Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (18:50–19:50 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 1 | 0 | 0 | 0 | 73 | 1 |
| graduation | ravi | 6 | 3 | 3 | 0 | 66 | 3 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 7 | 3 | 3 | 0 | 139 | 4 |

PARALLEL: claimed now 4 held by 4 named claimer(s) · distinct named claimers claiming in window 7 · peak concurrent active instances in window 5 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 333

DONE by type in window: PDF-FRESH-CHECK (graduation) 2, PDF-LEGIBILITY (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 4 | 3 | 3 | 0 |
| graduation | noema | 1 | 0 | 0 | 0 |
| graduation | unknown | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 4, Context wake 4, Production resp 4, Production wake 4, TestB resp 3, TestB wake 3

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
