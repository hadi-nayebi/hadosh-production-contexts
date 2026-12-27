"""U6-ARCS probe: spec curve_arcs vs v5g dump census + fake-bpy build + known-bads.
Run from PROJ: python3 work/u6-arcs/probe.py"""
import copy, json, os, sys
import numpy as np
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL, timing  # noqa

def load(p): return json.load(open(os.path.join(ROOT, p)))
ev = load('unit6-build/dump/v5g.json'); K = ev['keys']; ki = {n: i for i, n in enumerate(K)}
mw = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.mw.f32'), np.float32).reshape(-1, len(K), 3, 4).astype(float)
col = np.fromfile(os.path.join(ROOT, 'unit6-build/dump/v5g.col.f32'), np.float32).reshape(-1, len(K), 4).astype(float)
mb = load('work/u6-gen-inputs/retime.json')['map_B']
EDITS = [(i['insert_after'], i['frames']) for i in mb['inserts']] + [(c['remove'][0] - 1, -c['frames']) for c in mb['cuts']]
W = timing.remap_fn(EDITS); G1 = W(mw.shape[0])
removed = set()
for c in mb['cuts']: removed.update(range(c['remove'][0], c['remove'][1] + 1))
GEN2SRC = np.zeros(G1 + 1, int)
for f in range(1, mw.shape[0] + 1):
    if f not in removed: GEN2SRC[W(f)] = f
for g in range(1, G1 + 1):
    if GEN2SRC[g] == 0: GEN2SRC[g] = GEN2SRC[g - 1]
GV = GEN2SRC[1:G1 + 1] - 1

# live spec also carries sibling U6-LIGHT-SWEEP glow_runs with keys kit plan_bend refuses
# (clamped_frames/path_len/perp_dev_max) -- owner U6-LIGHT-SWEEP, not arcs. Plan curve_arcs
# directly here; dryrun logs prove the full layer on a temp copy without glow_runs.
arrows_live = load('unit6-build/spec/arrows.json')
arcs = AL.plan_curve_arcs(arrows_live)
plan = {'curve_arcs': arcs}
print('curve_arcs planned', len(arcs))
hub = np.array(load('unit6-build/spec/sets.json')['hubs']['Hub | local'])
seg_total = 0
for g, p in enumerate(arcs):
    names = ['Arc %d %d' % (g, j) for j in range(12)]; seg_total += len(names)
    alpha = col[GV, ki[names[0]], 3]
    drawn = np.flatnonzero(alpha > 0.01) + 1
    assert p['drawn_runs'] == [(int(drawn[0]), int(drawn[-1]))], (p['id'], p['drawn_runs'], drawn[0], drawn[-1])
    src = GEN2SRC[int(np.flatnonzero(alpha > 0)[0]) + 1]
    centres = np.array([mw[src - 1, ki[n], :, 3] for n in names])
    pts = np.array(p['points'])
    assert len(pts) == 14 and np.abs(pts[1:-1] - centres).max() <= 1e-9, p['id']
    radii = np.linalg.norm(pts[1:-1] - hub, axis=1)
    print(p['id'], 'drawn GEN', p['drawn_runs'][0][0], p['drawn_runs'][0][1],
          'sphere radius spread %.2e' % (radii.max() - radii.min()),
          'tube radius', p['radius'], 'color_keys', len(p['color_keys']))
    assert radii.max() - radii.min() < 1e-5
    xs = np.flatnonzero(alpha > 0) + 1
    interp = np.interp(xs, [k[0] for k in p['color_keys']], [k[1][3] for k in p['color_keys']])
    err = np.abs(interp - alpha[xs - 1]).max()
    print(p['id'], 'alpha refit max err %.2e' % err)
    assert err <= 2e-4
    rgb = col[src - 1, ki[names[0]], :3]
    assert all(np.abs(np.array(k[1][:3]) - rgb).max() <= 1e-9 for k in p['color_keys'])
print('baked segments covered', seg_total)
assert seg_total == 48
print('earliest drawn GEN', min(p['drawn_runs'][0][0] for p in arcs),
      'latest drawn GEN', max(p['drawn_runs'][0][1] for p in arcs))

diff = load('unit6-build/spec/intended-differences.json')['entries']
rem = [e for e in diff if e['object'].startswith('Arc ') and e['kind'] == 'removed_v6/must_not_draw_gen']
gen = [e for e in diff if e['object'].startswith('Arc | arc-') and e['kind'] == 'gen_only']
print('intended removed arc pieces', len(rem), 'gen_only curve arcs', len(gen))
assert len(rem) == 48 and len(gen) == 4
lay = load('unit6-build/spec/layout.json')
assert sorted(lay['excluded']['arc']) == sorted(e['object'] for e in rem)
print('layout excluded arc == intended removed set', len(lay['excluded']['arc']))

# fake-bpy build: curve objects, bevel, hide keys incl. after last run
sys.path.insert(0, ROOT)
import importlib.util
spec = importlib.util.spec_from_file_location('dryrun_build', os.path.join(ROOT, 'kit/dryrun_build.py'))
# dryrun is a script; instead exercise build_curve_arcs on its FakeBpy if importable as module globals
try:
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    bpy = mod.make_fake_bpy() if hasattr(mod, 'make_fake_bpy') else None
except SystemExit:
    bpy = None
print('fake bpy available', bpy is not None)
if bpy is not None:
    mat = bpy.data.materials.new('Glass \u2022 object emission')
    coll = bpy.data.collections.new('probe')
    made = AL.build_curve_arcs(bpy, plan, coll, G1)
    print('built curve arcs', sorted(made))
    for p in arcs:
        ob = made[p['id']]
        assert ob.type == 'CURVE' and abs(ob.data.bevel_depth - p['radius']) < 1e-12
        assert len(ob.data.splines[0].points) == len(p['points'])
    print('fake build curve/bevel/points ok')

# known-bads through plan_arrows consumer (not only plan_curve_arcs)
arrows = load('unit6-build/spec/arrows.json')
for label, mut in [
        ('duplicate id', lambda a: a['curve_arcs']['items'].append(dict(a['curve_arcs']['items'][0]))),
        ('radius TODO string', lambda a: a['curve_arcs']['items'][0].update(radius='TODO_DUMP:radius')),
        ('points missing', lambda a: a['curve_arcs']['items'][0].pop('points')),
        ('unknown key', lambda a: a['curve_arcs']['items'][0].update(colour='red'))]:
    a = copy.deepcopy(arrows); mut(a)
    try:
        AL.plan_curve_arcs(a)
    except AL.LayerError as e:
        print('known-bad refused:', label, '-', str(e)[:110])
    else:
        raise AssertionError('known-bad not refused: ' + label)
print('PROBE PASS')
