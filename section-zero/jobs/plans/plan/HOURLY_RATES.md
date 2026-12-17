THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 12/h · gap/side-quest 11/h
# HOURLY RATES — generated 2026-12-17T01:25:32Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (00:25–01:25 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 3 | 2 | 8 | 0 | 0 | 0 |
| graduation | ravi | 2 | 3 | 4 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 5 | 5 | 12 | 0 | 0 | 0 |

DONE by type in window: PDF-PANEL-IMAGE (graduation) 7, PDF-FRESH-CHECK (graduation) 2, ASSET-ADOPT (graduation) 2, ASSET-PLAN (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 2 | 3 | 4 | 0 |
| graduation | noema | 3 | 2 | 6 | 0 |
| graduation | ambiguous | 0 | 0 | 2 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 11 units, 70 worker-min in window
- watchdog1948 lane-tldr-backlog-recount+collision-draft-verify n-2311 5m
- watchdog1953 lane-tldr-landing-clear+resp-debt-census n-2312 4m
- objquest23 jobcommit-rule19-mirror+drop24+supervision n-2310 6m
- queueR315 respond-r10+r1298-1300 n-2310 9m
- queueR316 lane-tldr-batch-verify+safe-bundle-land n-2313 10m
- queueR317 deviation-consumer-pipeline-check n-2314 6m
- objquest24 rule19-mirror+expiry-carrier-parity+drop25+supervision n-2316 7m
- queueR318 asks-concept-warn+r1315 n-2317 6m
- objquest25 dashboard-textdrop-gate+merge20-26+supervision n-2319 6m
- queueR319 mirror-check-land+r1319 n-2322 5m
- queueR320 pace-guard+r1320-1322 n-2325 6m
Proxy (lane TLDR files in window, NOT gap units): Context resp 9, Context wake 10, Execute resp 13, Execute wake 13, Forward resp 13, Forward wake 14, Learning resp 6, Learning wake 6, Production resp 12, Production wake 13, Reviews resp 6, Reviews wake 6, TestB resp 8, TestB wake 9

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
