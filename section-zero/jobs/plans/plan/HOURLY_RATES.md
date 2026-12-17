THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 24/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T23:38:28Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (22:38–23:38 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 15 | 10 | 9 | 0 | 41 | 7 |
| graduation | ravi | 7 | 8 | 15 | 0 | 5 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 22 | 18 | 24 | 0 | 46 | 7 |

PARALLEL: claimed now 7 held by 7 named claimer(s) · distinct named claimers claiming in window 22 · peak concurrent active instances in window 8 (7 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 371

DONE by type in window: PDF-LEGIBILITY (graduation) 9, PDF-FRESH-CHECK (graduation) 4, OPS-LANE-RESPOND (graduation) 3, PDF-SEG-IMAGE (graduation) 2, PDF-PANEL-IMAGE (graduation) 2, OPS-LANE-WAKEUP (graduation) 2, PDF-SEG-CONTEXT (graduation) 1, PDF-ASSEMBLE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 7 | 8 | 15 | 0 |
| graduation | noema | 13 | 10 | 9 | 0 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 9, Context wake 9, Production resp 12, Production wake 12, TestB resp 7, TestB wake 7

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
