THROUGHPUT (last 60 min): production 0/h RED · graduation 9/h · gap/side-quest 10/h
# HOURLY RATES — generated 2026-12-16T23:25:30Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (22:25–23:25 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 11 | 9 | 6 | 0 | 0 | 0 |
| graduation | ravi | 6 | 5 | 3 | 0 | 0 | 1 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 17 | 14 | 9 | 0 | 0 | 1 |

DONE by type in window: ASSET-ADOPT (graduation) 6, PDF-FRESH-CHECK (graduation) 2, PDF-LEGIBILITY (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 12 | 8 | 6 | 0 |
| graduation | noema | 5 | 6 | 3 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 6

GAP / SIDE-QUEST (hq/gap_stamps.jsonl): 10 units, 31.5 worker-min in window
- watchdog1753 r1248-verify+throughput-adopt n-2269 3m
- watchdog1753 u3t-r2-review n-2269 4m
- watchdog1758 throughput-line+gap-stamp-parser-fix 8ac0fbf7 2.25m
- watchdog1758 tldr-flaw-contract-checker+TLDR-NOEMA-v3 8ac0fbf7 2.25m
- watchdog1805 rules15-17-mirror-verify+cli-note-load n-2273 4m
- watchdog1805 flaw-empty-payload+hourly-naive-ts-neg-minutes n-2273 4m
- watchdog1813 resp-debt-census-gate n-2275 4m
- watchdog1813 d49-arbitrary-numbers-audit n-2275 3m
- watchdog1818 resp-debt-census-rerun n-2278 3m
- watchdog1818 stale-hourly-verify+r1263-answer n-2278 2m
Proxy (lane TLDR files in window, NOT gap units): Context resp 18, Context wake 18, Execute resp 9, Execute wake 11, Forward resp 6, Forward wake 10, Learning resp 6, Learning wake 6, Production resp 17, Production wake 18, Reviews wake 6, TestB resp 16, TestB wake 16

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
