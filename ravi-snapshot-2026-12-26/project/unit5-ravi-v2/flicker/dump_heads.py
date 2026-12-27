# blender -b <blend> -P dump_heads.py -- <out.json> [nosep]
# Dumps per-frame head channels + screen geometry for every baked arrow head.
# nosep: first re-run the arrow standard WITHOUT overlap separation (in memory only, never saved).
import bpy, sys, os, json
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/kit'))
sys.path.insert(0, os.path.expanduser('~/workspace/projects/section-zero-blender/arrows-and-gaps/work/generators/unit-05'))
import arrows
from mathutils import Quaternion, Vector
a = sys.argv[sys.argv.index('--') + 1:]
out = a[0]
scene = bpy.context.scene
if len(a) > 1 and a[1] == 'nosep':
    import arrow_hook
    arrow_hook.apply(scene, separate=False)
groups = arrows.baked_groups([o.name for o in bpy.data.objects])
track = arrows.CameraTrack(scene)
res = {'frames': [scene.frame_start, scene.frame_end], 'heads': {}}
for k, (hn, _s) in sorted(groups.items()):
    h = bpy.data.objects[hn]
    rng = arrows._key_range(h)
    if rng is None:
        continue
    L = arrows._fc_eval(h, 'location', 3, list(h.location))[0]
    Q = arrows._fc_eval(h, 'rotation_quaternion', 4, list(h.rotation_quaternion))[0]
    S = arrows._fc_eval(h, 'scale', 3, list(h.scale))[0]
    C = arrows._fc_eval(h, 'color', 4, list(h.color))[0]
    rows = {}
    for f in range(max(rng[0], scene.frame_start), min(rng[1], scene.frame_end) + 1):
        s = S(f); c = C(f)
        ray = Quaternion(Q(f)).normalized() @ Vector((0, 0, 1))
        base = Vector(L(f)); apex = base + ray * s[2]
        ap = track.project(f, apex); bp = track.project(f, base)
        rows[f] = dict(s=[round(x, 7) for x in s], a=round(c[3], 4),
                       apex=[round(ap[0], 2), round(ap[1], 2)], base=[round(bp[0], 2), round(bp[1], 2)],
                       w=round(track.px(f, base, 2 * s[0]), 2),
                       L=[round(x, 6) for x in L(f)], q=[round(x, 6) for x in Q(f)])
    res['heads'][hn] = dict(group=k, rows=rows)
json.dump(res, open(out, 'w'))
print('DUMPED', len(res['heads']), out)
