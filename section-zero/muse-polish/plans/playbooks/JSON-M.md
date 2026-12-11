# JSON-M: motion rewrite (path, arc, camera curve, clock retime)
Family: FIX (EXECUTE). Output: `EXE-<J>`. Commit on `muse/sz-<stretch>`.

## Expected duration
Edit median **0:22** (n=4, IQR 0:11–0:33); plus a proxy RND-R 1:06 and a motion check (CHK median 1:29, n=16).
Real jobs including the look: 2–5 min.

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Inputs
Instruction: node id(s), the move (from/to, arc apex, ease, start/end in scene seconds or cues), standards (STANDARDS.md:
easing/arcs/follow-through; one continuous move, no stop-start; everything on a surface shares ONE transform).

## Steps
1. Job start + worktree (COMMON §1).
2. Read the node's clock chain (film → group clocks): times in keys are FILM-LOCAL, scene time = mapClock. Use
   `tools/scene_motion.py` helpers or `MuseScene.sample` rather than guessing.
3. Write the keys with a script (assert old keys first). Prefer few keys + named easing over many linear keys.
   Props on a moving surface: parent them to the surface group, never animate them separately.
4. `python3 tools/validate_scene.py <root>`: smoothness hits must be 0 (stop-start, axis stop, back-steps, pops).
5. Motion check: 30 fps frames of the move (`RENDER_LANE=fast RENDER_FRAMES=<n> tools/render_slot.sh $PY ~/workspace/section-zero/polish/tools/warm_png.py <root> - --only <f0..f1> --png-dir plans/jobs/$J/` — warm, md5-identical to capture2, DISPATCH §3), contact sheet,
   track the prop centre vs its surface (must move together), and rim crossings (exits must not slide over the tray rim).
6. RND-R proxy of the range ±1 s; watch it. Commit; execution log with sheet + proxy links.

## Verification before done
Validator 0/0/0 incl. smoothness; frame-by-frame sheet shows one continuous move, no pops, no rim crossing, labels on the
moving object stay legible; untouched beats identical.

## Worked example (real)
19:51:22–19:52:03 d072cf9d: lowered the swap-arc apexes in B011–015 so the boats clear the tray rim (`b011-015/apply.py`),
re-applied and validated in 41 s; pushed as v12 efd3d11 in 9 s.

## Lessons (edited in place, newest wins)
- (none yet)

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "JSON-M: ..." --deliverable <Drive link>` (COMMON §5).
