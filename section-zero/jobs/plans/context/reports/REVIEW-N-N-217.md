# REVIEW-N-N-217 — review of Noema job N-217 (W, B005)

Reviewer: REVIEW-N-N-217 (Ravi), 2026-12-11 19:48–19:52 EST. Noema's filed work for N-217 is the `[n-046]` bullet in B005.md `## NOEMA` (her job docs are on her machine / muse/sz-noema-ctx, not in plans/); the jobs-list line ties N-217 to src n-046.

## Plain statement: no per-claim bullets cite N-217

The `## NOEMA` section of B005.md contains NO bullet that cites N-217 claim by claim. It holds only (a) the counts line "N-217 W 16:59–17:01 · new 3 / sourced 3 · gaps_closed 0 · authority_read y · pending-review (src n-046)" and (b) the shared n-046 bullet listing three numbering/clock conflicts. No claims were invented: the three claims verified below ARE the n-046 bullet's three conflicts, attributed to N-217 only by the counts line (new 3 = the three conflicts) plus timing (N-217 ran 16:59–17:01, n-046 filed 17:03). The same n-046 bullet is also folded into B006.md and B007.md; those copies are outside this job's beat (B005) and were left untouched.

## Verdicts (3/3 ok, 0 wrong)

1. OK — "B005 beat-05 vs b6": review/spec.json beats "5" is 0:16.280–0:20.300, line "At a few points, we will stop just where that idea runs into trouble."; oned/timeline.json puts that sentence's visuals in group "beat-06" [16.1, 19.6] holding b6-* assets (b6-option-upper, b6-option-lower, b6-junction-ring) — the same beat is 5 in the spec and 6 in the oned asset numbering.
2. OK — "B006 PDF vs motion-plan clock": oned/beat-pdfs/Opening-Sentences-01-to-08.pdf, Sentence 06 page: word onsets in the cumulative cut 19.60 "See" … 22.35 "screen.", artwork b7-workshop; oned/direction/beat-06/motion-plan.json instead carries sentence-05's line ("At a few points, we'll stop just where an idea runs into trouble."), start 19.39375, speechEnd 22.945, end 23.034, frames 582–691 — vs sentence-06's frames 588–700 (19.6–23.33 s). The beat-06 motion-plan file holds the previous sentence's line on a clock offset from the PDF's.
3. OK — "B007 sentence-07 vs b7/b8 assets": oned/timeline.json sentence-07 is frames 700–920 (23.333–30.667 s); its visuals are the b8 group "the-transformer" [23.333, 30.667] (b8-workshop etc.), while b7 assets belong to sentence-06's "prediction-on-screen" group [19.6, 23.333]. A reader matching sentence-07 to b7 would be wrong by one group.

Underlying pattern (all three): oned numbering runs exactly +1 ahead of sentence/beat numbering (sentence-05→b6, sentence-06→b7, sentence-07→b8); beat-05/motion-plan.json confirms it too, carrying sentence-04's line ("I'd like you to try to work this out for yourself.", start 16.54).

STATS new_items=3 sourced_items=3 events_added=0 gaps_closed=0 duplicates=1 playbook_defects=1 json_writes=0 plan_ready=no
CLAIMS: 3 numbered verdicts above, each with exact src.

## STATS-NOEMA.csv row N-217 (updated by this review)

- Before: `N-217,B005,W,16:59,17:01,2,3,3,0,0,1,1,pending-review,ravi,0,0,0,no,y`
- After: verified_ok 0→3, effective pending-review→yes, reviewer ravi→REVIEW-N-N-217; duplicates 1 / playbook_defects 1 left as filed (no per-claim detail in the beat file says what they count).

## Notes

- The n-046 bullet in B005.md is annotated `— REVIEW-N-N-217 19:52: verified 3/3 ok`.
- Effective=yes: all 3 claims verified correct against primary sources, sourced 3/3, authority read, 0 wrong, json_writes 0 — matching the N-191 precedent (effective yes with gaps_closed 0). The work's value is the trap record: the +1 numbering offset is now checkable before any worker cites a b6/b7/b8 asset or a beat-05/06 motion-plan line.
- playbook fix: REVIEW-N jobs need Noema's per-claim detail reachable from sz-jobs — her job docs live only on muse/sz-noema-ctx (N-SHARE 19:29, OPEN: integrate into sz-jobs); until then a REVIEW-N reviewer can only verify the folded NOEMA bullet, not her report file. Same defect as N-191.
