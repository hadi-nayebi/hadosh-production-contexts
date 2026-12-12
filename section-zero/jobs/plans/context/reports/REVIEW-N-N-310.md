# REVIEW-N-N-310 — review of Noema job N-310 (CODE, B050)
Reviewer REVIEW-N-N-310, 2026-12-11 20:12–20:13 EST. Start 20:12, end 20:13.

## Verdicts
1. N-310 claim "new 3 / sourced 3" — UNVERIFIABLE. No bullets in B050.md `## NOEMA` cite N-310; the section's only N-310 content is the counts-only jobs-list line "N-310 CODE 17:17–17:19 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-058)". A counts line is not a verifiable claim. No report file context/reports/N-310.md; no N-310 job doc in plans/; "N-310" absent from hq/HQ.json (0 hits). The 3 items are not identifiable anywhere in the shared space.
2. N-310 claim "gaps_closed 1" — UNVERIFIED. B050.md still lists gaps_open 9 and its GAPS section still carries the same open gaps (film_range unmeasured, H pass not done, C pass every 0.5 s not done, pins.json/fleet.py unread); no gap closure is attributable to N-310, and its PASSES section has no N-310 entry.
3. Beat-file CODE rows from N-310 — NONE. B050.md carries no CODE-pass rows citing N-310 (its PICTURE/recipe rows cite CTX-W-B050 and computer/ sources, not N-310).
4. n-058 bullet in the NOEMA section ("Key defects: B049/B050 12 rays cutter missing vs 13-arrow rule") — OUT OF SCOPE as an N-310 claim: it cites the HQ message n-058, not the N-310 job id, carries no per-claim detail, and no N-310 claim bullet exists to check against the primary source.
5. Counts-only jobs-list line (src n-058) — the only N-310 content in the beat file; counts-only lines verify as 0/0 per the REVIEW-N rule.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=0 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-310: verified_ok 0, verified_wrong 0, effective no (was "pending-review").

playbook fix: sampled REVIEW-N jobs on counts-only NOEMA lines cannot verify anything while Noema's per-claim job docs stay off the shared space (her machine / muse/sz-noema-ctx, not muse/sz-jobs) — HQ needs her N-job docs in the shared space, or REVIEW-N sampling should skip rows whose beat file carries no bullets citing that N-id.
