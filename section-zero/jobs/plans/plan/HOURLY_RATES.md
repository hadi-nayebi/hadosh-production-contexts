THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 26/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T23:33:48Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (22:33–23:33 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 14 | 10 | 10 | 0 | 44 | 6 |
| graduation | ravi | 9 | 8 | 16 | 0 | 5 | 2 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 23 | 18 | 26 | 0 | 49 | 8 |

PARALLEL: claimed now 8 held by 8 named claimer(s) · distinct named claimers claiming in window 23 · peak concurrent active instances in window 8 (6 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)
RED malformed history stamps (unparseable or naive, not counted): 370

DONE by type in window: PDF-LEGIBILITY (graduation) 10, PDF-FRESH-CHECK (graduation) 4, OPS-LANE-RESPOND (graduation) 3, PDF-SEG-IMAGE (graduation) 2, PDF-SEG-CONTEXT (graduation) 2, PDF-PANEL-IMAGE (graduation) 2, OPS-LANE-WAKEUP (graduation) 2, PDF-ASSEMBLE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 9 | 8 | 16 | 0 |
| graduation | noema | 12 | 10 | 10 | 0 |
| graduation | ambiguous | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window · by side: noema 0, ravi 0, unknown 0
Proxy (lane TLDR files in window, NOT gap units): Context resp 9, Context wake 9, Production resp 12, Production wake 12, TestB resp 8, TestB wake 8

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
