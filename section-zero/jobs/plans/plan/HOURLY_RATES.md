THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 4/h · gap/side-quest 3/h
# HOURLY RATES — generated 2026-12-17T03:17:28Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (02:17–03:17 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 2 | 3 | 0 | 0 | 0 |
| graduation | ravi | 2 | 2 | 1 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 4 | 4 | 4 | 0 | 0 | 0 |

DONE by type in window: ASSET-ADOPT (graduation) 3, PDF-FRESH-CHECK (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 2 | 2 | 1 | 0 |
| graduation | noema | 1 | 1 | 2 | 0 |
| graduation | ambiguous | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 3 units, 53 worker-min in window
- objquest28 rule21-input-landed-mirror+drop28+supervision n-2344 25m
- queueR327 skill-bias-pipeline-consumer+r1337-1348 n-2345 14m
- queueR328 stamp-deadline-mint-block+A87+r1362-1364 n-2349 14m
Proxy (lane TLDR files in window, NOT gap units): Context resp 14, Context wake 14, Execute resp 6, Execute wake 6, Forward resp 5, Forward wake 5, Learning resp 4, Learning wake 4, Production resp 17, Production wake 17, Reviews resp 3, Reviews wake 4, TestB resp 15, TestB wake 15

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
