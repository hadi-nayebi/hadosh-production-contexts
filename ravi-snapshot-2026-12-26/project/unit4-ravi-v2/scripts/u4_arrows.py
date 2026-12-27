# Unit 4 v2 arrows: kit converter (tools/apply_arrows.py tray mode, unchanged) with its whole-unit
# one-size overlap shrink replaced by a per-frame keyed shrink about each tip, so heads shrink only on
# frames where they really collide (Hadi 5b principle: full size unless they must give way).
# Why keyed transform, not mesh: the tabletop fast renderer bakes mesh geometry once; only
# matrix_world changes per frame. So each head's mesh is re-pivoted to its tip (world unchanged)
# and delta_scale is keyed.
# blender -b SRC -P u4_arrows.py -- OUT.blend
import bpy, sys, os, json
K = os.path.expanduser('~/workspace/projects/section-zero-blender/kit')
sys.path.insert(0, K)
import arrows
out = sys.argv[sys.argv.index('--') + 1]
_sep = arrows.separate_tray_heads
arrows.separate_tray_heads = lambda *a, **k: {'factors': {}, 'unresolved': [], 'note': 'replaced by keyed shrink'}
tool = os.path.expanduser('~/workspace/projects/section-zero-blender/arrows-and-gaps/tools/apply_arrows.py')
sys.argv = [sys.argv[0], '--', 'tray', out + '.stage1.blend']
_reload = __import__('importlib').reload
__import__('importlib').reload = lambda m: m          # keep the patched module
exec(compile(open(tool).read(), tool, 'exec'), {'__name__': '__main__'})
__import__('importlib').reload = _reload
from mathutils import Vector
s = bpy.context.scene
heads = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Arrowhead')]
fs = list(range(s.frame_start, s.frame_end + 1))
track = arrows.CameraTrack(s, fs)
fac = {h.name: {} for h in heads}
unres = []
for f in fs:
    s.frame_set(f)
    vis, data = [], []
    for h in heads:
        d = arrows.tray_head_screen(h, track, f)
        if d is not None:
            vis.append(h); data.append(d)
    if len(vis) < 2:
        continue
    k, un = arrows.overlap_factors_tri(data, arrows.MIN_HEAD_PX[1])
    for h, v in zip(vis, k):
        if v < 0.999:
            fac[h.name][f] = v
    for i, j in un:
        unres.append((vis[i].name, vis[j].name, f))
W = 6   # rolling-min window (frames each side) so a head starts giving way before contact
log = {}
for h in heads:
    raw = fac[h.name]
    if not raw:
        continue
    tip = max((v.co for v in h.data.vertices), key=lambda c: c.z).copy()
    for v in h.data.vertices:
        v.co -= tip
    h.data.update()
    assert h.rotation_mode and not (h.animation_data and h.animation_data.action and any(
        c.data_path.startswith('rotation') or c.data_path == 'scale' for c in h.animation_data.action.fcurves)), h.name
    h.delta_location = Vector(h.delta_location) + (h.matrix_basis.to_3x3() @ tip)
    curve = {}
    for f in fs:
        vals = [raw.get(g, 1.0) for g in range(f - W, f + W + 1)]
        curve[f] = min(vals)
    keys = 0
    prev = None
    for f in fs:
        v = round(curve[f], 3)
        nxt = round(curve.get(f + 1, v), 3)
        if v != prev or v != nxt:
            h.delta_scale = (v, v, v)
            h.keyframe_insert('delta_scale', frame=f)
            keys += 1
        prev = v
    for c in h.animation_data.action.fcurves:
        if c.data_path == 'delta_scale':
            for kp in c.keyframe_points:
                kp.interpolation = 'LINEAR'
    lo = min(raw.values())
    log[h.name] = dict(min=round(lo, 3), frames=[min(raw), max(raw)], keys=keys)
bpy.ops.wm.save_as_mainfile(filepath=out, copy=True, compress=False)
json.dump(dict(keyed=log, unresolved=unres[:50], n_unresolved=len(unres)), open(out + '.keyed.json', 'w'), indent=1)
print('KEYED', json.dumps(log))
