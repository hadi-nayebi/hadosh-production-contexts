# REVIEW-N-N-328 — review of Noema job N-328 (CODE, B068)
Reviewer REVIEW-N-N-328, 2026-12-11 20:47–20:48 EST. Start 20:47, end 20:48.

## Verdicts
1. N-328 claim "new 3 / sourced 3" — UNVERIFIABLE. No bullets in B068.md `## NOEMA` cite N-328; the section's only N-328 content is the counts-only jobs-list line "N-328 CODE 17:19–17:21 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-060)". A counts line is not a verifiable claim. No report file context/reports/N-328.md; "N-328" absent from hq/HQ.json. The 3 items are not identifiable anywhere in the shared space.
2. N-328 claim "gaps_closed 1" — UNVERIFIED. B068.md still lists gaps_open 1, its GAPS section still carries the open THIRTEEN-ARROW gap, and its PASSES section has no N-328 entry; no gap closure is attributable to N-328.
3. Beat-file CODE rows from N-328 — NONE. B068.md carries no CODE-pass rows citing N-328 (its rows cite CTX-ARC-TAG-1716 / CTX-CPT-B066-B070, not N-328).
4. n-060 bullet in the NOEMA section ("Defects: b066-072/b073-077 picture empty nodes/signals/cues/tracks {} (B067/B068/B071/B072/B074)") — OUT OF SCOPE as an N-328 claim: it cites the HQ message n-060, not the N-328 job id, carries no per-claim detail, and no N-328 claim bullet exists to check against the primary source.
5. Counts-only jobs-list line (src n-060) — the only N-328 content in the beat file; counts-only lines verify as 0/0 per the REVIEW-N rule.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-328: verified_ok 0, verified_wrong 0, effective no (was "pending-review").

playbook fix: sampled REVIEW-N jobs on counts-only NOEMA lines cannot verify anything while Noema's per-claim job docs stay off the shared space (her machine / muse/sz-noema-ctx, not muse/sz-jobs) — HQ needs her N-job docs in the shared space, or REVIEW-N sampling should skip rows whose beat file carries no bullets citing that N-id.
