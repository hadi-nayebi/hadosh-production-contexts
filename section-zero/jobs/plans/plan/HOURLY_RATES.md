THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 2/h · gap/side-quest 5/h
# HOURLY RATES — generated 2026-12-17T15:23:05Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (14:23–15:23 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 2 | 2 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 2 | 2 | 2 | 0 | 1 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 2 · peak concurrent active instances in window 1 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [14:23,15:23] UTC vs prior 60 min [13:23,14:23) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 2/h vs 1/h (Δ +1/h) · claimed (production+graduation) 2/h vs 0/h (Δ +2/h) · graduation done ravi 0/h vs 0/h (Δ +0/h) · noema 2/h vs 1/h (Δ +1/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 1 vs 1 (Δ +0)

DONE by type in window: PDF-LEGIBILITY (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | noema | 2 | 2 | 2 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 5 units, 60 worker-min in window
- queueR429 mintcrit-c51-skill-pin-gate n-2528 15m
- objquest130 object-dashboard-drop45 n-2529 10m
- queueR430 mintcrit-c52-authorship-gate n-2530 15m
- objquest131 board-gen-same-file n-2532 10m
- objquest132 rulings-gen-same-file n-2534 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 16, Context wake 16, Execute resp 4, Execute wake 6, Forward resp 2, Forward wake 2, Learning resp 2, Learning wake 2, Production resp 14, Production wake 15, Reviews resp 4, Reviews wake 5, TestB resp 15, TestB wake 16

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
