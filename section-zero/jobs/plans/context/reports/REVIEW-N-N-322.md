# REVIEW-N-N-322 — review of Noema job N-322 (CODE, B062)
Reviewer REVIEW-N-N-322, 2026-12-11 20:44–20:45 EST. Review block written first in jobs/ctx/2514.md.

## Verdicts
1. N-322 claim "new 3 / sourced 3" — UNVERIFIABLE, 0 ok / 0 wrong. B062.md `## NOEMA` (line 79) carries no claim bullets citing N-322; its only N-322 content is the counts-only jobs-list line 88: "N-322 CODE 17:19–17:22 · new 3 / sourced 3 · gaps_closed 0 · authority_read y · pending-review (src n-059)". A counts line is not a verifiable claim, and no primary source is cited for any item.
2. The section's defect bullets (lines 81–84: +10.490s clock shift in J0118 fragments, Ravi-only voice hazards, stale context docs, B060/B061 +10.490s) cite HQ messages n-059/n-069, not the N-322 job id, and carry no file:line primary-source cites — OUT OF SCOPE as N-322 claims, not invented into claims to verify.
3. No per-claim detail in the shared space: context/reports/N-322.md does not exist; "N-322" has 0 hits in hq/HQ.json and exactly 1 hit in context/B062.md (the counts line). The 3 claimed items are not identifiable, so none can be checked against a primary source — counts-only lines verify as 0/0, effective no.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=0 playbook_defects=2 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-322: verified_ok 0, verified_wrong 0, effective no (was "pending-review"), reviewer REVIEW-N-N-322.

playbook fix: Noema rows must paste their claim bullets (pass: N-<id>, src file:line) into the beat's ## NOEMA section when filed; a counts-only line leaves REVIEW-N nothing to verify and the row ineffective.
