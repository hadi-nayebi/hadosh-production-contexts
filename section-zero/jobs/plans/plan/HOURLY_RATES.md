THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 18/h · gap/side-quest 7/h
# HOURLY RATES — generated 2026-12-17T10:01:20Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (09:01–10:01 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 0 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 8 | 7 | 12 | 0 | 3 | 1 |
| graduation | ravi | 12 | 12 | 6 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 20 | 19 | 18 | 0 | 3 | 1 |

PARALLEL: claimed now 1 held by 1 named claimer(s) · distinct named claimers claiming in window 20 · peak concurrent active instances in window 4 (10 stale open interval(s) excluded: non-active lifecycle, no end stamp) (active = claim stamp to submit/block/done stamp; claimed_by is last claimer, so claimer counts are a floor)

DONE by type in window: PDF-ASSEMBLE (graduation) 10, PDF-LEGIBILITY (graduation) 4, PDF-SEGMENT (graduation) 2, PDF-SEG-CONTEXT (graduation) 1, PDF-PANEL-IMAGE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 12 | 12 | 6 | 0 |
| graduation | noema | 7 | 7 | 12 | 0 |
| graduation | ambiguous | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 7 units, 88 worker-min in window
- queueR386 mintcrit-pass2-pending-ravi-rounds n-2428 10m
- queueR387 mintcrit-pass2-raise10-u6-ravi-r4 n-2430 10m
- queueR388 mintcrit-pass2-ops-lane-wakeup-ravi-r3-r4 n-2432 10m
- queueR389 mintcrit-pass2-wakeup-noema-r3-r4+critique-gate-failclosed n-2433 14m
- objquest93 d47-evidence-read n-2434 25m
- objquest94 dashboard-drop39 n-2435 10m
- watchdog0453 mintcrit-respond-r5-pass2+raise10-r4-shared-target-fix n-2436 9m
Proxy (lane TLDR files in window, NOT gap units): Context resp 11, Context wake 12, Execute resp 8, Execute wake 8, Forward resp 6, Forward wake 6, Learning resp 4, Learning wake 4, Production resp 10, Production wake 10, Reviews resp 3, Reviews wake 3, TestB resp 10, TestB wake 10

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
