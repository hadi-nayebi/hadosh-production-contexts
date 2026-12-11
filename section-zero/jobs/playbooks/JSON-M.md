# JSON-M: motion rewrite (path, arc, camera curve, clock retime)
Family: FIX (EXECUTE). Output: `EXE-<J>`. Commit on `muse/sz-<stretch>`.

## Expected duration
Edit median **0:22** (n=4, IQR 0:11–0:33); plus a proxy RND-R 1:06 and a motion check (CHK median 1:29, n=16).
Real jobs including the look: 2–5 min. CND-4: the 7 jobs logged as JSON-M tonight took median **67:59** (16:54–127:32)
because whole stretch builds and merges were filed here. A stretch build or merge is a COMPOSITE job (COMPOSITE.md), not
JSON-M; JSON-M is one motion rewrite. A JSON-M job that waits >2 min on a render pauses (COMMON).

## Scope
Run only your execution-list row(s) from the PLAN, exactly as written; record the plan's effectiveness metric if the row
asks you to. Anything you cannot do as written: stop that row and write why to PLAN (deviation), never improvise.

## Inputs
Instruction: node id(s), the move (from/to, arc apex, ease, start/end in scene seconds or cues), standards (STANDARDS.md:
easing/arcs/follow-through; one continuous move, no stop-start; everything on a surface shares ONE transform).

## Steps
1. Job start + worktree (COMMON §1).
2. Read the node's clock chain (film → group clocks): times in keys are FILM-LOCAL, scene time = mapClock. Use
   `tools/scene_motion.py` helpers or `MuseScene.sample` rather than guessing. Root node tracks run on the `film` clock:
   node = film − 2.1333 s after 33.466 s; audio/word times are film time. Convert before writing keys (J0104 wrote film
   times, the ring drew 2.1 s late and looked "invisible"; J0119 fixed it). `x`/`y` tracks are ABSOLUTE box positions,
   not offsets (J0097 labels landed top-left). EXCEPTION: `signals` (pulse/bounce `at`) run on the GLOBAL film clock G
   (player.js pulse(p,G)), NOT the node clock: write signal `at` in film time (or a film cue). J0179 wrote node times and
   every pulse fired 2.133 s early, invisible at the checked frames (J0188 fixed it). Size the pulse to what it scales:
   on a sphereDots ball it grows each dot, not the ball, so +10% is invisible; use ~1.5× dots + opacity 0.85→1.0 and
   note why in `why_scale` (J0197). Prove every pulse with a before/peak frame pair at phone size.
2b. Before scoping to an existing apply/retime script or one "part" of it, read what that part actually changes
   (docstring, computed keys). J0118: "unhold only" added no motion and would have frozen B027 for 6.5 s.
3. Write the keys with a script (assert old keys first). Prefer few keys + named easing over many linear keys.
   Props on a moving surface: parent them to the surface group, never animate them separately.
4. `python3 tools/validate_scene.py <root>`: smoothness hits must be 0 (stop-start, axis stop, back-steps, pops).
   One validator at a time on this VM (parallel runs starved the CPU: 7:45 per run, J0204).
5. JSON audit first (J0115 `audit.py` pattern: redo the camera projection, sample 15×/s, check off-frame tags, label
   overlaps, key order, turn speed, stills >3 s). It cut ~330 flagged frames to 10 and needed one 5-frame render.
   Also in the same pass: **safe area** — every label box inside 5 % title-safe (x 64–1216, y 36–684 at 720p) and above
   the caption band (y ≤ 634) while captions show (STANDARDS; P141: B079 tags cut by the top edge, B082b label under the
   caption); **label vs arrow shafts** with the projected shaft pass `plans/jobs/J0187-v079/arrowchk.py` (J0187: tag on
   three arrows 3.3 s). Check every moving prop's OUTLINE against nearby labels at both extremes of its motion (J0133).
   Put tunables (tag anchors, label offsets, camera shot distances) in a params.json the generator reads, and grid-search
   them against the audit's issue count: 8 audit runs (~3 s each) took B083–B086a from 433 flagged samples to 0 with no
   render (J0171). Translucent sheets/halos go on their own space3d canvas BEFORE the arrow canvas, or they wash the arrows.
5b. Motion check, only for spans the audit flags or that depend on art (if the job wt's player.html/player.js/audio.js differ from pipeline/wt's, warm_png falls back to a slow COLD capture that the 120 s fast cap kills — copy pipeline/wt's three player files into the job wt for the render and restore them before `commit`, J0205; a chip that fades in while its arrow is still turning gets swept by neighbours — land it after the move): 30 fps frames of the move (`RENDER_LANE=fast RENDER_FRAMES=<n> tools/render_slot.sh $PY ~/workspace/section-zero/polish/tools/warm_png.py <root> - --only <f0..f1> --png-dir plans/jobs/$J/` — warm, md5-identical to capture2, DISPATCH §3), contact sheet,
   (check `pgrep -f render_runner` first: after a VM replacement the async runner stays stopped until
   `python3 tools/render_runner.py start`, J0192/P133)
   (a job worktree's player always differs from the warm server's, so warm_png falls back to a COLD capture: ~150 s for 17 frames + any lock wait — batch ALL frames in one call, render once after the audit is clean; J0189),
   track the prop centre vs its surface (must move together), and rim crossings (exits must not slide over the tray rim).
6. RND-R proxy of the range ±1 s; watch it. Commit; execution log with sheet + proxy links.

## Verification before done
Validator 0/0/0 incl. smoothness; frame-by-frame sheet shows one continuous move, no pops, no rim crossing, labels on the
moving object stay legible; untouched beats identical.

## Worked example (real)
19:51:22–19:52:03 d072cf9d: lowered the swap-arc apexes in B011–015 so the boats clear the tray rim (`b011-015/apply.py`),
re-applied and validated in 41 s; pushed as v12 efd3d11 in 9 s.

## Lessons (edited in place, newest wins; condensed CND-4)
- Clock conversion, absolute x/y, read-the-script-first and audit-before-render are now steps 2, 2b and 5 above.
- Continuing a 3D stretch: start the camera from the previous stretch's spline (pose AND velocity at the boundary) and keep view directions near its last from-dir; J0177's first guess (face-on to the sheets) flipped the view 180° in 3 s (86°/s); deriving views from P079's last from-dir gave 13°/s and zero off-frame labels. Read the previous fragment's end state (which tags are already faded) instead of re-showing them.
- `retime.py` re-runs cleanly on a new live head once non-canonical fragments are canonicalised first (J0069).
- Size moves for the PHONE: a move must be ≥~30 px at 412-px width (≈95 px @720p) or a viewer sees only the marks around it (J0180: 44 px loop invisible, 100 px reads). A highlight ring belongs concentric with the move's path and drawn in step with it (draw = arc-length fraction at the object's angle), not around the rest spot.
- Lock held by a long job: build + commit on the job branch and get the REVIEW meanwhile; take the lock only for integrate (J0180 waited 0 min idle this way).
- Warm fast lane frame number = scene time × 30 (not film time); match audit times to frames with one rendered pair first. Swap two different-width text tags with sequential fades (out, then in), never a crossfade: the crossfade left ghost letters (J0185).

## Last step
Lesson (≤ 1 min, edit this playbook in place), then `sz_job.py job end $J --status ... --effective "..." --lesson "JSON-M: ..." --deliverable <Drive link>` (COMMON §5).
