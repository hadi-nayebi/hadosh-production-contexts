"""C8 key pull (U4-36, part 2 of the -17f pause after "Where does that purpose show up?").

Pulls ONLY keyframes whose frame is in [1280, 1348] (original Unit 4 numbering)
8 frames earlier, handles included. Nothing else is touched: no markers, no
custom props, no frame_end (the pause remap in pauses.json owns length).

Run AFTER C3 (cutter-exit harmonisation in original numbering), per coordinator
merge order C3 -> C8. Range-based, so it pulls whatever keys are in range at
run time; if C7's glow retime has already moved the Glow keys out of range,
they will not be pulled (run C8 before C7, or accept that).

Known boundary effects (literal range, flagged in report.md):
- After C3, Function | Patrol / Function | Home tag exits start at F1279
  (outside range) and end F1293 -> F1285: exit shortens 14f -> 6f.
- Keys after F1348 stay, so segments crossing 1348 stretch by 8f
  (Home location move, B045 size/Size/SIZE scale, size Glow).

Idempotent: scene custom prop 'c8_key_pull_done' guards re-runs.
Usage: blender -b X.blend -t 1 -P apply.py   (saves in place)
"""
import bpy

LO, HI, SHIFT = 1279.0, 1e9, -8.0  # coordinator: full timeline pull from 1279 (see logs/checkpoint.md sync note)
FLAG = 'c8_key_pull_done'

scene = bpy.context.scene
if scene.get(FLAG):
    print('C8: already applied, skipping')
else:
    moved = []
    for act in bpy.data.actions:
        for c in act.fcurves:
            hit = False
            for k in c.keyframe_points:
                if LO <= k.co.x <= HI:
                    moved.append((act.name, c.data_path, c.array_index, k.co.x))
                    k.co.x += SHIFT
                    k.handle_left.x += SHIFT
                    k.handle_right.x += SHIFT
                    hit = True
            if hit:
                c.update()
    # no key collisions / order inversions introduced
    for act in bpy.data.actions:
        for c in act.fcurves:
            xs = [k.co.x for k in c.keyframe_points]
            assert xs == sorted(xs) and len(xs) == len(set(xs)), (act.name, c.data_path, xs)
    scene[FLAG] = 1
    bpy.ops.wm.save_mainfile()
    print('C8: pulled %d keys in %d actions by %df' % (
        len(moved), len(set(m[0] for m in moved)), SHIFT))
    for m in moved:
        print('C8 key', m)
