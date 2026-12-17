THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 3/h · gap/side-quest 12/h
# HOURLY RATES — generated 2026-12-17T16:57:45Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (15:57–16:57 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 0 | 1 | 0 | 2 | 1 |
| graduation | ravi | 2 | 2 | 2 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 4 | 2 | 3 | 0 | 2 | 1 |

PARALLEL: claimed now 1 held by 1 named claimer(s) · distinct named claimers claiming in window 4 · peak concurrent active instances in window 2 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [15:57,16:57] UTC vs prior 60 min [14:57,15:57) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 3/h vs 4/h (Δ -1/h) · claimed (production+graduation) 4/h vs 3/h (Δ +1/h) · graduation done ravi 2/h vs 0/h (Δ +2/h) · noema 1/h vs 4/h (Δ -3/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 2 vs 2 (Δ +0)

DONE by type in window: PDF-LEGIBILITY (graduation) 2, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 4 | 2 | 3 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 2

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 12 units, 124 worker-min in window
- watchdog1053 watchdog1053-mintcrit-shape-evasion n-2543 14m
- objquest137 lesson-exit-check-shape-evasion n-2544 10m
- objquest138 skill-bias-check-shape-evasion n-2545 10m
- objquest139 types-lint-shape-evasion n-2546 10m
- objquest140 font-pin-check-shape-evasion n-2550 10m
- objquest141 liaison-check-shape-evasion n-2551 10m
- objquest142 isolation-check-shape-evasion n-2553 10m
- objquest143 mirror-comment-wiring n-2554 10m
- objquest144 spot-check-evasion n-2555 10m
- objquest145 repeat-warn-evasion n-2556 10m
- objquest146 workclaim-check-evasion n-2558 10m
- objquest147 history-injection-evasion n-2559 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 19, Execute resp 4, Execute wake 1, Forward resp 4, Forward wake 5, Learning resp 4, Learning wake 4, Production resp 19, Production wake 19, Reviews resp 2, Reviews wake 5, TestB resp 20, TestB wake 20

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
