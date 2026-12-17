THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 21/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T22:54:12Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (21:54–22:54 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 9 | 5 | 2 | 0 | 52 | 3 |
| graduation | ravi | 22 | 25 | 19 | 0 | 3 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 31 | 30 | 21 | 0 | 55 | 4 |

PARALLEL: claimed now 4 held by 4 named claimer(s) · distinct named claimers claiming in window 31 · peak concurrent active instances in window 7 (6 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 341

DONE by type in window: PDF-ASSEMBLE (graduation) 7, PDF-LEGIBILITY (graduation) 3, PDF-SEG-IMAGE (graduation) 2, PDF-SEG-DRAFT (graduation) 2, PDF-SEG-CONTEXT (graduation) 2, PDF-PANEL-IMAGE (graduation) 2, PDF-SEGMENT (graduation) 1, PDF-RAISE10 (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 22 | 25 | 19 | 0 |
| graduation | noema | 5 | 5 | 2 | 0 |
| graduation | ambiguous | 4 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 8, Context wake 8, Production resp 8, Production wake 8, TestB resp 7, TestB wake 7

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
