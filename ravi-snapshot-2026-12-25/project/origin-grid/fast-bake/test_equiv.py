import sys, time, importlib, json
sys.path.insert(0, '/tmp/j39'); sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import numpy as np
import mocks
sys.modules['mathutils'] = mocks.mathutils
PPS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
NOSIMP = len(sys.argv) > 3
FE = int(sys.argv[2]) if len(sys.argv) > 2 else 200

def build(fast):
    bpy = mocks.make_bpy(); sys.modules['bpy'] = bpy
    import origin_grid as og; importlib.reload(og)
    og.PIECES_PER_SIDE = PPS; og.SEGMENTS = 2 * PPS; og._SEG_CACHE.clear(); og._material = lambda name='m': bpy.data.materials.new(name)
    if NOSIMP: og._simplify = lambda x, y, tol: np.ones(len(x), dtype=bool)
    def mk(name, size):
        o = mocks.Obj(name); s = size
        o.bound_box = [(x, y, z) for x in (-s, s) for y in (-s, s) for z in (-s, s)]
        return o
    label = mk('Tag | a', .25); head = mk('Arrow head x', .12); shaft = mk('Shaft | x', .05)
    def label_fn(f, o):   # still, then slides across the grid f150-160, then still
        x = .3 + .08 * min(max(f - 150, 0), 10)
        o.matrix_world = mocks.Matrix(np.array([[1,0,0,x],[0,1,0,.2],[0,0,1,0],[0,0,0,1.]]))
        o.color = (1, 1, 1, 1)
    def head_fn(f, o):
        o.matrix_world = mocks.Matrix(np.array([[1,0,0,-.5],[0,1,0,.4],[0,0,1,.3],[0,0,0,1.]]))
    def shaft_fn(f, o): o.color = (.6, .6, .6, .8)
    def eye(f):
        k = min(max(f - 80, 0), 40) / 40.
        return (6 - 3 * k, -8 + 2 * k, 5 - k)
    sc = mocks.Scene(1, FE, eye, lambda f: (0, 0, 0), [(label, label_fn), (head, head_fn), (shaft, shaft_fn)])
    specs = [og.Spec((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 1.4, appear=-40, pulse_word=60, leave=140,
                     env='computer', z_axis=True, name='A', cap='frame'),
             og.Spec((.2, .1, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)), 1.1, appear=170, pulse_word=180, leave=max(FE, 200) + 60,
                     env='workshop', z_axis=True, name='B', cap='event')]
    rep = []
    t = time.time()
    og.bake_objects(sc, specs, rects=None, shaft_floor=None, report=rep, fast=fast, progress_every=50)
    el = time.time() - t
    objs = {n: o for n, o in bpy.data.objects.items() if n.startswith('Origin grid')}
    vals = {}
    for n, o in objs.items():
        a = np.zeros((FE, 14))
        for fi, f in enumerate(range(1, FE + 1)):
            c = 0
            for prop, cnt in (('location', 3), ('rotation_quaternion', 4), ('scale', 3), ('color', 4)):
                for i in range(cnt): a[fi, c] = o.value(prop, i, f); c += 1
        nk = sum(len(fc.keyframe_points) for fc in (o.animation_data.action.fcurves if o.animation_data else []))
        vals[n] = (a, nk)
    return vals, rep, el

old, rep_o, t_o = build(False)
new, rep_n, t_n = build(True)
assert set(old) == set(new), 'object sets differ'
worst = {}
for n in old:
    a, b = old[n][0], new[n][0]
    # quaternion sign: compare q and -q
    qa, qb = a[:, 3:7], b[:, 3:7]
    qd = np.minimum(np.abs(qa - qb).max(axis=1), np.abs(qa + qb).max(axis=1))
    grp = 'seg' if '| seg' in n else n.split('|')[1].strip().split(' ')[0]
    d = dict(loc=np.abs(a[:, 0:3] - b[:, 0:3]).max(), rot=qd.max(), scale=np.abs(a[:, 7:10] - b[:, 7:10]).max(),
             rgb=np.abs(a[:, 10:13] - b[:, 10:13]).max(), alpha=np.abs(a[:, 13] - b[:, 13]).max())
    w = worst.setdefault(grp, dict(loc=0, rot=0, scale=0, rgb=0, alpha=0, alpha_f=None, obj=None))
    for k, v in d.items():
        if v > w[k]:
            w[k] = float(v)
            if k == 'alpha': w['alpha_f'] = int(np.argmax(np.abs(a[:, 13] - b[:, 13]))) + 1; w['obj'] = n
first_last = {}
for fi, lab in ((0, 'f1'), (FE - 1, 'f%d' % FE)):
    m = max(np.abs(old[n][0][fi] - new[n][0][fi])[[0,1,2,7,8,9,10,11,12,13]].max() for n in old)
    first_last[lab] = float(m)
keys_o = sum(v[1] for v in old.values()); keys_n = sum(v[1] for v in new.values())
out = dict(pieces_per_side=PPS, frame_end=FE, objects=len(old), seconds_old=round(t_o, 1), seconds_fast=round(t_n, 1),
           keys_old=keys_o, keys_fast=keys_n, worst_by_group=worst, first_last_max_abs_diff=first_last,
           fast_report=[{k: r[k] for k in ('name', 'bake_frames', 'frames_computed', 'frames_held')} for r in rep_n],
           old_report_edge=[(r['name'], round(r['edge_on_min'], 4), round(r['floor_min'], 5), r.get('event_floor')) for r in rep_o],
           new_report_edge=[(r['name'], round(r['edge_on_min'], 4), round(r['floor_min'], 5), r.get('event_floor')) for r in rep_n])
print(json.dumps(out, indent=1, default=float))
# visible-only comparison: ignore frames where BOTH sides are invisible (alpha 0 or scale <= 1e-6)
vis_worst = 0.; inv_only = 0; MISMATCH = []
for n in old:
    a, b = old[n][0], new[n][0]
    va = (a[:, 13] > 0) & (a[:, 7:10].min(axis=1) > 1e-6); vb = (b[:, 13] > 0) & (b[:, 7:10].min(axis=1) > 1e-6)
    mm = va != vb
    if mm.any():
        ma = float(max(a[mm, 13].max(), b[mm, 13].max())); MISMATCH.append((n, int(mm.sum()), ma)); va = va & vb
    if va.any():
        qa, qb = a[va, 3:7], b[va, 3:7]
        d = max(np.abs(a[va][:, [0,1,2,7,8,9,10,11,12,13]] - b[va][:, [0,1,2,7,8,9,10,11,12,13]]).max(),
                np.minimum(np.abs(qa - qb).max(axis=1), np.abs(qa + qb).max(axis=1)).max())
        vis_worst = max(vis_worst, float(d))
    if np.abs(a - b).max() > 1e-6 and not va.any(): inv_only += 1
print('VISIBLE_MAX_DIFF', vis_worst, 'objects_differing_only_while_invisible', inv_only)
print('VIS_MISMATCH objects', len(MISMATCH), 'max alpha on mismatched frames', max([m[2] for m in MISMATCH] or [0]), 'groups', sorted({m[0].split('|')[1].strip().split(' ')[0] + (' seg' if 'seg' in m[0] else '') for m in MISMATCH}))
