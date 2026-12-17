THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 3/h · gap/side-quest 5/h
# HOURLY RATES — generated 2026-12-17T18:00:35Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (17:00–18:00 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 0 | 0 | 1 | 0 | 3 | 0 |
| graduation | ravi | 1 | 1 | 2 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 1 | 1 | 3 | 0 | 3 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 1 · peak concurrent active instances in window 1 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [17:00,18:00] UTC vs prior 60 min [16:00,17:00) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 3/h vs 3/h (Δ +0/h) · claimed (production+graduation) 1/h vs 4/h (Δ -3/h) · graduation done ravi 2/h vs 2/h (Δ +0/h) · noema 1/h vs 1/h (Δ +0/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 1 vs 2 (Δ -1)

DONE by type in window: PDF-RAISE10 (graduation) 2, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 1 | 1 | 3 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 5 units, 50 worker-min in window
- objquest148 orch-wake-evasion n-2561 10m
- objquest149 production-holds-evasion n-2563 10m
- objquest150 cal-verdict-evasion n-2564 10m
- objquest151 side-review-evasion n-2566 10m
- objquest152 review-deadline-evasion n-2569 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 14, Context wake 14, Execute resp 4, Execute wake 1, Forward resp 4, Forward wake 4, Learning resp 5, Learning wake 5, Production resp 15, Production wake 15, Reviews resp 1, Reviews wake 3, TestB resp 15, TestB wake 15

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
