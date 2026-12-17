THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 10/h · gap/side-quest 11/h
# HOURLY RATES — generated 2026-12-17T01:18:48Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (00:18–01:18 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 5 | 3 | 8 | 0 | 0 | 0 |
| graduation | ravi | 3 | 3 | 2 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 8 | 6 | 10 | 0 | 0 | 0 |

DONE by type in window: PDF-PANEL-IMAGE (graduation) 5, PDF-FRESH-CHECK (graduation) 2, ASSET-ADOPT (graduation) 2, ASSET-PLAN (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 3 | 3 | 2 | 0 |
| graduation | noema | 5 | 2 | 6 | 0 |
| graduation | ambiguous | 0 | 1 | 2 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 11 units, 71 worker-min in window
- objquest22 adopt-pages-gate+drop23+supervision n-2308 7m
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
Proxy (lane TLDR files in window, NOT gap units): Context resp 9, Context wake 9, Execute resp 12, Execute wake 12, Forward resp 12, Forward wake 12, Learning resp 5, Learning wake 5, Production resp 11, Production wake 11, Reviews resp 5, Reviews wake 5, TestB resp 8, TestB wake 8

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
