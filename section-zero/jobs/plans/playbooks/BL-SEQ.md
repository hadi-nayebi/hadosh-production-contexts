# BL-SEQ: Blender image sequence (per-frame poses), scripts OFF
Family: FIX. Output: `EXE-<J>` + frame assets. RENDER-HEAVY, usually the longest job: one at a time per VM.

## Expected duration
No verified rows. Approx: B008 book close, 100 frames + JSON + checks + push, ~20–30 min (18:19–18:39). Use BL-S
~155 s/image only as an upper bound per frame at full quality; sequences use lower samples. Log every run.

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Inputs
Model, the move (frames or scene times, easing), camera poses per frame, frame rate (30 fps; never repeat frames mid-move).

## Steps
1. Job start + worktree. Own script, `blender -b -Y` as BL-S; render in batches by item lists
   (`b008-close/items*.txt`, `q.sh`) so a crash resumes, `nice -n 10`.
2. Separate shadow sequence if the object moves over a surface.
3. Assemble frames as an image-sequence asset (or atlas) in your stretch folder; JSON node plays it with a frame clock
   (see `b008-close/apply_close.py`: replaces 2D approximation with the real 3D move inside the renders).
4. Validator; 30 fps motion check (frame-to-frame centroid steps smooth, no repeated frames) from warm PNG frames; no proxy clip.

## Verification before done
Every frame present (count = frames planned), no duplicated consecutive frames, motion steps smooth, object locked to
its surface.

## Worked example (real)
v7 (18:19–18:39): `b008-close/render_close.py` rendered the one dictionary model closing at every 30 fps frame through
the calibrated camera poses; `apply_close.py` replaced ChatGPT's 19-image ~15 fps close.

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "BL-SEQ: ..." --deliverable <Drive link>` (COMMON §5).
