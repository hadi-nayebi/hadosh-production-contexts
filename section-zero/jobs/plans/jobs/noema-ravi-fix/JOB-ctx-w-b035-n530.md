---
id: N-530
beat: B035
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

# N-530 W B035 primary recheck (dedup vs N-252)

Primary read (text/grep only, no project code run): `assets-intake/glaze/checkpoint.json`, `production-notes.md`, `source/make_map.py`, `scene/README.md`; context `sz-jobs/section-zero/jobs/plans/context/B035.md` (plan_ready:no, sources_read:0, gaps_open:3). N-252 already covered: two falsification trials+return, only speedboat arrow/tag moves (tag lag, inks), 210-frame vs 13.1s clock conflict. Not repeated below. ARC: no new ARC tag sourced in this pass — none asserted.

3 claims, 0 duplicates vs N-252:
1. **Checkpoint frame anchors separate trial/camera/lift clocks numerically.** `checkpoint.json`: `comparison_take_frame:6249`, `camera.trial_end_exclusive:6652`, `travel_start:6652`, `travel_end:6795`, `grid_lift_after:6819`, fps 30. So in glaze master clock, camera travel begins exactly at trial end (no overlap) and grid lift is held ≥24 frames (0.8s) after travel end for settlement — matching production-notes "Start the grid lift after camera settlement." PLAN check: any B035/B036 join that starts descent or lift during/overlapping the lateral trials, or lifts immediately on travel end, contradicts primary anchors. (Anchors are glaze-master frames, not placed-film cues.)
2. **Type/registration spec is exact and checkable, not free styling.** `production-notes.md` + `checkpoint.json` type block agree: Noto Sans, vessel tags regular 32px, axis labels bold 28px sentence case on dark plaques (early engraved names regular 37px), names singular lowercase, "Keep the current 2D label offsets as part of the composition," verify name-to-pin leaders/legibility "throughout later flowers," review at phone scale; register hull, shadow, pin, arrowhead, tag, guide separately. PLAN/verify must measure tag size/case/offsets and leader attachment on the placed frame — a restyled tag or shifted offset is a defect even if narration/timing are right.
3. **Glaze primary is NOT self-contained — exact pin/tag geometry cannot be rebuilt from intake alone.** `source/make_map.py:4-8,40` patches and `exec`s external `/mnt/data/cut31/words.py`+`stage` (absent from intake) and reads `/mnt/data/cut35/edits.json`; speedboat `coord(776,-.36)` with tag patched (662,553)→(638,548) (line 7, alongside 5 other label shifts). So coordinates/origin O/chart come from missing cut31, timing warp from missing cut35. Decision: treat rendered `map.mp4`/plates as geometry authority, or obtain cut31+cut35 before any rebuild; do not claim a from-source reproduction of B035 pins from glaze alone. This is a provenance gap N-252/B035.md did not name.

Gaps: cut31/cut35 absent, placed Ravi onsets unmeasured, live fragment not re-opened, plan_ready=no, reviewer ravi pending-review (never self-review).

STATS: `N-530,B035,W,17:51,17:52,1,3,3,0,0,0,0,pending-review,ravi,0,0,1,no,y`
