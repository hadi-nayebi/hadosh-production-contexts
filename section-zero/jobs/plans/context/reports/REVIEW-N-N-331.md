# REVIEW-N-N-331 — review of Noema job N-331 (CODE, B071)
Reviewer REVIEW-N-N-331, 2026-12-11 20:47–20:48 EST. Start 20:47, end 20:48.

## Verdicts
1. N-331 claim "new 3 / sourced 3" — UNVERIFIABLE. No bullets in B071.md `## NOEMA` cite N-331; the section's only N-331 content is the counts-only jobs-list line (B071.md:115) "N-331 CODE 17:20–17:21 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-060)". A counts line is not a verifiable claim. No report file context/reports/N-331.md; "N-331" absent from hq/HQ.json (0 hits). The 3 items are not identifiable anywhere in the shared space.
2. N-331 claim "gaps_closed 1" — UNVERIFIED. B071.md still lists gaps_open 10, and its PASSES section has no N-331 entry; no gap closure is attributable to N-331.
3. Beat-file CODE rows from N-331 — NONE. B071.md carries no rows citing N-331 (grep N-331 = 1 hit, the counts line only); its PICTURE/CONCEPTS/AUDIO rows cite CTX-W-B071, CTX-CPT-B071-B075 and CTX-AUD-B071, not N-331.
4. n-060 bullet in the NOEMA section ("Defects: b066-072/b073-077 picture empty nodes/signals/cues/tracks {} (B067/B068/B071/B072/B074)") — OUT OF SCOPE as an N-331 claim: it cites the HQ message n-060, not the N-331 job id, and no N-331 claim bullet exists to check against the primary source.
5. Counts-only jobs-list line (src n-060) — the only N-331 content in the beat file; counts-only lines verify as 0/0 per the REVIEW-N rule.

## STATS
STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=1 duplicates=0 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS: 0 verifiable claims found; 0 verified ok; 0 verified wrong.

## Verdicts written back
STATS-NOEMA.csv row N-331: verified_ok 0, verified_wrong 0, effective no (was "pending-review").

playbook fix: sampled REVIEW-N jobs on counts-only NOEMA lines cannot verify anything while Noema's per-claim job docs stay off the shared space (her machine / muse/sz-noema-ctx, not muse/sz-jobs) — HQ needs her N-job docs in the shared space, or REVIEW-N sampling should skip rows whose beat file carries no bullets citing that N-id.
