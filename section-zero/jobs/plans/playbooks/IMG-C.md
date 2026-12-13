# IMG-C: cleanup / cutout / rectify of an existing original
Family: FIX. Output: `EXE-<J>` + asset. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch).

## Expected duration
Median **1:00** (n=2, both approximate rows) per image incl. swap; a swap + re-render measured 33 s (REVIEW_WORKFLOW).

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Inputs
The original (path under `~/workspace/section-zero/assets-intake/` or an existing asset), what is wrong (dirt, edge halo,
baked text, wrong crop/perspective), target asset id.

## Steps
1. Job start + worktree. Copy the original to `/tmp/$J/`.
2. Fix by geometry or pixel ops with a script (PIL/numpy): rectify through the camera model (`b009-assets/cam.py`),
   alpha-matte cleanup, colour match. No generative fill unless the plan says so (and then label it in the asset `why`).
3. Save new file namespaced (`<stretch>/<J>-<name>.webp`), register in your fragment's `assets` (new id or new src for
   the id your stretch owns), validator, warm PNG frame, before/after crop pair.

## Verification before done
Before/after crop at 100 % shows the defect gone and nothing new (no seams, halos, mirrored strips); same placement.

## Worked example (real)
`b009-assets/make_wood.py` (v8): rectified the tabletop of the wide workshop plate into the overhead camera pose 55
through the table plane, pure geometry + resampling, replacing room-55 (no mirrored/padded strips).

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "IMG-C: ..." --deliverable <Drive link>` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
