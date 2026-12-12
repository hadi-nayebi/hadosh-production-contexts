# REVIEW-N-N-325 — review of Noema job N-325 (CODE, B065)
Reviewer REVIEW-N-N-325, 2026-12-11 20:45–20:46 EST. Review block written first in jobs/ctx/2515.md.

## Verdicts
1. N-325 claim "new 3 / sourced 3" — UNVERIFIABLE, 0 ok / 0 wrong. B065.md `## NOEMA` (line 41) carries no claim bullets citing N-325; its only N-325 content is the counts-only jobs-list line 48: "N-325 CODE 17:19–17:21 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-059)". A counts line is not a verifiable claim, and no primary source is cited for any item.
2. The section's other bullets (line 44 review of B065-B068 citing n-044; line 45 "stale context docs B059-B063/B065" citing n-059) do not cite the N-325 job id and carry no file:line primary-source cites — OUT OF SCOPE as N-325 claims, not invented into claims to verify.
3. No per-claim detail in the shared space: context/reports/N-325.md does not exist; "N-325" has 0 hits in hq/HQ.json and exactly 1 hit in context/B065.md (the counts line). The 3 claimed items are not identifiable, so none can be checked against a primary source — counts-only lines verify as 0/0, effective no.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-325: verified_ok 0, verified_wrong 0, effective no (was "pending-review"), reviewer REVIEW-N-N-325.

playbook fix: Noema rows must paste their claim bullets (pass: N-<id>, src file:line) into the beat's ## NOEMA section when filed; a counts-only line leaves REVIEW-N nothing to verify and the row ineffective.
