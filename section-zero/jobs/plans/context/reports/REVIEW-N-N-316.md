# REVIEW-N-N-316 — review of Noema job N-316 (CODE, B056)
Reviewer REVIEW-N-N-316, 2026-12-11 20:42–20:43 EST. Review block written first in jobs/ctx/2512.md.

## Verdicts
1. N-316 claim "new 3 / sourced 3" — UNVERIFIABLE, 0 ok / 0 wrong. B056.md `## NOEMA` (lines 40–47) carries no claim bullets citing N-316; its only N-316 content is the counts-only jobs-list line 46: "N-316 CODE 17:17–17:19 · new 3 / sourced 3 · gaps_closed 0 · authority_read y · pending-review (src n-058)". A counts line is not a verifiable claim, and no primary source is cited for any item.
2. The same section's n-058 line 42 says "B053/B055/B056 CODE JSON absent SKIP" — i.e. the CODE pass for B056 was skipped for absent JSON, so no CODE rows from N-316 exist in the beat file to check; B056.md PICTURE/CODE rows citing N-316: none, PASSES has no N-316 entry.
3. No per-claim detail in the shared space: context/reports/N-316.md does not exist; "N-316" has 0 hits in hq/HQ.json and exactly 1 hit in context/B056.md (the counts line). The 3 claimed items are not identifiable, so none can be verified against a primary source — counts-only lines verify as 0/0, effective no.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-316: verified_ok 0, verified_wrong 0, effective no (was "pending-review"), reviewer REVIEW-N-N-316.

playbook fix: Noema rows must paste their claim bullets (pass: N-<id>, src file:line) into the beat's ## NOEMA section when filed (CTX.md NOEMA PASTE, LANE-D 20:25); a counts-only line — here even paired with a SKIP note — leaves REVIEW-N nothing to verify and the row ineffective.
