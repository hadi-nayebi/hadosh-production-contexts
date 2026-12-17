THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 4/h · gap/side-quest 7/h
# HOURLY RATES — generated 2026-12-17T16:22:44Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (15:22–16:22 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 1 | 0 | 4 | 0 | 2 | 0 |
| graduation | ravi | 2 | 2 | 0 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 3 | 2 | 4 | 0 | 2 | 0 |

PARALLEL: claimed now 0 held by 0 named claimer(s) · distinct named claimers claiming in window 3 · peak concurrent active instances in window 2 (13 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

SUPERVISING (current 60 min [15:22,16:22] UTC vs prior 60 min [14:22,15:22) UTC, same instance stamps; Δ = current − prior, no threshold): done (production+graduation) 4/h vs 2/h (Δ +2/h) · claimed (production+graduation) 3/h vs 2/h (Δ +1/h) · graduation done ravi 0/h vs 0/h (Δ +0/h) · noema 4/h vs 2/h (Δ +2/h) · pool 0/h vs 0/h (Δ +0/h) · peak concurrent active 2 vs 2 (Δ +0)

DONE by type in window: OPS-LANE-WAKEUP (graduation) 2, PDF-SEGMENT (graduation) 1, PDF-LEGIBILITY (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 3 | 2 | 1 | 0 |
| graduation | noema | 0 | 0 | 3 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 1

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 7 units, 71 worker-min in window
- objquest133 dashboard-heading-evasion n-2535 10m
- objquest134 clone-mint-dirty-fill n-2537 10m
- queueR431 mintcrit-c55-graduated-mark-gate n-2538 15m
- watchdog1038 mintcrit-pass2-legibility-u9r14-u14r13 n-2539 7m
- objquest135 layer-ledger-backfill-blind n-2540 10m
- watchdog1048 checker-cli-exact-resp-debt-tldr-flaw n-2541 9m
- objquest136 flaw-check-shape-evasion n-2542 10m
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 18, Forward wake 3, Learning resp 1, Learning wake 2, Production resp 19, Production wake 19, Reviews wake 1, TestB resp 19, TestB wake 20

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
