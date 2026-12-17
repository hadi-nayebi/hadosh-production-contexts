THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 4/h · gap/side-quest 8/h
# HOURLY RATES — generated 2026-12-17T17:23:03Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (16:23–17:23 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 1 | 1 | 1 | 0 | 2 | 0 |
| graduation | ravi | 2 | 2 | 3 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 3 | 3 | 4 | 0 | 2 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 3 · peak concurrent active instances in window 2 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [16:23,17:23] UTC vs prior 60 min [15:23,16:23) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 4/h vs 3/h (Δ +1/h) · claimed (production+graduation) 3/h vs 3/h (Δ +0/h) · graduation done ravi 3/h vs 0/h (Δ +3/h) · noema 1/h vs 3/h (Δ -2/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 2 vs 2 (Δ +0)

DONE by type in window: PDF-RAISE10 (graduation) 1, PDF-LEGIBILITY (graduation) 1, OPS-LANE-WAKEUP (graduation) 1, OPS-LANE-RESPOND (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 3 | 3 | 4 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 8 units, 80 worker-min in window
- objquest142 isolation-check-shape-evasion n-2553 10m
- objquest143 mirror-comment-wiring n-2554 10m
- objquest144 spot-check-evasion n-2555 10m
- objquest145 repeat-warn-evasion n-2556 10m
- objquest146 workclaim-check-evasion n-2558 10m
- objquest147 history-injection-evasion n-2559 10m
- objquest148 orch-wake-evasion n-2561 10m
- objquest149 production-holds-evasion n-2563 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 19, Context wake 19, Execute resp 3, Execute wake 1, Forward resp 2, Forward wake 2, Learning resp 3, Learning wake 3, Production resp 18, Production wake 18, Reviews resp 2, Reviews wake 4, TestB resp 19, TestB wake 19

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
