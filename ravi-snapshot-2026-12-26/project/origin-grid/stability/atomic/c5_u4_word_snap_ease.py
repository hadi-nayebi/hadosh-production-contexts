"""C5, Unit 4: ease the speedboat word from its Unit 3 join spot onto its slide path.

Existing snap in delivered v4c (found by C1f, Dec 24 2026): f1-13 hold the Unit 3 end
state, then the build slide starts from its authored origin, so at f13-17 the word jumps
~0.24 u in 4 frames. Fix: blend the word's location from the join-held spot (its f13
value) to the authored slide path with a smoothstep over f13-40. f1-13 and f40+ are
bit-identical (asserted against the original curve, evaluated every frame).

Frames are read from the word's own keys, not hard-coded: the hold end is the last frame
of the initial constant run of the location curve; the ease length (27 f) is the one
chosen number. The authored path is the original curve itself, so no build formula is
re-derived. Scale/rotation curves untouched (the grow continues as authored).

Run: A_SAVE=<new>.blend blender -b <Picture-04-Ravi-v5.blend> -t 2 --python c5_u4_word_snap_ease.py
Refuses to overwrite the input or an existing file. Saves only if every assert passes.
"""
import bpy, os, json, time
import numpy as np
from pathlib import Path

T0 = time.time()
EASE_LEN = 27           # f13 -> f40
sc = bpy.context.scene
assert int(sc.get('unit', 0)) == 4, 'Unit 4 scene only'
out = os.environ.get('A_SAVE'); assert out, 'set A_SAVE'
out = os.path.abspath(out)
assert out != os.path.abspath(bpy.data.filepath), 'refusing to overwrite the input'
assert not os.path.exists(out), f'refusing to overwrite existing {out}'
assert '/deliver/' not in out and 'v4c.blend' not in out

w = bpy.data.objects['Word | speedboat']
# parent is the unit origin empty; its transform must be constant over the ease window
# so easing the local location keys eases the world position identically (probed Dec 24:
# parent offset (0.1,-0.58,0.084), no rotation, f1-41)
if w.parent is not None:
    mats = []
    for f in range(sc.frame_start, sc.frame_start + 45):
        sc.frame_set(f); mats.append(np.array(w.parent.matrix_world))
    assert max(np.abs(m - mats[0]).max() for m in mats) <= 1e-6, 'parent moves during ease window'
    assert np.abs(np.array(w.matrix_parent_inverse) - np.eye(4)).max() <= 1e-6, 'parent inverse not identity'
act = w.animation_data.action
fcs = [act.fcurves.find('location', index=i) for i in range(3)]
assert all(fcs), 'word location not fully keyed'

F0, F1 = sc.frame_start, sc.frame_end
orig = np.array([[fc.evaluate(f) for fc in fcs] for f in range(F0, F1 + 1)])  # [frame, xyz]
# hold end: last frame of the initial constant run (the join hold), from the keys themselves
steps = np.abs(np.diff(orig, axis=0)).max(axis=1)
moving = np.nonzero(steps > 1e-9)[0]
assert len(moving), 'word never moves'
hold_end = F0 + int(moving[0])          # last still frame; motion starts after it
join = orig[hold_end - F0].copy()
ease_end = hold_end + EASE_LEN
assert ease_end < F1

def smoothstep(t):
    return t * t * (3 - 2 * t)

new = orig.copy()
for f in range(hold_end + 1, ease_end):
    t = (f - hold_end) / EASE_LEN
    new[f - F0] = (1 - smoothstep(t)) * join + smoothstep(t) * orig[f - F0]
# f<=hold_end and f>=ease_end keep orig exactly (smoothstep(1)=1 at ease_end)

# asserts on the planned values, before touching the scene
assert np.array_equal(new[:hold_end - F0 + 1], orig[:hold_end - F0 + 1]), 'hold changed'
assert np.array_equal(new[ease_end - F0:], orig[ease_end - F0:]), 'slide tail changed'
rate_new = np.linalg.norm(np.diff(new, axis=0), axis=1)
rate_old = np.linalg.norm(np.diff(orig, axis=0), axis=1)
later = rate_old[ease_end - F0:]                     # the slide's own later rate
cap = max(later.max(), 1e-9)
ease_rates = rate_new[hold_end - F0:ease_end - F0]   # steps hold_end->...->ease_end
assert ease_rates.max() <= cap, ('ease faster than the slide itself', ease_rates.max(), cap)
snap_old = rate_old[hold_end - F0:hold_end - F0 + 8].max()

# write: replace location keys in [hold_end, ease_end] with per-frame keys; keep the rest
for i, fc in enumerate(fcs):
    for kp in list(fc.keyframe_points):
        if hold_end < kp.co[0] < ease_end:
            fc.keyframe_points.remove(kp)
    for f in range(hold_end, ease_end + 1):
        fc.keyframe_points.insert(f, float(new[f - F0, i]), options={'FAST'})
    for kp in fc.keyframe_points:
        if hold_end <= kp.co[0] <= ease_end:
            kp.interpolation = 'LINEAR'
    fc.update()

# assert the written curve evaluates to the plan on every frame
chk = np.array([[fc.evaluate(f) for fc in fcs] for f in range(F0, F1 + 1)])
err = np.abs(chk - new).max()
assert err <= 1e-6, ('written curve != plan', err)
assert np.array_equal(chk[:hold_end - F0 + 1], orig[:hold_end - F0 + 1])
assert np.abs(chk[ease_end - F0:] - orig[ease_end - F0:]).max() <= 1e-6

rep = dict(job='C5', scene=bpy.data.filepath, out=out, hold_end=hold_end, ease=[hold_end, ease_end],
           join_spot=join.tolist(), snap_old_max_step=float(snap_old),
           ease_max_step=float(ease_rates.max()), slide_later_max_step=float(cap),
           changed_frames=[hold_end + 1, ease_end - 1], curve_err=float(err),
           seconds=round(time.time() - T0, 1), verdict='PASS')
Path(__file__).resolve().parent.joinpath('reports').mkdir(exist_ok=True)
Path(__file__).resolve().parent.joinpath('reports', 'C5.json').write_text(json.dumps(rep, indent=1))
print('C5 REPORT', json.dumps(rep))
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('C5 SAVED', out)
