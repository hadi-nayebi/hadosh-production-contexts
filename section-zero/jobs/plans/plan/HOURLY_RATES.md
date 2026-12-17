THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 1/h · gap/side-quest 8/h
# HOURLY RATES — generated 2026-12-17T02:29:12Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (01:29–02:29 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 1 | 1 | 0 | 0 | 0 | 0 |
| graduation | ravi | 0 | 0 | 1 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 1 | 1 | 1 | 0 | 0 | 0 |

DONE by type in window: PDF-PANEL-IMAGE (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 0 | 0 | 1 | 0 |
| graduation | noema | 1 | 1 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 8 units, 89 worker-min in window
- queueR321 review-agreement-lane-ownership+r1323-1326 n-2327 6m
- queueR322 mirror-consumer+r1327 n-2329 6m
- queueR323 rule20-consumer+r1328-D57 n-2333 6m
- objquest26 dashboard-drop-evasion-gate+drop27+supervision n-2334 28m
- queueR324 land-corrected-packs-r323+objquest26 n-2335 7m
- objquest27 rule20-jobcommit-mirror+supervision n-2337 18m
- queueR325 ledger-reactivation-release+r1329-1333 n-2338 9m
- queueR326 A76-by-vocab+history-census+r1332-1336 n-2341 9m
Proxy (lane TLDR files in window, NOT gap units): Context resp 5, Context wake 5, Execute resp 3, Execute wake 5, Forward resp 7, Forward wake 7, Learning resp 5, Learning wake 5, Production resp 4, Production wake 5, Reviews resp 5, Reviews wake 5, TestB resp 4, TestB wake 4

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
