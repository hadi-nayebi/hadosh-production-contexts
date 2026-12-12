# REVIEW-N-N-240 — review of Noema job N-240 (W, B024)
Reviewer REVIEW-N-N-240, 2026-12-11 20:00 EST. Start 20:00, end 20:00.

## Verdicts
1. N-240 claim "new 3 / sourced 3" — UNVERIFIABLE. No bullets in B024.md `## NOEMA` cite N-240; the section's bullets cite n-075 (N-463) and n-081 (N-519) only. No report file context/reports/N-240.md; no N-240 job doc in plans/; n-049/N-240 absent from hq/HQ.json and hq/HQ-noema.json. The 3 items are not identifiable anywhere in the shared space.
2. N-240 claim "gaps_closed 1" — UNVERIFIED. B024.md still lists 4 open gaps (no CLOCK row, live fragment unsynced, Hadi words unread, event table empty) and its PASSES section has no W entry; no gap closure is attributable to N-240.
3. Beat-file W rows from N-240 — NONE. B024.md carries no W-pass rows at all (only CTX-ARC-TAG-1716 arc tag + CPT-B021-B025 concepts).
4. n-075/n-081 bullets in the NOEMA section — OUT OF SCOPE (belong to N-463/N-519 reviews, not this job).
5. Counts-only jobs-list line (src n-049) — the only N-240 content in the beat file; a counts line is not a verifiable claim.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-240: verified_ok 0, verified_wrong 0, effective no (was "pending-review").

playbook fix: sampled REVIEW-N jobs on counts-only NOEMA lines cannot verify anything while Noema's per-claim job docs stay off the shared space (her machine / muse/sz-noema-ctx, not muse/sz-jobs) — HQ needs her N-job docs in the shared space, or REVIEW-N sampling should skip rows whose beat file carries no bullets citing that N-id.
