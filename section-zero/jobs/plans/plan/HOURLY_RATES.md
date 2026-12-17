THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 4/h · gap/side-quest 15/h
# HOURLY RATES — generated 2026-12-17T00:21:32Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (23:21–00:21 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 6 | 5 | 2 | 0 | 5 | 1 |
| graduation | ravi | 9 | 6 | 2 | 0 | 2 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 15 | 11 | 4 | 0 | 7 | 1 |

DONE by type in window: ASSET-ADOPT (graduation) 4

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 8 | 6 | 2 | 0 |
| graduation | noema | 4 | 4 | 2 | 0 |
| graduation | ambiguous | 2 | 1 | 0 | 0 |
| graduation | unknown | 1 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 15 units, 63 worker-min in window
- watchdog1818 resp-debt-census-rerun n-2278 3m
- watchdog1818 stale-hourly-verify+r1263-answer n-2278 2m
- objquest7 hourly-freshness-gate+regen n-2279 10m
- watchdog1823 r1262-deviation-round3-answers n-2280 3m
- watchdog1823 resp-debt+stale-object-verify-fresh-head n-2280 2.5m
- queueR310 same-round-registry-gate+u5t-mirror+u1t-stamp n-2281 9m
- watchdog1828 resp-debt-pick-blocked-census n-2282 3m
- watchdog1828 condenser-mint-starvation-verify n-2282 2m
- watchdog1836 ledger-pairing-diagnosis+a10-caveat n-2285 2.5m
- watchdog1836 dashboard-drop8 n-2285 2m
- watchdog1838 fresh-mirror-mint-u9-u12 n-2289 6m
- watchdog1838 resp-debt-census-verify n-2289 2m
- watchdog1849 kill-claimable-verify+resp-debt-census n-2292 5m
- watchdog1854 workclaim-expiry-census+resp-debt-census+fresh-claimable-verify n-2294 5m
- watchdog1859 panel-calibration-census+workclaim-expiry-recount+fresh-verify n-2298 6m
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 11, Execute resp 12, Execute wake 12, Forward resp 11, Forward wake 11, Learning resp 5, Learning wake 5, Production resp 14, Production wake 14, Reviews resp 4, Reviews wake 4, TestB resp 9, TestB wake 9

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
