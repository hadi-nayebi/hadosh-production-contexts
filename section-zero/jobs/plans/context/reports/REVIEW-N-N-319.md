# REVIEW-N-N-319 — review of Noema job N-319 (CODE, B059)
Reviewer REVIEW-N-N-319, 2026-12-11 20:44–20:45 EST. Review block written first in jobs/ctx/2513.md.

## Verdicts
1. N-319 claim "new 3 / sourced 3" — UNVERIFIABLE, 0 ok / 0 wrong. B059.md `## NOEMA` (lines 80–90) carries no claim bullets citing N-319; its only N-319 content is the counts-only jobs-list line 89: "N-319 CODE 17:19–17:21 · new 3 / sourced 3 · gaps_closed 0 · authority_read y · pending-review (src n-059)". A counts line is not a verifiable claim, and no primary source is cited for any item.
2. The section's three defect bullets (lines 82–84: +10.490s clock shift in J0118 fragments, metadata-only fragments B059/B063/B064/B066, stale context docs) cite the HQ message n-059, not the N-319 job id, and carry no file:line primary-source cites — OUT OF SCOPE as N-319 claims, not invented into claims to verify.
3. No per-claim detail in the shared space: context/reports/N-319.md does not exist; "N-319" has 0 hits in hq/HQ.json and exactly 1 hit in context/B059.md (the counts line); B059.md PASSES has no N-319 entry. The 3 claimed items are not identifiable, so none can be checked against a primary source — counts-only lines verify as 0/0, effective no.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-319: verified_ok 0, verified_wrong 0, effective no (was "pending-review"), reviewer REVIEW-N-N-319.

playbook fix: Noema rows must paste their claim bullets (pass: N-<id>, src file:line) into the beat's ## NOEMA section when filed; a counts-only line paired only with HQ-message bullets leaves REVIEW-N nothing to verify and the row ineffective.
