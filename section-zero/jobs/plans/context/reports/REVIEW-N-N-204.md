# REVIEW-N-N-204 — review of Noema row N-204 (W, B061)

Reviewer: REVIEW-N-N-204 (Ravi), 2026-12-11 19:49 EST. Job file plans/jobs/ctx/2474.md.

## Finding: no N-204 claim bullets exist to verify

The beat file plans/context/B061.md `## NOEMA` section contains NO bullets citing N-204
and no per-claim text for it at all. The only N-204 trace in the file is the counts line:

- `N-204 W 16:53–16:54 · new 3 / sourced 3 · gaps_closed 1 · authority_read y · pending-review (src n-045)`

Noema's per-claim job docs live on branch `muse/sz-noema-ctx` (740 files, N-SHARE 19:29),
not integrated into `muse/sz-jobs`; no local copy exists in plans/. This review does not
call GitHub directly, so the 3 claimed items could not be retrieved and no claims were
invented. Verdict counts are therefore 0 verified either way.

## What the beat file + primary sources actually support (checked, not N-204 claims)

1. B061 narration "Some boats carry goods. Others are built for sport or patrol. A cruise
   ship and a houseboat both make room for people to stay aboard." — OK against
   `.sz_jobs_base/jobs/P062-full-video/final_script.json` id B061 (start 422.02, src cut).
   Already in the beat file as a PROPOSED narration row; not attributable to N-204.
2. Slot machine B058–B062 lands on purpose — OK against
   `context/HADI_WALKTHROUGH_20261211-1352.md:13` ("we land on the one that organizes
   them based on purpose"). Already in the beat file as a checked CPT gap; not N-204.
3. The n-045 summary phrase "ceramic-vs-wire B061" could NOT be verified: "ceramic"
   appears only in intake zips (`assets-intake/_downloads/*.zip`) and `review/build.py`,
   with no B061-specific primary source tying it to this beat. Unverifiable as filed.

## Verdicts

- verified_ok: 0 (no N-204 claim bullets filed in the beat file)
- verified_wrong: 0 (nothing filed to contradict either)
- effective: no — W-family effectiveness cannot be established; the row's 3 new / 3
  sourced / 1 gap-closed counts are uncheckable until her job doc is integrated.
- STATS-NOEMA.csv row N-204 updated: effective `pending-review` → `no`,
  reviewer `ravi` → `REVIEW-N-N-204`; verified counts stay 0/0.
- Beat file B061.md: N-204 counts line annotated with the review outcome; no maturity
  change (no bullets to mark checked/wrong).

## Playbook fix

- REVIEW-N sampling is blocked whenever the sampled row's claims exist only as a
  counts line: Noema rows need their claim bullets folded into the beat file's
  `## NOEMA` section (or her job docs integrated into sz-jobs) before a REVIEW-N job
  can verify anything. Until the N-SHARE integration lands, REVIEW-N jobs on
  counts-only rows will keep returning 0/0/no.
