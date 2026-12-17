THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 19/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T22:38:15Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (21:38–22:38 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 9 | 5 | 1 | 0 | 47 | 2 |
| graduation | ravi | 22 | 24 | 18 | 0 | 8 | 2 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 31 | 29 | 19 | 0 | 55 | 4 |

PARALLEL: claimed now 4 held by 4 named claimer(s) · distinct named claimers claiming in window 30 · peak concurrent active instances in window 10 (6 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 337

DONE by type in window: PDF-ASSEMBLE (graduation) 7, PDF-SEG-IMAGE (graduation) 2, PDF-SEG-DRAFT (graduation) 2, PDF-SEG-CONTEXT (graduation) 2, PDF-LEGIBILITY (graduation) 2, PDF-SEGMENT (graduation) 1, PDF-RAISE10 (graduation) 1, PDF-PANEL-IMAGE (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 22 | 24 | 18 | 0 |
| graduation | noema | 6 | 5 | 1 | 0 |
| graduation | ambiguous | 3 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 7, Context wake 7, Production resp 7, Production wake 7, TestB resp 7, TestB wake 7

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
