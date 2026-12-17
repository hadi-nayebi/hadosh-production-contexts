THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 7/h · gap/side-quest 3/h
# HOURLY RATES — generated 2026-12-17T03:27:55Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (02:27–03:27 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 2 | 2 | 3 | 0 | 0 | 0 |
| graduation | ravi | 2 | 2 | 4 | 0 | 0 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 4 | 4 | 7 | 0 | 0 | 0 |

DONE by type in window: ASSET-ADOPT (graduation) 5, PDF-PANEL-IMAGE (graduation) 1, PDF-FRESH-CHECK (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 2 | 2 | 4 | 0 |
| graduation | noema | 1 | 1 | 2 | 0 |
| graduation | ambiguous | 1 | 1 | 1 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 3 units, 53 worker-min in window
- objquest28 rule21-input-landed-mirror+drop28+supervision n-2344 25m
- queueR327 skill-bias-pipeline-consumer+r1337-1348 n-2345 14m
- queueR328 stamp-deadline-mint-block+A87+r1362-1364 n-2349 14m
Proxy (lane TLDR files in window, NOT gap units): Context resp 15, Context wake 15, Execute resp 8, Execute wake 8, Forward resp 5, Forward wake 5, Learning resp 5, Learning wake 5, Production resp 19, Production wake 19, Reviews resp 4, Reviews wake 4, TestB resp 19, TestB wake 19

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
