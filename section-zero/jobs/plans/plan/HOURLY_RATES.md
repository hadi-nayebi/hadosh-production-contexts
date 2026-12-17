THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 1/h · gap/side-quest 1/h
# HOURLY RATES — generated 2026-12-17T19:00:48Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (18:00–19:00 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 0 | 1 | 1 | 0 | 48 | 0 |
| graduation | ravi | 4 | 1 | 0 | 0 | 43 | 3 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 4 | 2 | 1 | 0 | 91 | 3 |

PARALLEL: claimed now 3 held by 3 named claimer(s) · distinct named claimers claiming in window 4 · peak concurrent active instances in window 3 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [18:00,19:00] UTC vs prior 60 min [17:00,18:00) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 1/h vs 3/h (Δ -2/h) · claimed (production+graduation) 4/h vs 2/h (Δ +2/h) · graduation done ravi 0/h vs 2/h (Δ -2/h) · noema 1/h vs 1/h (Δ +0/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 3 vs 1 (Δ +2)

DONE by type in window: PDF-LEGIBILITY (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 3 | 1 | 0 | 0 |
| graduation | ambiguous | 0 | 1 | 1 | 0 |
| graduation | unknown | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 1 units, 10 worker-min in window
- objquest153 nearest-pair-u10-r15 n-2571 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 4, Context wake 4, Execute resp 1, Production resp 3, Production wake 4, TestB resp 4, TestB wake 4

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
