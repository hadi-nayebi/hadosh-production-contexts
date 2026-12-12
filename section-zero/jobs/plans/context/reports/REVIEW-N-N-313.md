# REVIEW-N-N-313 — review of Noema job N-313 (CODE, B053)
Reviewer REVIEW-N-N-313, 2026-12-11 20:41–20:43 EST. Start 20:41, end 20:43.

## Verdicts
1. N-313 claim "new 3 / sourced 3" — UNVERIFIABLE. No bullets in B053.md `## NOEMA` cite N-313; the section's only N-313 content is the counts-only jobs-list line "N-313 CODE 17:17–17:19 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-058)" (B053.md:52). A counts line is not a verifiable claim. No report file context/reports/N-313.md; "N-313" absent from hq/HQ.json (0 hits). The 3 items are not identifiable anywhere in the shared space.
2. N-313 claim "gaps_closed 1" — UNVERIFIED. B053.md front matter still lists gaps_open 1 and its GAPS section still carries the open ARC-6 fan/halo gap; no gap closure is attributable to N-313, and its PASSES section has no N-313 entry.
3. Beat-file CODE rows from N-313 — NONE. B053.md carries no CODE-pass rows citing N-313.
4. n-058 bullets in the NOEMA section ("B051-B054 scene JSON metadata-only nodes/signals/cues/tracks {}" and "B053/B055/B056 CODE JSON absent SKIP") — OUT OF SCOPE as N-313 claims: they cite the HQ message n-058, not the N-313 job id, so no N-313 claim bullet exists to check against the primary source. Not invented into claims.
5. Counts-only jobs-list line (src n-058) — the only N-313 content in the beat file; counts-only lines verify as 0/0 per the REVIEW-N rule.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-313: verified_ok 0, verified_wrong 0, effective no (was "pending-review").

playbook fix: sampled REVIEW-N jobs on counts-only NOEMA lines cannot verify anything while Noema's per-claim job docs stay off the shared space — HQ needs her N-job docs in the shared space, or REVIEW-N sampling should skip rows whose beat file carries no bullets citing that N-id.
