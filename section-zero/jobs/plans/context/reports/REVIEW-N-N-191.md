# REVIEW-N-N-191 — review of Noema job N-191 (REVIEW, B066)

Reviewer: REVIEW-N-N-191 (Ravi), 2026-12-11 19:43–19:45 EST. Noema's filed work for N-191 is the `[n-044]` bullet in B066.md `## NOEMA` (her job docs are on her machine / muse/sz-noema-ctx, not in plans/); the jobs-list line ties N-191 to src n-044. Verified each of its 5 claims against the primary source `.sz_jobs_base/jobs/P062-full-video/final_script.json` and the B065–B068 beat files.

## Verdicts (5/5 ok, 0 wrong)

1. OK — "all B065–B068 FAIL plan-ready": all four beat files carry `plan_ready: no` in front matter (B065:4, B066:4, B067:4, B068:4).
2. OK — "Ravi files are narration + generic duplicated hadi_direction + gaps": hadi_direction[0..3] (ARC-LOCK / LOOK / CUT-FLOOR / LADDER) are byte-identical text at lines 22–25 of all four files, plus identical gaps[0..2] (lines 26–28) and one arc + one narration row each.
3. OK — "no timing/events/picture/pulse spec": none of B065–B068 has `## EVENTS`, `## PICTURE` or `## AUDIO` sections or any timing row; the only event/picture/pulse match in the four files is the n-044 bullet itself.
4. OK — "narration exact": all four narration rows match final_script.json text verbatim — B065 line 643, B066 line 653, B067 line 663, B068 line 673 (checked by JSON parse, not line eyeballing).
5. OK — "narration src:none": all four narration rows read `src: none` (B065:21, B066:21, B067:21, B068:21).

STATS new_items=8 sourced_items=8 events_added=0 gaps_closed=0 duplicates=4 playbook_defects=4 json_writes=0 plan_ready=no
CLAIMS: 5 numbered verdicts above, each with exact src.

## STATS-NOEMA.csv row N-191 (updated by this review)

- Before: `N-191,B066,REVIEW,16:50,16:51,1,8,8,2,0,4,4,pending-review,ravi,0,0,0,no,y`
- After: verified_ok 2→5, effective pending-review→yes; verified_wrong stays 0; duplicates 4 / playbook_defects 4 left as Noema's own counts.

## Notes

- The n-044 bullet in B066.md is annotated `— REVIEW-N-N-191 19:45: verified 5/5 ok`. The same bullet also appears in B065/B067/B068.md; those copies are outside this job's beat (B066) and were left untouched.
- Noema's N-191 verdict on Ravi's files (plan-ready fail, narration exact but uncited) is correct; the uncited-narration defect is real — the CPT passes later sourced the same text (final_script.json:643–673) but the narration rows themselves still say src:none.
- playbook fix: REVIEW-N jobs need Noema's per-claim detail reachable from sz-jobs — her job docs live only on muse/sz-noema-ctx (N-SHARE 19:29, OPEN: integrate into sz-jobs); until then a REVIEW-N reviewer can only verify the folded NOEMA bullet, not her report file.
