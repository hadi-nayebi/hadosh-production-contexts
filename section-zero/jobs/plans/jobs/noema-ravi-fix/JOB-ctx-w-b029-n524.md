---
id: N-524
beat: B029
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:52 EST"
branch: muse/sz-jobs
---

# N-524 W B029 primary recheck

Primary read (text/grep only, no project code run): glaze `source/early.py`, `README.md`, `production-notes.md`, `checkpoint.json`; context `sz-jobs/section-zero/jobs/plans/context/B029.md`. Deduped vs JOB-ctx-w-b029-n246 (narration/pulses, arrows-already-drawn, continuity — none repeated). ARC not re-asserted: glaze primary carries no ARC tag for B029.

## 3 load-bearing claims, 0 duplicates
1. **Glaze early plate ends before B029:** `early.py` main loop processes exactly 5710 frames at 30 fps (=190.33 s) from `Section-Zero-through-37.mp4`, with name replacement only for `1066<i<3850` and axis fix only `i>3640`. Context B029.md puts B029 `start` 190.78 (src:cut, unmeasured) — so on those numbers the glaze early plate does not itself cover the B029 picture; do not cite glaze frames as B029 STABLE evidence. Reconcile frame-vs-script clock before any B029 plate claim.
2. **Missing canoe/yacht label can be a threshold skip, not an edit:** `replace_names` skips a name if coarse score <.55 or refined val <.66, inpaints in a padded region to preserve contact shadows/stone rim, redraws at 37 px Noto Sans, canoe offset +2 px vertically, fill (249,239,209) inverted / (43,48,40) otherwise. Any B029-adjacent frame lacking a label must be checked against these thresholds before calling it intentional.
3. **Axis plaques are conditional, exact footprints:** `axisfix` boxes "Longer history" (302,267)-(514,305), "More recent designs" (302,553)-(588,591), "Size" (1070,450)-(1145,484); plaque fill (22,54,64) expanded past old footprint, but only fires when sampled colour has c[0]-c[2]>=12 and mean<=115. B029's larger+recent reading depends on these two plaques actually firing — verify presence in frame, not assumed from code.

## Gaps (unchanged, not closed)
CLOCK.md no B029 row; live fragment b026-030.json angles/pulses unverified; placed Ravi onsets unmeasured; glaze/script clock offset in claim 1 unresolved. plan_ready=no, reviewer=ravi, never self-review.

STATS: `N-524,B029,W,17:50,17:52,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
