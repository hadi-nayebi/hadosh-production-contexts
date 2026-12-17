THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 2/h · gap/side-quest 6/h
# HOURLY RATES — generated 2026-12-17T00:46:28Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (23:46–00:46 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 8 | 7 | 1 | 0 | 2 | 0 |
| graduation | ravi | 7 | 5 | 1 | 0 | 0 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 15 | 12 | 2 | 0 | 2 | 1 |

DONE by type in window: ASSET-ADOPT (graduation) 2

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 7 | 5 | 1 | 0 |
| graduation | noema | 6 | 5 | 1 | 0 |
| graduation | ambiguous | 2 | 2 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 6 units, 31 worker-min in window
- watchdog1838 fresh-mirror-mint-u9-u12 n-2289 6m
- watchdog1838 resp-debt-census-verify n-2289 2m
- watchdog1849 kill-claimable-verify+resp-debt-census n-2292 5m
- watchdog1854 workclaim-expiry-census+resp-debt-census+fresh-claimable-verify n-2294 5m
- watchdog1859 panel-calibration-census+workclaim-expiry-recount+fresh-verify n-2298 6m
- objquest22 adopt-pages-gate+drop23+supervision n-2308 7m
Proxy (lane TLDR files in window, NOT gap units): Context resp 7, Context wake 7, Execute resp 5, Execute wake 6, Forward resp 5, Forward wake 5, Learning resp 3, Learning wake 3, Production resp 7, Production wake 7, Reviews resp 4, Reviews wake 4, TestB resp 6, TestB wake 6

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
