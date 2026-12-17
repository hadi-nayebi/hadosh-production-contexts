THROUGHPUT (last 60 min): production 0/h ✅ caught up → graduation is the bottleneck · graduation 7/h · gap/side-quest 18/h
# HOURLY RATES — generated 2026-12-17T00:08:43Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (23:08–00:08 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.
Production state: production caught up: coverage gaps 0, 15 held-for-calibration (coverage.py live); idle production capacity → graduation

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 4 | 3 | 5 | 0 | 8 | 1 |
| graduation | ravi | 10 | 7 | 2 | 0 | 2 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 14 | 10 | 7 | 0 | 10 | 1 |

DONE by type in window: ASSET-ADOPT (graduation) 7

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 8 | 7 | 2 | 0 |
| graduation | noema | 4 | 3 | 5 | 0 |
| graduation | unknown | 2 | 0 | 0 | 0 |
Cross-side claims in window (instance side -> worker side): none

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 18 units, 72 worker-min in window
- watchdog1805 rules15-17-mirror-verify+cli-note-load n-2273 4m
- watchdog1805 flaw-empty-payload+hourly-naive-ts-neg-minutes n-2273 4m
- watchdog1813 resp-debt-census-gate n-2275 4m
- watchdog1813 d49-arbitrary-numbers-audit n-2275 3m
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
Proxy (lane TLDR files in window, NOT gap units): Context resp 10, Context wake 11, Execute resp 13, Execute wake 13, Forward resp 12, Forward wake 12, Learning resp 4, Learning wake 5, Production resp 16, Production wake 16, Reviews resp 4, Reviews wake 4, TestB resp 9, TestB wake 9

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
