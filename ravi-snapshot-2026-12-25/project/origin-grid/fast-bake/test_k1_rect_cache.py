"""K1 mock equivalence: og.bake_objects(fast=True) with rect_cache=False vs rect_cache=True.

Mock scene: 11,267 objects like Unit 6 (filler names + labels + arrowheads + shafts), a moving camera,
a label sliding across the grid, two OVERLAPPING specs (cross-spec reuse) and one cap='event' spec.
Pass = every keyed value on every frame bit-identical, plus 200k random segments where the culled
masks equal label_mask/head_mask exactly.

  python3 test_k1_rect_cache.py [pieces_per_side=20] [frame_end=200] [n_objects=11267]
"""
import sys, time, importlib, json, random
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/origin-grid/fast-bake')
sys.path.insert(0, '/home/hatch/workspace/projects/section-zero-blender/kit')
import numpy as np
import mocks
sys.modules['mathutils'] = mocks.mathutils
PPS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
FE = int(sys.argv[2]) if len(sys.argv) > 2 else 200
NOBJ = int(sys.argv[3]) if len(sys.argv) > 3 else 11267

def build(cache):
    bpy = mocks.make_bpy(); sys.modules['bpy'] = bpy
    import origin_grid as og; importlib.reload(og)
    og.PIECES_PER_SIDE = PPS; og.SEGMENTS = 2 * PPS; og._SEG_CACHE.clear(); og._material = lambda name='m': bpy.data.materials.new(name)
    def mk(name, size, at):
        o = mocks.Obj(name); s = size
        o.bound_box = [(x, y, z) for x in (-s, s) for y in (-s, s) for z in (-s, s)]
        o.matrix_world = mocks.Matrix(np.array([[1, 0, 0, at[0]], [0, 1, 0, at[1]], [0, 0, 1, at[2]], [0, 0, 0, 1.]]))
        return o
    movers = []
    rng = random.Random(7)
    # moving label
    lab = mk('Tag | a', .25, (.3, .2, 0))
    def label_fn(f, o):
        x = .3 + .08 * min(max(f - 150, 0), 10)
        o.matrix_world = mocks.Matrix(np.array([[1, 0, 0, x], [0, 1, 0, .2], [0, 0, 1, 0], [0, 0, 0, 1.]]))
    movers.append((lab, label_fn))
    # static labels / heads / shafts spread over the grid; one label hidden, one zero-alpha
    for i in range(12):
        o = mk('Axis word %d' % i, .12, (rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), 0)); movers.append((o, lambda f, o: None))
    hid = mk('Label hidden', .3, (0, 0, 0)); hid.hide_render = True; movers.append((hid, lambda f, o: None))
    zer = mk('card zero', .3, (.1, .1, 0)); zer.color = (1, 1, 1, 0.); movers.append((zer, lambda f, o: None))
    for i in range(20):
        o = mk('Arrow head %d' % i, .08, (rng.uniform(-1.5, 1.5), rng.uniform(-1.5, 1.5), rng.uniform(0, .5))); movers.append((o, lambda f, o: None))
    for i in range(30):
        o = mk('Shaft | %d' % i, .05, (rng.uniform(-1, 1), rng.uniform(-1, 1), 0))
        o.color = (rng.uniform(.3, .9),) * 3 + (rng.uniform(.4, 1),)
        def sfn(f, o, i=i): o.color = (o.color[0], o.color[1], o.color[2], .4 + .5 * ((f + i) % 40) / 40)
        movers.append((o, sfn))
    for i in range(NOBJ - len(movers)):
        o = mocks.Obj('House %d • brick' % i); movers.append((o, lambda f, o: None))
    def eye(f):
        k = min(max(f - 80, 0), 40) / 40.
        return (6 - 3 * k, -8 + 2 * k, 5 - k)
    sc = mocks.Scene(1, FE, eye, lambda f: (0, 0, 0), movers)
    AX = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    specs = [og.Spec((0, 0, 0), AX, 1.4, appear=-40, pulse_word=60, leave=140, env='computer', z_axis=True, name='A', cap='frame'),
             og.Spec((.3, -.2, 0), AX, 1.0, appear=100, pulse_word=120, leave=175, env='computer', z_axis=True, name='A2', cap='frame'),
             og.Spec((.2, .1, 0), AX, 1.1, appear=170, pulse_word=180, leave=max(FE, 200) + 60, env='workshop', z_axis=True, name='B', cap='event')]
    rep = []
    t = time.time()
    og.bake_objects(sc, specs, rects=None, shaft_floor=None, report=rep, fast=True, progress_every=0, rect_cache=cache)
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
    return vals, rep, el, og

old, rep_o, t_o, og = build(False)
new, rep_n, t_n, og = build(True)
assert set(old) == set(new), 'object sets differ'
maxd = max(float(np.abs(old[n][0] - new[n][0]).max()) for n in old)
keys_same = all(old[n][1] == new[n][1] for n in old)
rep_same = all({k: v for k, v in a.items() if k not in ('rect_timing', 'key_write_s')} ==
               {k: v for k, v in b.items() if k not in ('rect_timing', 'key_write_s')} for a, b in zip(rep_o, rep_n))

# direct mask check on random segments
rng = random.Random(1); bad = 0; N = 200000
rects = [(rng.uniform(0, 1200), rng.uniform(0, 700)) for _ in range(15)]
rects = [(x, y, x + rng.uniform(5, 120), y + rng.uniform(5, 40)) for x, y in rects]
heads = [(x0, y0, x0 + 20, y0 + 20, rng.uniform(1, 9)) for x0, y0, _, _ in rects]
for _ in range(N):
    a = (rng.uniform(-50, 1330), rng.uniform(-50, 770), rng.uniform(1, 10))
    b = (a[0] + rng.uniform(-40, 40), a[1] + rng.uniform(-40, 40), a[2] + rng.uniform(-.5, .5))
    if og.label_mask(a, b, rects) != og.label_mask_culled(a, b, rects): bad += 1
    if og.head_mask(a, b, heads) != og.head_mask_culled(a, b, heads): bad += 1

out = dict(pieces_per_side=PPS, frame_end=FE, scene_objects=NOBJ, grid_objects=len(old),
           seconds_cache_off=round(t_o, 2), seconds_cache_on=round(t_n, 2), speedup=round(t_o / t_n, 2),
           max_abs_diff_all_keys=maxd, key_counts_identical=keys_same, reports_identical=rep_same,
           rect_timing_off=rep_o[-1].get('rect_timing'), rect_timing_on=rep_n[-1].get('rect_timing'),
           computed=[(r['name'], r['frames_computed'], r['frames_held']) for r in rep_n],
           random_mask_cases=2 * N, random_mask_mismatches=bad)
print(json.dumps(out, indent=1, default=float))
ok = maxd == 0.0 and keys_same and rep_same and bad == 0
print('K1 MOCK', 'PASS' if ok else 'FAIL')
sys.exit(0 if ok else 1)
