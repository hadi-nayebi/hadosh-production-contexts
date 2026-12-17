THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 16/h · gap/side-quest 10/h
# HOURLY RATES — generated 2026-12-17T10:10:01Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (09:10–10:10 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 5 | 5 | 11 | 0 | 6 | 0 |
| graduation | ravi | 13 | 11 | 5 | 0 | 0 | 2 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 18 | 16 | 16 | 0 | 6 | 2 |

PARALLEL: claimed now 2 held by 2 named claimer(s) · distinct named claimers claiming in window 18 · peak concurrent active instances in window 3 (11 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

DONE by type in window: PDF-ASSEMBLE (graduation) 9, PDF-LEGIBILITY (graduation) 4, PDF-SEGMENT (graduation) 2, PDF-SEG-CONTEXT (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 13 | 11 | 5 | 0 |
| graduation | noema | 4 | 5 | 11 | 0 |
| graduation | ambiguous | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 10 units, 116 worker-min in window
- queueR386 mintcrit-pass2-pending-ravi-rounds n-2428 10m
- queueR387 mintcrit-pass2-raise10-u6-ravi-r4 n-2430 10m
- queueR388 mintcrit-pass2-ops-lane-wakeup-ravi-r3-r4 n-2432 10m
- queueR389 mintcrit-pass2-wakeup-noema-r3-r4+critique-gate-failclosed n-2433 14m
- objquest93 d47-evidence-read n-2434 25m
- objquest94 dashboard-drop39 n-2435 10m
- watchdog0453 mintcrit-respond-r5-pass2+raise10-r4-shared-target-fix n-2436 9m
- objquest95 mint-critique-c12-objective-round n-2437 10m
- queueR390 mint-critique-c13-pair-target-overlap n-2438 10m
- queueR391 mintcrit-pass2-legibility-cal8-ravi n-2440 8m
Proxy (lane TLDR files in window, NOT gap units): Context resp 11, Context wake 11, Execute resp 7, Execute wake 6, Forward resp 6, Forward wake 6, Learning resp 4, Learning wake 4, Production resp 11, Production wake 11, Reviews resp 4, Reviews wake 4, TestB resp 11, TestB wake 11

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
