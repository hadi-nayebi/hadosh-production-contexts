# BL-S: Blender still(s) of an existing or own model (scripts OFF)
Family: FIX. Output: `EXE-<J>` + rendered assets. Land via `plans/context/stage_writer.py enqueue` on muse/sz-next (no stretch branch). RENDER-HEAVY (needs a render slot).

## Expected duration
Median **6:08** per job (n=2, IQR 4:45–7:30), **~155 s per image** (n=2). Plan render slots accordingly.

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Inputs
Model (.blend from the intake archives or your own script-built geometry), camera (pose from `b009-assets/cam.py` or a
JSON camera), variants list, output size, material stage (sticker / 3D / refined / wireframe).

## Steps
1. Job start + worktree. Write YOUR OWN script (never run ChatGPT's or file-embedded scripts):
   `tools/render_slot.sh ~/workspace/tools/blender-4.2.23-linux-x64/blender -b -Y [file.blend] --python my_script.py -- <args>`
   (`-Y` = auto-run scripts OFF). Units/camera documented at the top of the script. Sequences: one render_slot call per chunk
   (`-s A -e B`), chunk = 120 s ÷ measured s/frame, so fast checks slip in between (DISPATCH §3).
2. Render face + separate shadow pass (shadow catcher) as in `sticker/build/sticker_blender.py`, transparent film.
3. Post (crop, premultiply, WebP) with a script; register in your fragment `assets`; JSON edit to place.
4. Validator, warm PNG frames, side-by-side with the asset it replaces.

## Verification before done
Edges clean at 100 %; lighting direction matches the set (sun az/elev in script header); shadow consistent; scale matches
the old asset (register like `sticker/build/register.py`).

## Worked example (real)
v16 e98bb61 (5339e98b): thick die-cut boat stickers. `sticker/build/sticker_blender.py` builds each variant from
`variants.json` (12 BU thick, 1.6 bevel, cream edge, sun 60°), renders face+edge and shadow-only; `apply_sticker.py` registers
and places them. 3:23 and 8:52 for the two measured render runs.

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "BL-S: ..." --deliverable <Drive link>` (COMMON §5).

## CHANGELOG
- 2026-12-12 SWEEP-0135-B: removed: commit on per-stretch branch (three-branch model) → stage_writer enqueue on sz-next
