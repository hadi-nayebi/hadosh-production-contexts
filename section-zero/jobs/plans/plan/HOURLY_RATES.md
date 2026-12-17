THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 3/h · gap/side-quest 13/h
# HOURLY RATES — generated 2026-12-17T16:52:26Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (15:52–16:52 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 1 | 0 | 1 | 0 | 3 | 0 |
| graduation | ravi | 2 | 2 | 2 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 3 | 2 | 3 | 0 | 3 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 3 · peak concurrent active instances in window 2 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [15:52,16:52] UTC vs prior 60 min [14:52,15:52) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 3/h vs 4/h (Δ -1/h) · claimed (production+graduation) 3/h vs 3/h (Δ +0/h) · graduation done ravi 2/h vs 0/h (Δ +2/h) · noema 1/h vs 4/h (Δ -3/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 2 vs 2 (Δ +0)

DONE by type in window: PDF-LEGIBILITY (graduation) 2, OPS-LANE-WAKEUP (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 3 | 2 | 3 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 13 units, 133 worker-min in window
- watchdog1048 checker-cli-exact-resp-debt-tldr-flaw n-2541 9m
- objquest136 flaw-check-shape-evasion n-2542 10m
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
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 19, Execute resp 4, Execute wake 1, Forward resp 5, Forward wake 5, Learning resp 5, Learning wake 5, Production resp 20, Production wake 20, Reviews resp 2, Reviews wake 4, TestB resp 19, TestB wake 19

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
