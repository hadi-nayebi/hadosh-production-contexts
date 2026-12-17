THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 14/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T22:16:12Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (21:16–22:16 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (plan/coverage.json 21:53Z); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 4 | 0 | 0 | 0 | 44 | 3 |
| graduation | ravi | 21 | 18 | 14 | 1 | 13 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 25 | 18 | 14 | 1 | 57 | 4 |

PARALLEL: claimed now 4 held by 4 named claimer(s) · distinct named claimers claiming in window 24 + 1 unnamed claim(s) · peak concurrent active instances in window 10 (6 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 372

DONE by type in window: PDF-ASSEMBLE (graduation) 5, PDF-LEGIBILITY (graduation) 3, PDF-SEGMENT (graduation) 1, PDF-SEG-IMAGE (graduation) 1, PDF-SEG-DRAFT (graduation) 1, PDF-RAISE10 (graduation) 1, PDF-PANEL-IMAGE (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 20 | 18 | 14 | 1 |
| graduation | ambiguous | 4 | 0 | 0 | 0 |
| graduation | unknown | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 7, Context wake 7, Production resp 7, Production wake 7, TestB resp 7, TestB wake 7

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
