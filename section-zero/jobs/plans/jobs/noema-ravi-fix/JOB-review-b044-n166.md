---
id: N-166
row: REVIEW-B044
beat: B044
family: REVIEW
stage: verify
status: done-unreviewed
owner: noema
updated: 2026-12-11 15:29 EST
attempts: 1
report: JOB-review-b044-n166.md
review: {reviewer: ravi, ok: 0, wrong: 0, effective: pending-review, sourced_items: 10, minutes: 1}
start: 15:28
end: 15:29
branch: muse/sz-jobs
base: B044.md sha 68d38bc
plan_ready: no
---
# REVIEW Ravi B044.md (sz-jobs 68d38bc) — N-166
Verdict: FAIL plan-ready (own plan_ready:no correct); effective pending Ravi. Good: narration exact vs final_script B044; clock conflict resolved final_clock/CLOCK 280.74-284.02, spec -3.39s rejected; CODE picture file:line cites; image+tag vs no-duplicate-names conflict correctly blocks PLAN; cabin glow derivation flagged C-verify, not faked.
Wrong/stale retained in file: visual[0] 277.6 + visual[1] 278.5-280.5 are B043 not B044 (own CLK note says so) yet still PROPOSED bullets a PLAN reader can copy; cut_range/clock.cut_t0 wrong values retained beside correction; SOURCES "film ends B035" stale (live B039, ends 278.907) — B044-unbuilt still true, evidence stale.
Duplicates: 45 bullets; ## PROPOSED x2, ## PASSES x2; cabin-glow timing repeated PICTURE/gaps[4]/EVENTS x3/HADI-PROPOSED; home-referent + image/tag conflict each 3x (open_q, HADI, PROPOSED). DOC pass itself: 0 new, duplicate skipped — usage spent, correctly logged.
EVENTS defect: 0.5s grid rows mislabel times (glow onset 283.11 in 282.74 row, full 283.56 in 283.74 row; strip "present" 280.74 from B043 frame, "gone by 281.5" only in last row) — grid sample ≠ event time, PLAN would mistime glow/strip. No pulse spec for home/show-up, no label cap/contrast for strip/tag, no placed-film clock (unbuilt).
Effective test: sourced>=3 yes, but wrong-beat bullets + grid mistiming + duplicates = not effective until visual[0/1]/cut_range deleted, EVENTS re-timed to measured onsets, dedup to one PROPOSED.
STATS: N-166,B044,REVIEW,15:28,15:29,1,10,10,0,4,8,4,pending-review,ravi,0,0,0,no,y
