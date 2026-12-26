# Unit 6 · Ravi v1 — per-fix build workers (job J10, Dec 23 2026)

Hadi's rule (Dec 23, 04:35): each approved fix is done by its own worker so each operation is timed. Verify IN CODE first; the coordinator runs every apply.py in order on ONE v1 scene, renders the union of changed frames once and splices. Do NOT render video yourself; render only single PNG proof frames (see Visibility).

## Shared facts
- Project: `~/workspace/projects/section-zero-blender/unit6-ravi-v1/work/project/` (copy of Cut 16). Scene `unit-06/Direction-06.blend` (= Cut 16, NEVER save over it; a pristine copy is `unit-06/Direction-06-Cut16-orig.blend`). Test on your own copy IN THE SAME FOLDER: `cp unit-06/Direction-06.blend unit-06/Direction-06-<Wn>.blend` (the renderer is found via ../unit-05).
- Blender ONLY through `~/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts/bl.sh <blend> <script.py> [-- args]` (−t 1, max 2 Unit 6 Blenders at once, waits ≤120 s then exits 75). If you get 75, do other work (writing verify/report) and retry ONCE; never write a wait loop. Scene loads in ~1 s.
- Helpers (import, don't copy): `sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit6-ravi-v1/scripts'); import u6lib as L` — `shift_segment(obj,a,b,d)`, `add_glow(obj,P,peak)` (Units 2/3/5 envelope 0@P−6, full@P, hold to P+6, 0@P+14, adds peak·AMBER to object colour), `dump`, `all_curves_signature(skip=...)`. Kit motion: `sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/kit'); import motion as KIT` (DOT 0.03, grow_profile, U1_HOPS bounces, contact_frames). Model for a grow-in-place tag with bounces + leader: `unit5-ravi-v1/items/W12/tag_grow.py`, leader fade-with-tag fix `unit5-ravi-v1/items/W12L/apply.py`.
- One-frame PNG proof: `scripts/bl.sh <your blend> scripts/render_frames.py -- <outdir> f1 f2 ...` (~1 s per frame).
- Animation is BAKED (keys per frame). The renderer (unit-05/light) reads ONLY transform, object colour RGBA (linear; alpha = opacity) and custom props `flat`/`bloom`. Shader nodes are invisible to it.
- Frame numbers = Unit 6 local frames, 30 fps, Cut 16 numbering (pauses are applied later at assembly). Word frame = round(t0·30)+1 from `work/project/unit-06/clock.json` (table in the inventory). Background is the dark concept space (no cream).
- Inventory: `~/workspace/projects/section-zero-blender/unit6-inventory/unit6-inventory.md` (your row). Standards: `~/workspace/custom-skills/section_zero_standards/SKILL.md`; Lessons in `~/workspace/custom-skills/worker_build/SKILL.md` and `worker_review/SKILL.md` (read them). Accents land at exactly 100 % on their word; same job = same mechanism as Units 1–5.

## Visibility (Unit 3/5 lessons — mandatory for accents and labels)
- Measure contrast at the peak on the REAL background from a rendered PNG (accent ≥3:1 vs background, and never less visible than the object at rest), AND look at it downscaled to 640 px wide: it must be obvious by eye. Numbers alone are not enough.
- No one-way pop-on: anything that first appears (label, leader line) must arrive with its grow/fade; pixel-check its first-appearance frames (no single-frame jump of a full-size element).

## Deliverables (in `~/workspace/projects/section-zero-blender/unit6-ravi-v1/items/<Wn>/`)
- `apply.py`: edits whatever blend it runs on and saves in place (`bpy.ops.wm.save_mainfile()`); only your objects; same result on a fresh copy of Direction-06.blend.
- `touches.json`: {"objects": [...], "render": [[a,b], ...]} union of changed frames.
- `verify.txt`: before/after values around the change, landing frame vs word frame (±0 target, ±1 max), no blink (alpha/scale never drops to 0 and back), no overshoot above old max (grow: never above 100 %), `all_curves_signature(skip=your objects)` identical before/after, contrast numbers + PNG paths for accents.
- `times.json`: start, edit_s, verify_s, render_s (proof PNGs), total_s, notes. `report.md`: ≤8 lines, plain words, incl. what the viewer sees change.
- 2× rule: estimate edit 5 min + verify 3 min; at 2× stop, write what's done and what blocks, report.
- Never publish, upload, edit Docs, touch other workers' folders, other units, or the source blend.
