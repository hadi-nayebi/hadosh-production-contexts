# Unit 3 · Ravi v2 — per-item build workers (Hadi, Dec 23 2026 04:35)

Hadi wants each Unit 3 fix done by its own worker so each operation is timed (his atomic-change speed test: edit + verify under 5 min, render reported separately).

## Shared facts
- Project tree (relative links resolve here): `~/workspace/projects/section-zero-blender/unit3-ravi-v2/work/project/`
- Source scene (Unit 3 · Ravi v1, current set with the permanent sign): `work/project/opening/Picture-03-Ravi-v1.blend` — NEVER save over it.
- Save your edited scene as `work/project/opening/Picture-03-<Wn>.blend` (same folder so relative links work). Put everything else in `items/<Wn>/`.
- Frame numbers below are ORIGINAL Unit 3 frames (Cut 13 numbering; v1 pauses are applied later at assembly by the coordinator). 30 fps.
- Blender: `~/workspace/tools/blender-4.3.2/blender -b <blend> -P script.py -- args` (edit scripts headless).
- Render ONLY your changed frames: from `work/project/` run
  `../../scripts/render_lock.sh <Wn> python3 render.py 3 ../../items/<Wn>/seg.mp4 --start A --end B --scene $PWD/opening/Picture-03-<Wn>.blend`
  (render.py runs Blender -t 2; the lock makes renders take turns; it prints QUEUE_WAIT_S and RENDER_S — report both). PATH must include ~/workspace/tools/blender-4.3.2. Output path must not exist.
- Shared kit: `~/workspace/projects/section-zero-blender/kit/` (style.py colours/min sizes, timing.py, qa.py). Import, don't copy. Read `~/workspace/custom-skills/worker_build/SKILL.md` and `section_zero_standards/SKILL.md` (consistency: same effect = same mechanism as Units 1–2).
- Materials: arrows use material `Map | <boat> | line` (Diffuse "Body" + Emission "Bounce" strength 0.36 → Add Shader), shared by `Shaft | <boat>`, arrowhead mesh (child of `Head | <boat>`, e.g. Arrowhead.002 galleon, .005 canoe, .011 hovercraft, .013 speedboat) and the boat's pin. Body/Bounce colours are keyed (Unit 3 colour ramps ~20 f). If you add an effect to one object only, give it its own material copy (and its own copied node-tree action) so other users don't change.
- Precedents to MATCH (Hadi: similar effects must not be made in different ways):
  - Unit 1 shimmer = material `B007 | Numeral glint`: extra emission whose strength = MapRange(|Generated.X − c|, from 0..0.143 → to 1.48..0.36, clamped), added to the body; c keyed −0.22 → 1.22 over 20 frames (Bezier), i.e. a bright band sweeps across once.
  - Unit 1 glow = emission strength pulse on the object's own material (CRT phosphor 1.22 → 2.8 → 1.22, ~19 f). Unit 2 highlight "warm focus" = amber #F6BF63 (0.922, 0.521, 0.125) warm reflection with envelope 0 / +6 full / +12 hold / +20 gone (frames 465, 471, 477, 485).
  - Recommended glow for W3/W4: add an extra Emission node (warm amber 0.922,0.521,0.125) into the arrow's material copy, strength keyed 0 at P−6 → peak at P (the spoken word frame) → hold to P+6 → 0 at P+14 (Unit 2's 20-frame envelope); pick a peak strength that reads clearly on a phone but doesn't bloom. Same numbers for W3 and W4.
- Checks before render: dump the F-curves you added; blink scan (no channel hits 0 then rises within 15 f unless intended), no overshoot, nothing outside your objects changed (compare all fcurves before/after). After render: frame-diff against v1 frames outside your effect = identical; inside = visible change; still-check that the first/last frame of your segment matches v1 so it splices cleanly.
- Timing log `items/<Wn>/times.json`: start time, edit_s (from start of your work to saved blend, includes script writing), verify_s, render frames + render_s, queue_wait_s, total_s, plus before/after PNGs (`items/<Wn>/before.png`, `after.png`, peak frame) and a short `items/<Wn>/report.md`.
- Write a checkpoint line to `items/<Wn>/checkpoint.md` after each step. 2× rule: estimate edit 5 min + verify 3 min; if past 2×, stop, write what's done and what blocks, report.
- Never publish, upload, edit Docs, or touch v1/other workers' files.

## CORRECTION (Hadi 04:39) — overrides the render steps above
- NO per-item renders, NO render lock. Verify IN CODE only (keys/curves/material values/sound offsets, blink/overshoot/exit-drift scans on your channels, before/after fcurve diff proving nothing else changed).
- Deliver your edit as a re-runnable Blender script `items/<Wn>/apply.py` that edits whatever blend it is run on (`blender -b X.blend -P apply.py` then saves in place via bpy.ops.wm.save_mainfile()). It must be idempotent-safe on a fresh copy of Picture-03-Ravi-v1.blend and must only touch your own objects/materials (list them in `items/<Wn>/touches.json`: objects, materials, actions, frame range to render).
- You may test on your own copy `work/project/opening/Picture-03-<Wn>.blend`.
- The coordinator runs all apply.py scripts in sequence on ONE v2 scene, then ONE render of the union of changed frames.
- times.json: edit_s, verify_s, total_s (no render fields).
