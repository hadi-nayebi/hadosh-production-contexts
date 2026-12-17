THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 21/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T23:01:09Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (22:01–23:01 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 10 | 6 | 3 | 0 | 50 | 4 |
| graduation | ravi | 20 | 20 | 18 | 0 | 3 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 30 | 26 | 21 | 0 | 53 | 4 |

PARALLEL: claimed now 4 held by 4 named claimer(s) · distinct named claimers claiming in window 30 · peak concurrent active instances in window 7 (6 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 344

DONE by type in window: PDF-ASSEMBLE (graduation) 6, PDF-LEGIBILITY (graduation) 4, PDF-SEG-IMAGE (graduation) 2, PDF-SEG-CONTEXT (graduation) 2, PDF-PANEL-IMAGE (graduation) 2, PDF-SEGMENT (graduation) 1, PDF-SEG-DRAFT (graduation) 1, PDF-RAISE10 (graduation) 1, PDF-FRESH-CHECK (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 20 | 20 | 18 | 0 |
| graduation | noema | 7 | 6 | 3 | 0 |
| graduation | ambiguous | 3 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 9, Context wake 9, Production resp 8, Production wake 9, TestB resp 6, TestB wake 6

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
