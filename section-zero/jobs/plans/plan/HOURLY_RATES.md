THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 7/h · gap/side-quest 11/h
# HOURLY RATES — generated 2026-12-17T02:00:58Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (01:00–02:00 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 3 | 0 | 3 | 0 | 1 | 0 |
| graduation | ravi | 0 | 1 | 4 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 3 | 1 | 7 | 0 | 1 | 0 |

DONE by type in window: PDF-PANEL-IMAGE (graduation) 6, ASSET-PLAN (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 0 | 1 | 4 | 0 |
| graduation | noema | 2 | 0 | 3 | 0 |
| graduation | unknown | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 11 units, 89 worker-min in window
- queueR317 deviation-consumer-pipeline-check n-2314 6m
- objquest24 rule19-mirror+expiry-carrier-parity+drop25+supervision n-2316 7m
- queueR318 asks-concept-warn+r1315 n-2317 6m
- objquest25 dashboard-textdrop-gate+merge20-26+supervision n-2319 6m
- queueR319 mirror-check-land+r1319 n-2322 5m
- queueR320 pace-guard+r1320-1322 n-2325 6m
- queueR321 review-agreement-lane-ownership+r1323-1326 n-2327 6m
- queueR322 mirror-consumer+r1327 n-2329 6m
- queueR323 rule20-consumer+r1328-D57 n-2333 6m
- objquest26 dashboard-drop-evasion-gate+drop27+supervision n-2334 28m
- queueR324 land-corrected-packs-r323+objquest26 n-2335 7m
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 11, Execute resp 6, Execute wake 6, Forward resp 9, Forward wake 9, Learning resp 3, Learning wake 3, Production resp 10, Production wake 10, Reviews resp 5, Reviews wake 5, TestB resp 10, TestB wake 10

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
