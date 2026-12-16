# HOURLY RATES — generated 2026-12-16T22:52:03Z by core/jobs/hourly_rates.py; do not hand-edit

Window: last 60 min (21:52–22:52 UTC). Source: job_instances history stamps.
Buckets: production = run_kind production · graduation = run_kind test (star attempts) · adopted separate.

| bucket | side | claimed | submitted | done | rejected | claimable now | claimed now |
|---|---|---:|---:|---:|---:|---:|---:|
| graduation | noema | 13 | 10 | 6 | 0 | 2 | 0 |
| graduation | ravi | 2 | 0 | 0 | 0 | 1 | 0 |
| **production total** | both | 0 | 0 | 0 | 0 | 0 | 0 |
| **graduation total** | both | 15 | 10 | 6 | 0 | 3 | 0 |

DONE by type in window: ASSET-PLAN (graduation) 3, PDF-FRESH-CHECK (graduation) 2, PDF-LEGIBILITY (graduation) 1

By worker side (claimed_by, n-2265: instance side != worker side;
claimed_by is the last claimer, Reviews/Learning claimers are ambiguous):
| bucket | worker side | claimed | submitted | done | rejected |
|---|---|---:|---:|---:|---:|
| graduation | ravi | 8 | 3 | 3 | 0 |
| graduation | noema | 7 | 7 | 3 | 0 |
Cross-side claims in window (instance side -> worker side): graduation noema->ravi 6

GAP / SIDE-QUEST: UNINSTRUMENTED — no hq/gap_stamps.jsonl yet; gap units land as
notes/checker commits, not instances, so no stamp exists to count and any number
here would be invented. Fix (r-1246): each gap stream appends one JSON line
{ts, stream, unit, sha, minutes} to hq/gap_stamps.jsonl in the unit's own commit.
Proxy (lane TLDR files in window, NOT gap units): Context resp 17, Context wake 18, Execute resp 8, Execute wake 8, Forward resp 3, Forward wake 3, Learning resp 2, Learning wake 2, Production resp 18, Production wake 19, Reviews wake 2, TestB resp 18, TestB wake 18

Reading: claimed = started in window; done = cross-reviewed in window (work may predate it).
Production claimable 0 with coverage complete/held is not starvation; graduation claimable
all on one side is allocation, named in PIPELINE.md RED lines.
