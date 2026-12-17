THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 3/h · gap/side-quest 14/h
# HOURLY RATES — generated 2026-12-17T16:27:34Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (15:27–16:27 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 1 | 0 | 2 | 0 | 3 | 0 |
| graduation | ravi | 4 | 2 | 1 | 0 | 0 | 2 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 5 | 2 | 3 | 0 | 3 | 2 |

PARALLEL: claimed now 2 held by 2 named claimer(s) · distinct named claimers claiming in window 5 · peak concurrent active instances in window 2 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [15:27,16:27] UTC vs prior 60 min [14:27,15:27) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 3/h vs 4/h (Δ -1/h) · claimed (production+graduation) 5/h vs 1/h (Δ +4/h) · graduation done ravi 1/h vs 0/h (Δ +1/h) · noema 2/h vs 4/h (Δ -2/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 2 vs 2 (Δ +0)

DONE by type in window: PDF-LEGIBILITY (graduation) 2, PDF-SEGMENT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 5 | 2 | 2 | 0 |
| graduation | noema | 0 | 0 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 14 units, 145 worker-min in window
- objquest133 dashboard-heading-evasion n-2535 10m
- objquest134 clone-mint-dirty-fill n-2537 10m
- queueR431 mintcrit-c55-graduated-mark-gate n-2538 15m
- watchdog1038 mintcrit-pass2-legibility-u9r14-u14r13 n-2539 7m
- objquest135 layer-ledger-backfill-blind n-2540 10m
- watchdog1048 checker-cli-exact-resp-debt-tldr-flaw n-2541 9m
- objquest136 flaw-check-shape-evasion n-2542 10m
- watchdog1053 watchdog1053-mintcrit-shape-evasion n-2543 14m
- objquest137 lesson-exit-check-shape-evasion n-2544 10m
- objquest138 skill-bias-check-shape-evasion n-2545 10m
- objquest139 types-lint-shape-evasion n-2546 10m
- objquest140 font-pin-check-shape-evasion n-2550 10m
- objquest141 liaison-check-shape-evasion n-2551 10m
- objquest142 isolation-check-shape-evasion n-2553 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 19, Context wake 19, Execute resp 3, Execute wake 1, Forward resp 7, Forward wake 7, Learning resp 5, Learning wake 5, Production resp 19, Production wake 19, Reviews wake 2, TestB resp 20, TestB wake 20

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
