# HOURLY RATES — generated 2026-12-16T22:43:07Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (21:43–22:43 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 11 | 7 | 3 | 0 | 2 | 4 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 11 | 7 | 3 | 0 | 2 | 4 |

DONE by type in window: ASSET-PLAN (graduation) 3

GAP / SIDE-QUEST: UNINSTRUMENTED — gap units land as notes/checker commits, not instances,
so no stamp exists to count; any number here would be invented. Fix: gap streams stamp a
one-line record (stream, unit, landed sha, minutes) the same commit as the unit.
Proxy (lane TLDR files in window, NOT gap units): Execute resp 3, Execute wake 5, Reviews wake 1

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
