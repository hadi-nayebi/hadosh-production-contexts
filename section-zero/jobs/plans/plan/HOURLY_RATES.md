THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 0/h · gap/side-quest 4/h
# HOURLY RATES — generated 2026-12-17T18:11:37Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (17:11–18:11 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 0 | 0 | 0 | 0 | 3 | 0 |
| graduation | ravi | 1 | 1 | 0 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 1 | 1 | 0 | 0 | 3 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 1 · peak concurrent active instances in window 1 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [17:11,18:11] UTC vs prior 60 min [16:11,17:11) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 0/h vs 6/h (Δ -6/h) · claimed (production+graduation) 1/h vs 4/h (Δ -3/h) · graduation done ravi 0/h vs 4/h (Δ -4/h) · noema 0/h vs 2/h (Δ -2/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 1 vs 2 (Δ -1)

DONE by type in window: none

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 1 | 1 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 4 units, 40 worker-min in window
- objquest150 cal-verdict-evasion n-2564 10m
- objquest151 side-review-evasion n-2566 10m
- objquest152 review-deadline-evasion n-2569 10m
- objquest153 nearest-pair-u10-r15 n-2571 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 11, Execute resp 11, Execute wake 1, Forward resp 4, Forward wake 4, Learning resp 4, Learning wake 4, Production resp 12, Production wake 12, Reviews wake 2, TestB resp 12, TestB wake 12

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
