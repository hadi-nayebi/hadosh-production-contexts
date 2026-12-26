# Unit 5 · Ravi v1 — per-fix build workers (job J4, Dec 23 2026)

Hadi's rule (Dec 23, 04:35): each approved fix is done by its own worker so each operation is timed. Verify IN CODE; the coordinator runs every apply.py in order on ONE v1 scene and renders the union of changed frames once. Do NOT render video yourself; at most a few single PNG frames for proof when the code can't prove it (say why).

## Shared facts
- Project: `~/workspace/projects/section-zero-blender/unit5-ravi-v1/work/project/` (copy of Cut 16 Unit 5). Source scene `Direction-05.blend` — NEVER save over it. Test on your own copy: `cp Direction-05.blend Direction-05-<Wn>.blend` in the same folder (relative links to actions/ must resolve).
- Blender: `~/workspace/tools/blender-4.3.2/blender -b -t 1 -Y <blend> -P script.py -- args` (ALWAYS -t 1: a Unit 4 render is running at -t 2). Scene loads in ~4 s.
- Helpers (import, don't copy): `sys.path.insert(0,'/home/hatch/workspace/projects/section-zero-blender/unit5-ravi-v1/scripts'); import u5lib as L` — `shift_segment(obj,a,b,d)` (tested: moves a baked entrance/accent by d frames, holds uncovered frames, touches nothing outside), `add_glow(obj,P,peak)` (Unit 2/3 envelope 0@P-6, full@P, hold to P+6, 0@P+14, adds peak*AMBER to object colour), `dump`, `all_curves_signature(skip=...)` (prove nothing else changed). One-frame PNG render: `scripts/render_frames.py` (`blender -b -t 1 -Y <blend> -P .../scripts/render_frames.py -- <outdir> f1 f2`).
- Animation is BAKED (one key per frame). The renderer (light/) reads ONLY transform, object colour RGBA (linear; alpha=opacity) and custom props `flat`/`bloom`. Shader nodes are invisible to it — never add emission nodes.
- Frame numbers = Unit 5 local frames, 30 fps, Cut 16 numbering (pauses are applied later at assembly).
- Word frames come from the inventory `~/workspace/projects/section-zero-blender/unit5-inventory/unit5-inventory.md` (and `work/project/clock.json` word times ×30 — check them).
- Standards: `~/workspace/custom-skills/section_zero_standards/SKILL.md`, `worker_build/SKILL.md` Lessons. Accents land at exactly 100 % on their word; same effect = same mechanism as Units 1–3.

## Deliverables (in `~/workspace/projects/section-zero-blender/unit5-ravi-v1/items/<Wn>/`)
- `apply.py`: edits whatever blend it runs on and saves in place (`bpy.ops.wm.save_mainfile()`); only your objects; must give the same result run on a fresh copy of Direction-05.blend.
- `touches.json`: objects, frame range to render (union of changed frames).
- `verify.txt`: before/after values of your channels around the change, landing frame vs word frame (±0 target, ±1 max), no blink (alpha/scale never drops to 0 and back inside your range), no overshoot above the old maximum, `all_curves_signature(skip=your objects)` identical before/after.
- `times.json`: start, edit_s (script writing + run until saved), verify_s, total_s, notes. `report.md`: 5 lines max.
- Checkpoint line in `checkpoint.md` after each step. 2× rule: estimate edit 5 min + verify 3 min; at 2× stop, write what's done and what blocks, report.
- Never publish, upload, edit Docs, or touch other workers' folders or the source blend.
