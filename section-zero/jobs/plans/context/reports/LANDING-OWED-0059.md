# LANDING-OWED-0059 (row 5831) — producer report learn1813-1213

2026-12-13 18:22 EST, owner ravi, json_writes 0.

## STATS
- landing_owed before: 20 (2026-12-13 06:40, row objective)
- landing_owed after: 0; landing_enqueued 0; landing_owed_not_enqueued 0; landing_landed_ledger 304
- named owed list: empty (nothing to enqueue or close)

## CLAIMS
- Re-measured with `plans/context/jobstats.py --counts-only` at 18:16 EST before settling; STALE queue flag alone was not treated as proof (L-636).
- Debt drained by the landing process since 06:40, not by this run; row settled done-unreviewed as stale-satisfied, no stage_writer writes.
