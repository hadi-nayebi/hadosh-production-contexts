THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 0/h · gap/side-quest 0/h
# HOURLY RATES — generated 2026-12-17T15:18:33Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (14:18–15:18 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 0 | 0 | 0 | 0 | 4 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 0 | 0 | 0 | 0 | 4 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 0 · peak concurrent active instances in window 0 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [14:18,15:18] UTC vs prior 60 min [13:18,14:18) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 0/h vs 0/h (Δ +0/h) · claimed (production+graduation) 0/h vs 0/h (Δ +0/h) · graduation done ravi 0/h vs 0/h (Δ +0/h) · noema 0/h vs 0/h (Δ +0/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 0 vs 0 (Δ +0)

DONE by type in window: none

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 0 units, 0 worker-min in window
Proxy (lane TLDR files in window, NOT gap units): Context resp 16, Context wake 16, Production resp 14, Production wake 14, TestB resp 15, TestB wake 15

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
