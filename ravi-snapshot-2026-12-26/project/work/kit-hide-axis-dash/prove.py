#!/usr/bin/env python3
"""KIT-HIDE-AXIS-DASH proof (H205), plain Python, no Blender.

build_unit.hide_plan now states axis dashes (built L6c, after L4b_hide) like
leaders and marks them plan['late']; L4b skips late carriers; verify_hide
(after L6c) judges them with no skip. Proves:
 1. U6 plan: late == the 3 Axis dash lines, hidden runs = complement of the
    spec drawn_runs (340-699 / 349-699 / 359-699), hide_listing equals the
    recorded build listing counts at the sample frames (work/u6-c1-fixes
    hide-partition.log: 280/202/185/262/226), no residual.
 2. L4b_hide never resolves a late carrier (hide_carrier raises if asked)
    and keys every other carrier exactly once.
 3. verify_hide over fake carriers whose hide_render curves are the plan
    runs: passes with the axis dashes judged; plants fail by name
    (axis-0 curve shifted 10 frames; axis-1 curve missing).
 4. Units without axis dashes unchanged: U2 plan == spec_eval.hide_plan
    plus late == []; U3 (arrows+leaders, no axis_dashes) late == [] and no
    Axis dash carrier. U5 (axis dashes declared) states its 6 late lines.
 5. Hostile: shifted drawn_runs in a temp spec copy breaks the listing at
    the boundary frame; malformed axis_dashes refuses by name;
    builder_resolution late shapes (string / non-keyed / duplicate /
    falsy) refuse by name, valid late exempts only the late carrier, and
    an unknown carrier without late still fails editable-once.
"""
import copy, json, os, shutil, sys, tempfile, types

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
sys.modules.setdefault('bpy', types.ModuleType('bpy'))
mu = types.ModuleType('mathutils'); mu.Matrix = object
sys.modules.setdefault('mathutils', mu)
import build_unit as bu          # noqa: E402
import check_expect as X         # noqa: E402
import spec_eval as E            # noqa: E402

load = lambda d, n: json.load(open(os.path.join(ROOT, d, n + '.json')))  # noqa: E731

# ---- 1. U6 plan + recorded listing --------------------------------------
plan = bu.hide_plan(os.path.join(ROOT, 'unit6-build/spec'))
print('U6 keyed', len(plan['keyed']), 'late', plan['late'])
assert plan['late'] == ['Axis dash | axis-0', 'Axis dash | axis-1', 'Axis dash | axis-2']
arrows = load('unit6-build/spec', 'arrows')
for it in arrows['axis_dashes']['items']:
    name = 'Axis dash | %s' % it['id']
    print(name, 'drawn', it['drawn_runs'], 'hidden', plan['keyed'][name])
    for a, b in it['drawn_runs']:
        assert not E.in_runs(plan['keyed'][name], a) and not E.in_runs(plan['keyed'][name], b)
        assert E.in_runs(plan['keyed'][name], a - 1) and E.in_runs(plan['keyed'][name], b + 1)
helpers = X.rig_helpers(load('unit6-build/spec', 'camera'))
recorded = {1: 280, 581: 202, 1162: 185, 1743: 262, 2323: 226}
for f, count in sorted(recorded.items()):
    got = X.hide_listing(plan, helpers, f)
    print('listing frame', f, 'plan', len(got), 'recorded build', count)
    assert len(got) == count, (f, len(got), count)
print('U6 listing residual 0 at all sample frames')

# ---- 2. L4b skips late, keys the rest ------------------------------------
class FakeOb:
    def __init__(self, name):
        self.name = name; self.hide_viewport = True
        self.library = None; self.override_library = None

keyed_calls = []
real_carrier, real_key = bu.hide_carrier, bu.asset_place.key_presence
bu.hide_carrier = lambda n: (_ for _ in ()).throw(AssertionError('L4b resolved late carrier ' + n)) \
    if n in plan['late'] else FakeOb(n)
bu.asset_place.key_presence = lambda ob, keys: keyed_calls.append(ob.name)
try:
    sc = types.SimpleNamespace(frame_start=1, frame_end=2323)
    out = bu.L4b_hide(sc, os.path.join(ROOT, 'unit6-build/spec'))
finally:
    bu.hide_carrier, bu.asset_place.key_presence = real_carrier, real_key
print('L4b keyed', len(keyed_calls), 'of', len(plan['keyed']), 'carriers; late skipped', len(out['late']))
assert len(keyed_calls) == len(plan['keyed']) - 3
assert not set(keyed_calls) & set(plan['late'])

# ---- 3. verify_hide judges late carriers, plants fail by name ------------
class FC:
    def __init__(self, runs):
        self.runs = runs
    def evaluate(self, f):
        return 1.0 if E.in_runs(self.runs, f) else 0.0

class Ob(FakeOb):
    def __init__(self, name, runs):
        super().__init__(name)
        self.hide_viewport = False; self.hide_render = False
        fc = FC(runs) if runs is not None else None
        self.animation_data = types.SimpleNamespace(
            action=types.SimpleNamespace(
                fcurves=types.SimpleNamespace(
                    find=lambda p, fc=fc: fc if p == 'hide_render' else None)))
    def evaluated_get(self, dg):
        return self

def run_verify(plan, shift=None, drop=None):
    obs = {}
    for n, runs in plan['keyed'].items():
        r = [[a + 10, b + 10] for a, b in runs] if n == shift else runs
        obs[n] = Ob(n, None if n == drop else r)
    for h in helpers:
        o = Ob(h, None); o.hide_render = True; o.animation_data = None
        obs[h] = o
    class Objects:
        def get(self, n):
            return obs.get(n)
        def __getitem__(self, n):
            return obs[n]
    bu.bpy.data = types.SimpleNamespace(objects=Objects())

    class Sc:
        frame_start, frame_end = 1, 2323
        objects = list(obs.values())
        def frame_set(self, f):
            for n, o in obs.items():
                if n in plan['keyed']:
                    fc = o.animation_data.action.fcurves.find('hide_render')
                    o.hide_render = bool(fc and fc.evaluate(f) >= 0.5)
    return bu.verify_hide(Sc(), os.path.join(ROOT, 'unit6-build/spec'), None,
                          copy.deepcopy(plan), {})

res = run_verify(plan)
print('verify_hide PASS keyed', res['keyed'], 'listing', res['listing'])
for kw, needle in ((dict(shift='Axis dash | axis-0'), 'Axis dash | axis-0'),
                   (dict(drop='Axis dash | axis-1'), 'Axis dash | axis-1')):
    try:
        run_verify(plan, **kw)
        raise SystemExit('plant not caught: %r' % kw)
    except AssertionError as e:
        print('plant', kw, 'refused naming', needle, needle in str(e))
        assert needle in str(e)

# ---- 4. units without axis dashes unchanged; U5 stated -------------------
u2 = bu.hide_plan(os.path.join(ROOT, 'unit2-build/spec'))
ref = E.hide_plan(load('unit2-build/spec', 'u2-hide-render'),
                  load('unit2-build/spec', 'assets'), load('unit2-build/spec', 'sets'),
                  bu.dash_spec(os.path.join(ROOT, 'unit2-build/spec')), (),
                  frame_end=load('unit2-build/spec', 'render')['frame_end'])
print('U2 keyed', len(u2['keyed']), 'late', u2['late'], 'equals spec_eval plan',
      u2['keyed'] == ref['keyed'] and u2['driven'] == ref['driven'])
assert u2['late'] == [] and u2['keyed'] == ref['keyed'] and u2['driven'] == ref['driven']
u3 = bu.hide_plan(os.path.join(ROOT, 'unit3-build/spec'))
print('U3 keyed', len(u3['keyed']), 'late', u3['late'],
      'axis dash carriers', [n for n in u3['keyed'] if 'Axis dash' in n])
assert u3['late'] == [] and not [n for n in u3['keyed'] if 'Axis dash' in n]
u5 = bu.hide_plan(os.path.join(ROOT, 'unit5-build/spec'))
print('U5 keyed', len(u5['keyed']), 'late count', len(u5['late']), 'late', u5['late'])
assert len(u5['late']) == 6 and all(n.startswith('Axis dash | landed-') for n in u5['late'])
for n in u5['late']:
    print(n, 'hidden', u5['keyed'][n])

# ---- 5. hostile shapes ----------------------------------------------------
tmp = tempfile.mkdtemp(prefix='kit-hide-axis-')
try:
    for f in ('u6-hide-render', 'sets', 'assets', 'render', 'arrows'):
        shutil.copy(os.path.join(ROOT, 'unit6-build/spec', f + '.json'), tmp)
    evil = load('unit6-build/spec', 'arrows')
    evil['axis_dashes']['items'][0]['drawn_runs'] = [[350, 699]]
    json.dump(evil, open(os.path.join(tmp, 'arrows.json'), 'w'))
    eplan = bu.hide_plan(tmp)
    print('hostile shifted axis-0 drawn 350-699: hidden@345 plan',
          'Axis dash | axis-0' in X.hide_listing(plan, helpers, 345),
          'hostile', 'Axis dash | axis-0' in X.hide_listing(eplan, helpers, 345))
    assert 'Axis dash | axis-0' not in X.hide_listing(plan, helpers, 345)
    assert 'Axis dash | axis-0' in X.hide_listing(eplan, helpers, 345)
    evil['axis_dashes']['items'][0]['drawn_runs'] = '340-699'
    json.dump(evil, open(os.path.join(tmp, 'arrows.json'), 'w'))
    try:
        bu.hide_plan(tmp)
        raise SystemExit('malformed axis_dashes not refused')
    except Exception as e:
        print('hostile malformed drawn_runs refused:', type(e).__name__, str(e)[:90])
        assert 'drawn_runs' in str(e)
finally:
    shutil.rmtree(tmp)

def hide_probs(plan_):
    layers = dict(assets={}, sets={'groups': {}}, layout={'objects': {}},
                  anim={}, look={}, camera={}, hide_plan=plan_)
    probs, counts = X.builder_resolution(
        layers, {'assets': {'objects': ['x'], 'materials': [], 'collections': []}})
    return [p for p in probs if p.startswith('hide_carriers')], counts.get('hide_late')

base = {'keyed': {'Axis dash | axis-0': [[1, 339]]}, 'driven': {}}
cases = [
    ('valid late exempts late carrier', dict(base, late=['Axis dash | axis-0']), 0),
    ('no late: unknown carrier fails', dict(base), 1),
    ('late as string', dict(base, late='Axis dash | axis-0'), 1),
    ('late naming non-keyed', dict(base, late=['Nope']), 1),
    ('late duplicate', dict(base, late=['Axis dash | axis-0'] * 2), 1),
    ('late falsy 0', dict(base, late=0), 1),
    ('late falsy empty string', dict(base, late=''), 1),
    ('late falsy False', dict(base, late=False), 1),
]
for label, p, want in cases:
    probs, n_late = hide_probs(p)
    print('builder_resolution', label, 'hide_carriers problems', len(probs), probs[:1])
    assert (len(probs) == want if want == 0 else len(probs) >= want), (label, probs)

print('KIT-HIDE-AXIS-DASH PROOF PASS')
