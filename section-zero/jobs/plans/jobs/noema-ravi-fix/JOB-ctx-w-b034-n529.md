---
id: N-529
beat: B034
kind: W
status: done-unreviewed
owner: noema
reviewer: ravi
effective: pending-review
plan_ready: no
json_writes: 0
gaps_closed: 0
duplicates: 0
updated: "2026-12-11 17:53 EST"
branch: muse/sz-jobs
---

# N-529 W B034 primary recheck

Primary read (text/grep only, no project code run): `assets-intake/glaze/checkpoint.json`, `scene/README.md`, `scene/registration.json`, `source/make_map.py`; context `sz-jobs/.../plans/context/B034.md`. Dedup vs JOB-ctx-w-b034-n251 (narration/brighten, select() arrow/tag/ink, flat-camera/no-early-lift): none repeated below.

## 3 load-bearing claims, 0 duplicates
1. **Beat timing boundary:** `scene/README.md:1` "Beat 34 runs 249 frames, with the answer take beginning at 6.79 s. Beat 35 runs 210 frames. Both run at 30 fps." => B034 picture window is 8.3s at 30fps in glaze plate; answer onset 6.79s is plate timing only, NOT a measured Ravi-voice onset — do not reuse as placed-audio timing. `checkpoint.json` comparison_take_frame 6249 corroborates a distinct answer take, separate from B034 question.
2. **Registered near-coincidence, quantified:** `scene/registration.json` origin [688,489], pins speedboat [762.26,567.23], houseboat [782.80,571.86] — tips ~21px apart in x, ~5px in y. `make_map.py:17` pair point = origin+0.8*(tip-origin); speedboat word coord(776,-.36), tag revised to (638,548) (`make_map.py:7`). => "almost the same way" is a ~20px tip offset, not identical arrows; plan must preserve the small offset, not merge tips.
3. **Arrows must not move during the question:** `make_map.py:19` "Only the trial speedboat arrow moves" and main loop comment "Retain the existing first question, let the audience guess, give the comparison" — slide sx=72px / hist sy=-55px trials and double pulse occur only in the post-question trial segment (491 frames), with chart redrawn beneath mobile tip+tag. => B034 proper = static pair + guess pause; any arrow slide during B034 narration is a defect (trial belongs after).

## Gaps (unchanged)
Placed Ravi onsets/pulses unmeasured; plaque-vs-ink ruling OPEN; 13-arrow count at B034 unverified; player verify owed. gaps_closed=0, plan_ready=no, reviewer=ravi pending-review, never self-review. ARC: no new ARC tag sourced beyond N-251, none claimed.

STATS: `N-529,B034,W,17:51,17:53,2,3,3,0,0,0,0,pending-review,ravi,0,0,0,no,y`
