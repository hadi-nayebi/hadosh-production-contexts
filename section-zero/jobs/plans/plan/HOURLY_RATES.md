THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 8/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T22:04:55Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (21:04–22:04 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (plan/coverage.json 21:53Z); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 5 | 0 | 0 | 0 | 37 | 3 |
| graduation | ravi | 22 | 16 | 8 | 1 | 7 | 2 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 27 | 16 | 8 | 1 | 44 | 5 |

PARALLEL: claimed now 5 held by 5 named claimer(s) · distinct named claimers claiming in window 26 + 1 unnamed claim(s) · peak concurrent active instances in window 10 (7 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 381

DONE by type in window: PDF-LEGIBILITY (graduation) 3, PDF-SEG-DRAFT (graduation) 2, PDF-ASSEMBLE (graduation) 2, PDF-SEGMENT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 21 | 16 | 8 | 1 |
| graduation | ambiguous | 5 | 0 | 0 | 0 |
| graduation | unknown | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 7, Context wake 7, Production resp 6, Production wake 6, TestB resp 8, TestB wake 8

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
