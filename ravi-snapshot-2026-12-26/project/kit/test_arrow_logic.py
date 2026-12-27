"""Arrow logic tests (film tier) -- plain Python, no Blender. Split from the former kit test_staging (SYS-GATE-FILM-ONLY-2).

Reference values from unit3-build/FIX-PATTERNS.md; known-bads are the v6
values quoted there (FRAME-AUDIT rows 5/6/7a/7b, X2-X3). Each check must
PASS its reference and FAIL every known-bad; then the known-bad catalogue
(ops/known_bad_shapes.assert_all_fail) probes each check's input.

Run: python3 kit/test_arrow_logic[.]py (CI check arrow-logic, tier film). Covers P1/P2 head seat and size,
P3/P4 tethers following their word at both ends every frame, P5c overlap shrink, arrow_pair one source,
K7 world settled head tie, and the known-bad catalogue of these checks. The code-structure scanners
(single entry point, staging imports) live in the kit test_staging_imports module (tier report; no .py literal here, so it stays out of this film check closure).
"""
import copy
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser('~/workspace/goals/section-zero-blender-film/hidden_files/ops'))

import arrow_seat as S        # noqa: E402
import leader_rig as L        # noqa: E402
import world_sizing as W      # noqa: E402
from known_bad_shapes import assert_all_fail  # noqa: E402

FAILS = []
N = [0]


def ok(cond, what):
    N[0] += 1
    if not cond:
        FAILS.append(what)


def raises(fn, what):
    N[0] += 1
    try:
        fn()
    except ValueError:
        return
    except Exception as e:  # unnamed crash is a failure
        FAILS.append('%s: crashed %s' % (what, type(e).__name__))
        return
    FAILS.append('%s: did not refuse' % what)


TRAY = 0.086

# ---------------------------------------------------------------- P1 / P2
hl, hb = S.standard_head(0.014)
ok(abs(hl - 0.119) < 1e-9 and abs(hb - 0.0952) < 1e-9, 'P1 standard head 0.119 x 0.0952')
ok(abs(S.seat_axis_z(TRAY, hb) - (0.086 + 0.0476)) < 1e-12, 'P1 axis z = tray + base_r')
hl2, hb2 = S.standard_head(0.018)
ok(abs(S.seat_axis_z(TRAY, hb2) - (TRAY + hb2 / 2)) < 1e-12, 'P2 boat axis z')

REF_AXIS = {'id': 'B023 RECENT', 'shaft_d': 0.014, 'head_len': hl, 'head_base_d': hb,
            'axis_z': S.seat_axis_z(TRAY, hb), 'surface_z': TRAY}
REF_BOAT = {'id': 'Arrowhead | yacht', 'shaft_d': 0.018, 'head_len': hl2, 'head_base_d': hb2,
            'axis_z': S.seat_axis_z(TRAY, hb2), 'surface_z': TRAY}
ok(S.check_arrow(REF_AXIS) == [], 'P1 reference passes')
ok(S.check_arrow(REF_BOAT) == [], 'P2 reference passes')
EXP = ['B023 RECENT', 'Arrowhead | yacht']
ok(S.check_arrows([REF_AXIS, REF_BOAT], EXP) == [], 'P1/P2 set passes')

# v6 known-bads (FIX-PATTERNS P1/P2)
V6_AXIS = {'id': 'B023 RECENT v6', 'shaft_d': 0.014, 'head_len': 0.268, 'head_base_d': 0.24,
           'axis_z': 0.107, 'surface_z': TRAY}
p = S.check_arrow(V6_AXIS)
ok(any('head length' in x for x in p), 'P1 v6 doubled head fails head-once')
ok(any('dips' in x for x in p), 'P1 v6 sunk head fails seat')
ok(any('head base' in x for x in p), 'P1 v6 base fails')
V6_BOAT = dict(REF_BOAT, id='yacht v6', head_len=0.154, head_base_d=0.124, axis_z=0.124)
p = S.check_arrow(V6_BOAT)
ok(any('dips' in x and '0.024' in x for x in p), 'P2 v6 boat dips 0.024')
ok(not any('head length' in x for x in p), 'P2 v6 boat head proportion is standard (only dip)')
# kit needs_upgrade misses the doubled head -- the reason head-once is a check
import arrows as _A  # noqa: E402
ok(_A.needs_upgrade(0.268, 0.014) is False, 'kit needs_upgrade says v6 head fine (why head-once check exists)')

# enumeration: every field x bad value shape refused by name, never crash
BAD_NUMS = [None, True, False, 'x', float('inf'), float('-inf'), float('nan'), 10 ** 400,
            -(10 ** 400), 10 ** 5000, [], {}, 1e7]
for field in ('shaft_d', 'head_len', 'head_base_d', 'axis_z', 'surface_z'):
    for v in BAD_NUMS:
        r = dict(REF_AXIS); r[field] = v
        try:
            out = S.check_arrow(r)
            ok(out and field in out[0], 'P1 enum %s=%r named' % (field, type(v).__name__))
        except Exception as e:
            ok(False, 'P1 enum %s=%r crashed %s' % (field, type(v).__name__, type(e).__name__))
for field in ('shaft_d', 'head_len', 'head_base_d'):
    for v in (0, -0.01):
        r = dict(REF_AXIS); r[field] = v
        ok(S.check_arrow(r) != [], 'P1 enum %s=%r non-positive fails' % (field, v))
# seat boundary
r = dict(REF_AXIS, axis_z=REF_AXIS['axis_z'] - 0.9e-4); ok(S.check_arrow(r) == [], 'seat inside tol passes')
r = dict(REF_AXIS, axis_z=REF_AXIS['axis_z'] - 1.1e-4); ok(S.check_arrow(r) != [], 'seat beyond tol fails')
r = dict(REF_AXIS, axis_z=REF_AXIS['axis_z'] + 0.05); ok(S.check_arrow(r) != [], 'floating head without clearance fails')
r = dict(REF_AXIS, axis_z=REF_AXIS['axis_z'] + 0.05, clearance=0.05); ok(S.check_arrow(r) == [], 'declared clearance passes')
for v in (-0.01, None, float('nan'), True, 10 ** 400):
    ok(S.check_arrow(dict(REF_AXIS, clearance=v)) != [], 'clearance %r fails' % (type(v).__name__,))
# head ratio boundary
for k, good in ((1.019, True), (1.021, False), (0.981, True), (0.979, False), (2.0, False)):
    r = dict(REF_AXIS, head_len=hl * k)
    ok((S.check_arrow(r) == []) == good, 'head ratio x%.3f -> %s' % (k, good))
ok(S.check_arrows([], EXP) != [], 'empty arrows fails')
ok(S.check_arrows([REF_AXIS, REF_AXIS], EXP) != [], 'duplicate arrow fails')
ok(S.check_arrows([REF_AXIS], EXP) != [], 'missing expected arrow fails')
ok(S.check_arrows([REF_AXIS, REF_BOAT, dict(REF_BOAT, id='extra')], EXP) != [], 'extra arrow fails')
ok(S.check_arrows([REF_AXIS, REF_BOAT], None) != [], 'no expected set fails')
ok(S.check_arrow(dict(REF_AXIS, id=None)) != [], 'arrow without id fails')
ok(S.check_arrows('x', EXP) != [], 'non-list fails')
ok(S.check_arrow(None) != [], 'non-dict fails')
# length cap (35%)
hc, bc = S.standard_head(0.014, length=0.2)
ok(abs(hc - 0.07) < 1e-12, 'head capped at 35% of arrow length')
ok(S.check_arrow(dict(REF_AXIS, length=0.2)) != [], 'uncapped head on short arrow fails')
# plan_arrow refusals
PLAN = {'id': 'B023 EARLIER', 'shaft_d': 0.014, 'surface_z': TRAY, 'head': 'standard'}
pl = S.plan_arrow(PLAN)
ok(abs(pl['axis_z'] - REF_AXIS['axis_z']) < 1e-12 and pl['rod_z'] == pl['axis_z'], 'plan lifts rod and head together')
raises(lambda: S.plan_arrow(dict(PLAN, head={'len': 0.268})), 'plan refuses literal head')
raises(lambda: S.plan_arrow(dict(PLAN, head='doubled')), 'plan refuses non-standard head')
raises(lambda: S.plan_arrow(dict(PLAN, sizing='camera')), 'plan refuses camera sizing')
raises(lambda: S.plan_arrow(dict(PLAN, clearance=-0.01)), 'plan refuses negative clearance')
raises(lambda: S.plan_arrow(dict(PLAN, id='')), 'plan refuses empty id')
raises(lambda: S.plan_arrow([]), 'plan refuses non-dict')
for v in BAD_NUMS:
    raises(lambda v=v: S.plan_arrow(dict(PLAN, surface_z=v)), 'plan surface_z %s' % type(v).__name__)


# ---------------------------------------------------------------- overlap factor (round 2)
def lab(x):
    return S._key_label(x) if not isinstance(x, dict) else '{%s}' % ', '.join(S._key_label(k) for k in x)


def ov(f, mode='shrink', src='world_overlap', timing='static'):
    return {'factor': f, 'mode': mode, 'source': src, 'timing': timing}


def boat(f=None, mode='shrink', built=None, declare=True):
    """Seated boat head built with factor `built` (default f) / mode; declared or not."""
    b = f if built is None else built
    h, w = S.standard_head(0.018)
    lf = b if (b is not None and mode == 'shrink') else 1.0
    bf = b if b is not None else 1.0
    r = {'id': 'Arrowhead | speedboat', 'shaft_d': 0.018, 'head_len': h * lf, 'head_base_d': w * bf,
         'surface_z': TRAY, 'axis_z': TRAY + w * bf / 2}
    if declare and f is not None:
        r['overlap'] = ov(f, mode)
    return r


# factor x mode x declared table (keep list: canoe/kayak 0.904, houseboat/speedboat 0.612)
for f in (0.904, 0.612):
    for mode in ('shrink', 'thinner'):
        ok(S.check_arrow(boat(f, mode)) == [], 'overlap x%.3g %s declared passes' % (f, mode))
        ok(S.check_arrow(boat(f, mode, declare=False)) != [], 'overlap x%.3g %s undeclared fails' % (f, mode))
        other = 'thinner' if mode == 'shrink' else 'shrink'
        ok(S.check_arrow(dict(boat(f, mode), overlap=ov(f, other))) != [],
           'overlap x%.3g built %s declared %s fails' % (f, mode, other))
    ok(S.check_arrow(boat(f, built=0.904 if f == 0.612 else 0.612)) != [], 'overlap declared x%.3g built other factor fails' % f)
# U3-KIT-STAGING-5: timing episode = standard head at rest (the shrink is world_sizing's episode)
for f in (0.904, 0.612):
    for mode in ('shrink', 'thinner'):
        ok(S.check_arrow(dict(boat(None), overlap=ov(f, mode, timing='episode'))) == [],
           'K5 episode x%.3g %s: standard head at rest passes' % (f, mode))
        ok(S.check_arrow(dict(boat(f, mode), overlap=ov(f, mode, timing='episode'))) != [],
           'K5 episode x%.3g %s: head built at factor fails (factor would apply twice)' % (f, mode))
        ok(S.check_arrow(dict(boat(None), overlap=ov(f, mode))) != [],
           'K5 static x%.3g %s: standard head fails (static head is built once at factor)' % (f, mode))
for bt in (None, 'Static', 'episodic', 'dynamic', 1, True, '', ' static'):
    o = ov(0.612)
    if bt is None:
        del o['timing']
    else:
        o['timing'] = bt
    out = S.check_arrow(dict(boat(0.612), overlap=o))
    ok(out != [] and 'timing' in out[0], 'K5 arrow_seat timing %r refused by name: %s' % (bt, out[:1]))
ok(S.overlap_timing(None) is None and S.rest_factors(None) == (1.0, 1.0), 'K5 undeclared overlap = standard at rest')
ok(S.rest_factors(ov(0.612, timing='episode')) == (1.0, 1.0) and S.rest_factors(ov(0.612)) == (0.612, 0.612)
   and S.rest_factors(ov(0.612, 'thinner')) == (1.0, 0.612), 'K5 rest_factors static/episode/thinner')
ok(S.check_arrow(dict(boat(0.612), axis_z=TRAY + S.standard_head(0.018)[1] / 2)) != [],
   'overlap seat uses live base: shrunk head seated at standard radius floats -> fails')
ok(S.check_arrow(boat(None)) == [], 'undeclared standard head still passes')
for bad_ov in ('x', 0.612, [], ov(1.0), ov(1.2), ov(0), ov(-0.5), ov(float('nan')), ov(True), ov(10 ** 400),
               ov(0.612, 'grow'), ov(0.612, None), ov(0.612, src='screen'), ov(0.612, src='camera'), ov(0.612, src=None),
               dict(ov(0.612), extra=1), {'factor': 0.612, 'mode': 'shrink'}, {10 ** 5000: 1}):
    r = dict(boat(0.612), overlap=bad_ov)
    try:
        out = S.check_arrow(r)
        ok(out != [] and 'overlap' in out[0], 'overlap malformed %s named: %s' % (lab(bad_ov)[:40], [lab(o) for o in out[:1]]))
    except Exception as e:
        ok(False, 'overlap malformed %s crashed %s' % (lab(bad_ov)[:40], type(e).__name__))
for k in ('overlap_factor', 'Overlap', 'shrink', 'factor', 'thinner'):
    r = boat(0.612, declare=False); r[k] = 0.612
    out = S.check_arrow(r)
    ok(out != [] and 'overlap-like' in out[0], 'record misspelt declaration %s refused by name' % k)
ok(S.check_arrow(dict(REF_AXIS, dump_extra=1)) == [], 'record extra unrelated dump field tolerated')
# plan_arrow: declared factor builds standard x factor, unknown keys refused by name
pl = S.plan_arrow(dict(PLAN, shaft_d=0.018, overlap=ov(0.612)))
h18, w18 = S.standard_head(0.018)
ok(abs(pl['head_len'] - h18 * 0.612) < 1e-12 and abs(pl['head_base_d'] - w18 * 0.612) < 1e-12
   and abs(pl['axis_z'] - (TRAY + w18 * 0.612 / 2)) < 1e-12, 'plan x0.612 shrink: head and seat from factored base')
pl = S.plan_arrow(dict(PLAN, shaft_d=0.018, overlap=ov(0.612, 'thinner')))
ok(abs(pl['head_len'] - h18) < 1e-12 and abs(pl['head_base_d'] - w18 * 0.612) < 1e-12, 'plan thinner-only expressible')
ok(S.check_arrow(dict(pl, shaft_d=0.018, surface_z=TRAY)) == [], 'plan output passes check (round trip)')
pl = S.plan_arrow(dict(PLAN, shaft_d=0.018, overlap=ov(0.612, timing='episode')))
ok(abs(pl['head_len'] - h18) < 1e-12 and abs(pl['head_base_d'] - w18) < 1e-12 and abs(pl['axis_z'] - (TRAY + w18 / 2)) < 1e-12
   and pl['overlap']['timing'] == 'episode', 'K5 plan episode: standard head, standard seat, timing carried')
ok(S.check_arrow(dict(pl, shaft_d=0.018, surface_z=TRAY)) == [], 'K5 plan episode round trip')
raises(lambda: S.plan_arrow(dict(PLAN, overlap={'factor': 0.612, 'mode': 'shrink', 'source': 'world_overlap'})), 'K5 plan overlap without timing')
for k in ('overlap_factor', 'factor', 'head_len', 'colour', 'Overlap', 10 ** 5000):
    try:
        S.plan_arrow(dict(PLAN, **{k: 0.6}) if isinstance(k, str) else {**PLAN, k: 0.6})
        ok(False, 'plan unknown key %s not refused' % lab(k)[:20])
    except ValueError as e:
        ok('unknown arrow spec keys' in str(e), 'plan unknown key %s refused by name' % lab(k)[:20])
    except Exception as e:
        ok(False, 'plan unknown key crashed %s' % type(e).__name__)
for bad_ov in (ov(1.0), ov(0.612, src='screen'), ov(0.612, 'grow'), 'x'):
    raises(lambda b=bad_ov: S.plan_arrow(dict(PLAN, overlap=b)), 'plan overlap %s' % str(bad_ov)[:30])


# ---------------------------------------------------------------- fake bpy (recording)
class FakeCons:
    def __init__(self, owner):
        self.items, self.owner = [], owner

    def new(self, t):
        c = type('C', (), {})()
        c.type = t
        self.items.append(c)
        return c


class FakeObj(dict):
    def __init__(self, name, data):
        super().__init__()
        self.name, self.data, self.parent = name, data, None
        self.location = (0, 0, 0)
        self.constraints = FakeCons(self)
        self.visible_shadow = True   # Blender default
        self.keys_written = []

    def keyframe_insert(self, path, frame=None):
        self.keys_written.append(path)


class FakeMesh:
    def __init__(self, name):
        self.name, self.v, self.f = name, None, None

    def from_pydata(self, v, e, f):
        self.v, self.f = v, f


class FakeColl:
    def __init__(self, name, maker):
        self.name, self.maker, self.store = name, maker, {}

    def new(self, name, data=None):
        if name in self.store:
            name = name + '.001'
        o = self.maker(name, data) if self.maker is FakeObj else FakeMesh(name)
        self.store[name] = o
        return o


class FakeBpy:
    def __init__(self):
        self.data = type('D', (), {})()
        self.data.objects = FakeColl('objects', FakeObj)
        self.data.meshes = FakeColl('meshes', FakeMesh)


class Link:
    def __init__(self):
        self.objects = self
        self.linked = []

    def link(self, o):
        self.linked.append(o.name)


def line_basis(start, end, scale=(1, 1, 1), parent=None):
    """Evaluated world 3x3 columns [X, Y, Z] of a Stretch To line from start
    to end: Y = end - start, X/Z unit perpendicular x object scale; `parent`
    (3 columns) premultiplies, modelling an inherited parent transform."""
    y = [e - s for s, e in zip(start, end)]
    ln = math.sqrt(sum(c * c for c in y))
    u = [c / ln for c in y]
    ref = (0, 0, 1) if abs(u[2]) < 0.9 else (1, 0, 0)
    x = [u[1] * ref[2] - u[2] * ref[1], u[2] * ref[0] - u[0] * ref[2], u[0] * ref[1] - u[1] * ref[0]]
    nx = math.sqrt(sum(c * c for c in x)); x = [c / nx for c in x]
    z = [x[1] * u[2] - x[2] * u[1], x[2] * u[0] - x[0] * u[2], x[0] * u[1] - x[1] * u[0]]
    cols = [[c * scale[0] for c in x], [c * scale[1] for c in y], [c * scale[2] for c in z]]
    if parent is not None:
        cols = [[sum(parent[k][i] * col[k] for k in range(3)) for i in range(3)] for col in cols]
    return cols


def record_of(line):
    """Dump-shaped record the GEN eval dump would carry."""
    ys = [v[1] for v in line.data.v]
    xs = [v[0] for v in line.data.v]
    cons = []
    for c in line.constraints.items:
        d = {'type': c.type, 'target': c.target.name}
        for k in ('volume', 'rest_length', 'use_offset', 'use_x', 'use_y', 'use_z', 'target_space', 'owner_space'):
            if hasattr(c, k):
                d[k] = getattr(c, k)
        cons.append(d)
    rad = max(math.hypot(v[0], v[2]) for v in line.data.v)
    return {'name': line.name, 'parent': line.parent.name if line.parent else None,
            'constraints': cons, 'mesh_radius': rad,
            'basis': line_basis((0, 0, 0), (0.3, 0.1, 0.0), tuple(getattr(line, 'scale', (1, 1, 1)))),
            'fcurves': list(line.keys_written), 'visible_shadow': line.visible_shadow,
            'mesh_axis': 'Y' if max(ys) - min(ys) > 10 * (max(xs) - min(xs)) else 'other',
            'mesh_len': max(ys) - min(ys)}


def with_ends(rec, ea, eb, spec):
    """Round 3 evidence: each empty's parent + local, and the spec ends."""
    return dict(rec, tether_a={'parent': ea.parent.name if ea.parent is not None else None, 'local': list(ea.location)},
                tether_b={'parent': eb.parent.name if eb.parent is not None else None, 'local': list(eb.location)},
                **{'from': copy.deepcopy(spec['from']), 'to': copy.deepcopy(spec['to'])})


# ---------------------------------------------------------------- P3 / P4
bpy = FakeBpy()
pin = bpy.data.objects.new('Pin | speedboat', None)
word = bpy.data.objects.new('Word | speedboat', None)
OBJS = {'Pin | speedboat': pin, 'Word | speedboat': word}
LSPEC = {'id': 'B035 | Copper line', 'from': {'obj': 'Pin | speedboat', 'local': [0, 0, 0.05]},
         'to': {'obj': 'Word | speedboat', 'local': [-0.06, 0, 0]}, 'shadow': False,
         'enter': {'frame': 3748, 'frames': 8, 'mode': 'fade'}}
coll = Link()
line, ea, eb, fade = L.build_leader(bpy, LSPEC, OBJS, coll)
ok(line.parent is None and ea.parent is pin and eb.parent is word, 'P3 rig: line unparented, ends parented')
ok(tuple(line.scale) == (1.0, 1.0, 1.0), 'P3 line object scale 1')
cl0, st0 = line.constraints.items
ok(cl0.type == 'COPY_LOCATION' and cl0.target is ea and cl0.use_offset is False
   and cl0.target_space == 'WORLD' and cl0.owner_space == 'WORLD', 'P3 Copy Location world to A')
ok(st0.type == 'STRETCH_TO' and st0.target is eb and st0.volume == 'NO_VOLUME', 'P3 Stretch To to B')
ok(line.keys_written == [], 'P3 builder writes no keys')
ok(line.visible_shadow is False, 'P4 shadow off')
ok(fade == {'frame': 3748, 'frames': 8, 'mode': 'fade'}, 'P3 fade request')
ok(sorted(coll.linked) == sorted([line.name, ea.name, eb.name]), 'P3 all three linked')
REC = with_ends(record_of(line), ea, eb, LSPEC)
ok(L.check_leader_obj(REC) == [], 'P3 built rig passes static check: %s' % L.check_leader_obj(REC))
# v6 known-bad: keyed length/yaw, no constraint, wrong parent
# round-1 rig known-bad (REV-U3-KIT-STAGING): parented under Tether.A of a scaled boat
R1 = dict(REC, parent='Tether.A | B035 | Copper line',
          constraints=[c for c in REC['constraints'] if c['type'] == 'STRETCH_TO'],
          basis=line_basis((0, 0, 0), (0.3, 0.1, 0), parent=[[0.3, 0, 0], [0, 0.3, 0], [0, 0, 1.7]]))
p = L.check_leader_obj(R1)
ok(any('parent' in x for x in p) and any('world radius' in x for x in p) and any('constraint stack' in x for x in p),
   'P3 round-1 rig under scaled parent fails parent + world radius + stack: %s' % p)
V6_TETHER = {'name': 'B035 | Copper line', 'parent': 'Map', 'constraints': [],
             'fcurves': ['scale', 'rotation_euler'], 'visible_shadow': False,
             'mesh_axis': 'other', 'mesh_len': 1.0}
p = L.check_leader_obj(V6_TETHER)
ok(any('Stretch To' in x for x in p) and any('transform keys' in x for x in p), 'P3 v6 keyed tether fails')
V6_THREAD = dict(REC, name='Leader thread | carrack', visible_shadow=True)
ok(any('visible_shadow' in x for x in L.check_leader_obj(V6_THREAD)), 'P4 v6 carrack thread shadow fails')
# static enumeration
for k, v in (('volume', 'VOLUME_XZX'), ('rest_length', 0.5), ('rest_length', True),
             ('rest_length', float('nan')), ('target', 'Word | speedboat'), ('type', 'DAMPED_TRACK')):
    r = copy.deepcopy(REC); r['constraints'][1][k] = v
    ok(L.check_leader_obj(r) != [], 'P3 enum Stretch To %s=%r fails' % (k, v))
for k, v in (('target', 'Tether.B | B035 | Copper line'), ('use_offset', True), ('use_offset', None),
             ('use_x', False), ('use_z', 1), ('target_space', 'LOCAL'), ('owner_space', 'POSE'),
             ('type', 'CHILD_OF'), ('type', 'COPY_TRANSFORMS')):
    r = copy.deepcopy(REC); r['constraints'][0][k] = v
    ok(L.check_leader_obj(r) != [], 'P3 enum constraint %s=%r fails' % (k, v))
    ok(L.check_leader_obj(r) != [], 'P3 enum Copy Location %s=%r fails' % (k, v))
r = copy.deepcopy(REC); r['constraints'].append(dict(r['constraints'][1]))
ok(L.check_leader_obj(r) != [], 'P3 two Stretch To fails')
r = copy.deepcopy(REC); r['constraints'].reverse()
ok(L.check_leader_obj(r) != [], 'P3 Stretch To before Copy Location fails')
r = copy.deepcopy(REC); del r['constraints'][0]
ok(L.check_leader_obj(r) != [], 'P3 missing Copy Location fails')
# world radius enumeration: parent/object scale x skew x mesh radius
for sc, good in (((1, 1, 1), True), ((1, 7.0, 1), True), ((0.3, 1, 0.3), False), ((0.3, 1, 1.7), False),
                 ((1.009, 1, 0.991), True), ((1.011, 1, 1), False), ((1, 1, 0.989), False), ((-1, 1, 1), False)):
    r = copy.deepcopy(REC); r['basis'] = line_basis((0, 0, 0), (0.3, 0.1, 0), scale=sc)
    ok((L.check_leader_obj(r) == []) == good, 'P3 world radius object scale %r -> %s' % (sc, good))
for par, good in (([[1, 0, 0], [0, 1, 0], [0, 0, 1]], True), ([[0.3, 0, 0], [0, 0.3, 0], [0, 0, 0.3]], False),
                  ([[0.3, 0, 0], [0, 0.3, 0], [0, 0, 1.7]], False), ([[1, 0, 0], [0.2, 1, 0], [0, 0, 1]], False),
                  ([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], True)):
    r = copy.deepcopy(REC); r['basis'] = line_basis((0, 0, 0), (0.3, 0.1, 0), parent=par)
    ok((L.check_leader_obj(r) == []) == good, 'P3 world radius under parent %r -> %s' % (par, good))
for k, v in (('basis', None), ('basis', [[1, 0, 0], [0, 1, 0]]), ('basis', [[1, 0, 0], [0, 1, 0], [0, 0, float('nan')]]),
             ('basis', [[0, 0, 0], [0, 1, 0], [0, 0, 1]]), ('mesh_radius', 0.05), ('mesh_radius', None),
             ('mesh_radius', True), ('mesh_radius', 10 ** 400), ('radius', 0), ('radius', 'x'), ('radius', 10 ** 5000)):
    r = copy.deepcopy(REC); r[k] = v
    try:
        ok(L.check_leader_obj(r) != [], 'P3 world-radius evidence %s=%s fails' % (k, type(v).__name__))
    except Exception as e:
        ok(False, 'P3 world-radius evidence %s crashed %s' % (k, type(e).__name__))
r = copy.deepcopy(REC); r['mesh_radius'] = 0.05; r['basis'] = line_basis((0, 0, 0), (0.3, 0.1, 0), scale=(0.1, 1, 0.1))
ok(any('mesh radius' in x for x in L.check_leader_obj(r)), 'P3 mesh 0.05 x object scale 0.1 fails (scale must be 1)')
r = copy.deepcopy(REC); r['radius'] = 0.008; r['mesh_radius'] = 0.008
ok(L.check_leader_obj(r) == [], 'P3 declared non-kit radius consistent passes')
r = copy.deepcopy(REC); del r['parent']
ok(L.check_leader_obj(r) != [], 'P3 parent field missing fails')
for path in ('scale', 'location', 'rotation_quaternion', 'delta_scale'):
    r = copy.deepcopy(REC); r['fcurves'] = [path]
    ok(L.check_leader_obj(r) != [], 'P3 enum key %s fails' % path)
r = copy.deepcopy(REC); r['fcurves'] = ['["sz_fade"]']
ok(L.check_leader_obj(r) == [], 'P3 fade key allowed')
r = copy.deepcopy(REC); r['fcurves'] = ['hide_render']
ok(L.check_leader_obj(r) == [], 'P3 presence key allowed')
r = copy.deepcopy(REC); r['fcurves'] = ['data.something']
ok(L.check_leader_obj(r) != [], 'P3 unexpected keyed channel fails')
r = copy.deepcopy(REC); r['constraints'].append({'type': 'CHILD_OF', 'target': 'x'})
ok(L.check_leader_obj(r) != [], 'P3 extra constraint fails')
r = copy.deepcopy(REC); r['constraints'].append('junk')
ok(L.check_leader_obj(r) != [], 'P3 junk constraint fails')
for k, v in (('visible_shadow', None), ('visible_shadow', 1), ('mesh_axis', 'Z'), ('mesh_len', 2.0),
             ('mesh_len', 10 ** 400), ('parent', 'Tether.A | B035 | Copper line'), ('constraints', None), ('fcurves', None),
             ('fcurves', [None])):
    r = copy.deepcopy(REC); r[k] = v
    try:
        ok(L.check_leader_obj(r) != [], 'P3 enum %s=%r fails' % (k, type(v).__name__))
    except Exception as e:
        ok(False, 'P3 enum %s crashed %s' % (k, type(e).__name__))
ok(L.check_leader_obj(None) != [], 'P3 non-dict')

# spec refusals
raises(lambda: L.validate_leader_spec(dict(LSPEC, to={'world': [0.517, -1.382, 0.09]}), OBJS),
       'P3 refuses hard-coded world end (v6 TETHER_FIX)')
raises(lambda: L.validate_leader_spec(dict(LSPEC, to={'obj': 'Word | gone', 'local': [0, 0, 0]}), OBJS),
       'P3 refuses missing object')
raises(lambda: L.validate_leader_spec(dict(LSPEC, to=dict(LSPEC['from'])), OBJS), 'P3 refuses same-object ends')
raises(lambda: L.validate_leader_spec(dict(LSPEC, shadow=True), OBJS), 'P4 refuses shadow true')
raises(lambda: L.validate_leader_spec(dict(LSPEC, enter={'frame': 1, 'frames': 8, 'mode': 'grow'}), OBJS),
       'P3 refuses grow (length keys)')
for bad_local in ([0, 0], [0, 0, float('nan')], [0, 0, True], 'abc', None, [0, 0, 10 ** 400]):
    raises(lambda b=bad_local: L.validate_leader_spec(
        dict(LSPEC, to={'obj': 'Word | speedboat', 'local': b}), OBJS), 'P3 local %r' % (type(bad_local).__name__,))
for r in (0, -1, 0.5, True, float('inf'), 'x'):
    raises(lambda r=r: L.validate_leader_spec(dict(LSPEC, radius=r), OBJS), 'P3 radius %r' % (r,))
for ent in (None, {'frame': 1.5, 'frames': 8, 'mode': 'fade'}, {'frame': 1, 'frames': 0, 'mode': 'fade'},
            {'frame': True, 'frames': 8, 'mode': 'fade'}):
    raises(lambda e=ent: L.validate_leader_spec(dict(LSPEC, enter=e), OBJS), 'P3 enter %r' % (ent,))

# U4-KIT-LEADER-EXIT: optional exit {frame, frames, mode?} (Unit 4 SO-5 values: enter -7+8 in v3, here 3748+8)
EX_OK = {'frame': 3760, 'frames': 14, 'mode': 'fade'}
ok(L.leader_exit(LSPEC, 'x', LSPEC['enter']) is None, 'EXIT absent -> None (unchanged behaviour)')
ok(L.leader_exit(dict(LSPEC, exit=EX_OK), 'x', LSPEC['enter']) == EX_OK, 'EXIT accepted with mode fade')
ok(L.leader_exit(dict(LSPEC, exit={'frame': 3760, 'frames': 14}), 'x', LSPEC['enter']) == EX_OK,
   'EXIT accepted without mode (defaults to fade)')
_l2, _a2, _b2, fade_x = L.build_leader(bpy, dict(LSPEC, id='EXIT probe', exit=EX_OK), OBJS, Link())
ok(fade_x == {'frame': 3748, 'frames': 8, 'mode': 'fade', 'exit': EX_OK}, 'EXIT carried in the fade request')
ok(_l2.keys_written == [], 'EXIT builder still writes no keys (caller keys the fade)')
for exb in ({'frame': 3760, 'frames': 0}, {'frame': 3760, 'frames': -3}, {'frame': 3760, 'frames': 'x'},
            {'frame': 3760, 'frames': 14.0}, {'frame': 3760, 'frames': True}, {'frame': 'f3', 'frames': 14},
            {'frame': None, 'frames': 14}, {'frame': 3760}, {'frame': 3760, 'frames': 14, 'mode': 'grow'},
            {'frame': 3760, 'frames': 14, 'colour': 1}, [3760, 14], 'fade',
            {'frame': 3750, 'frames': 14}, {'frame': 3756, 'frames': 14}):     # last two: inside/at enter end
    raises(lambda e=exb: L.validate_leader_spec(dict(LSPEC, exit=e), OBJS), 'EXIT refuses %r' % (exb,))
for exb, word in (({'frame': 3760, 'frames': 0}, 'exit.frames'), ({'frame': 3760, 'frames': 'x'}, 'exit.frames'),
                  ({'frame': 3750, 'frames': 14}, 'exit.frame 3750')):
    try:
        L.validate_leader_spec(dict(LSPEC, exit=exb), OBJS); ok(False, 'EXIT named refusal %r' % (exb,))
    except ValueError as e:
        ok('B035 | Copper line' in str(e) and word in str(e), 'EXIT refusal names leader + field: %s' % e)

# evaluated track: rig end follows the word; v6 fixed end does not
def word_pos(f):  # v6 slide f3748-3893: (0.517,-1.382) -> (1.033,-1.506)
    t = min(1.0, max(0.0, (f - 3748) / 145.0))
    return (0.517 + t * (1.033 - 0.517), -1.382 + t * (-1.506 + 1.382), 0.09)


LIFE = (3748, 3893)
PIN = (0.3, -1.2, 0.14)
RIG = [{'f': f, 'start': list(PIN), 'pin': list(PIN), 'end': list(word_pos(f)), 'attach': list(word_pos(f)),
        'basis': line_basis(PIN, word_pos(f))} for f in range(LIFE[0], LIFE[1] + 1)]
V6 = [{'f': f, 'start': list(PIN), 'pin': list(PIN), 'end': [0.517, -1.382, 0.09], 'attach': list(word_pos(f)),
       'basis': line_basis(PIN, word_pos(f))} for f in range(LIFE[0], LIFE[1] + 1)]
ok(L.check_leader_track(RIG, LIFE) == [], 'P3 rig track passes')
p = L.check_leader_track(V6, LIFE)
ok(len(p) > 100, 'P3 v6 fixed end fails across the slide (%d frames)' % len(p))
ok(L.check_leader_track([], LIFE) != [], 'P3 empty track fails')
ok(L.check_leader_track(RIG[:-1], LIFE) != [], 'P3 missing last frame fails')
ok(L.check_leader_track(RIG + [dict(RIG[0], f=4000)], LIFE) != [], 'P3 far-after frame fails')
ok(L.check_leader_track(RIG + [RIG[3]], LIFE) != [], 'P3 duplicate frame fails')
ok(L.check_leader_track(RIG, (5, 1)) != [], 'P3 bad life fails')
ok(L.check_leader_track(RIG, None) != [], 'P3 no life fails')
# world radius over life: boat scale animating 1 -> 0.3 under a parented line fails from the first changed frame
SCALED = [dict(r, basis=line_basis(PIN, word_pos(r['f']), parent=[[s_, 0, 0], [0, s_, 0], [0, 0, s_]]))
          for r in RIG for s_ in [1.0 - 0.7 * min(1.0, (r['f'] - LIFE[0]) / 20.0)]]
p = L.check_leader_track(SCALED, LIFE)
ok(any('world radius' in x for x in p) and not any(x.startswith('leader track: f3748') for x in p),
   'P3 track: inherited parent scale drift fails, frame 1 fine')
SKEW = [dict(r, basis=line_basis(PIN, word_pos(r['f']), parent=[[1, 0, 0], [0, 1, 0], [0.3, 0, 1]])) for r in RIG]
ok(any('skew' in x or 'perpendicular' in x or 'world radius' in x for x in L.check_leader_track(SKEW, LIFE)),
   'P3 track: skewed parent fails')
NOB = [{k: v for k, v in r.items() if k != 'basis'} for r in RIG]
ok(len(L.check_leader_track(NOB, LIFE)) >= len(RIG), 'P3 track: missing basis fails every frame by name')
for mr, w in ((None, 0.005), (0.005, None), (True, 0.005), (0.005, 10 ** 400), (0, 0.005)):
    ok(L.check_leader_track(RIG, LIFE, mr, w) != [], 'P3 track: bad mesh_radius/want %r/%r fails' % (type(mr).__name__, type(w).__name__))

# ---- round 3 (REV-U3-KIT-STAGING-2 N2): both ends judged, statically and per frame
ok(REC['tether_a'] == {'parent': 'Pin | speedboat', 'local': [0, 0, 0.05]}
   and REC['tether_b']['parent'] == 'Word | speedboat', 'N2 built rig evidence: A on pin, B on word at locals')
for ek, ev, why in (('tether_a', None, 'A evidence missing'), ('tether_b', None, 'B evidence missing'),
                    ('tether_a', {'local': [0, 0, 0.05]}, 'A parent field missing'),
                    ('tether_a', {'parent': None, 'local': [0, 0, 0.05]}, 'A unparented (left in world)'),
                    ('tether_a', {'parent': 'Word | speedboat', 'local': [0, 0, 0.05]}, 'A on the word'),
                    ('tether_a', {'parent': 'Boat | speedboat', 'local': [0, 0, 0.05]}, 'A on wrong object'),
                    ('tether_b', {'parent': 'Pin | speedboat', 'local': [-0.06, 0, 0]}, 'B on the pin'),
                    ('tether_b', {'parent': None, 'local': [-0.06, 0, 0]}, 'B unparented'),
                    ('tether_a', {'parent': 'Pin | speedboat', 'local': [0.3, 0, 0.05]}, 'A local 0.3 u off'),
                    ('tether_a', {'parent': 'Pin | speedboat', 'local': [0, 0, 0.05 + 2e-6]}, 'A local 2e-6 off'),
                    ('tether_b', {'parent': 'Word | speedboat', 'local': [0, 0, 0]}, 'B local off'),
                    ('tether_a', {'parent': 'Pin | speedboat', 'local': None}, 'A local missing'),
                    ('tether_a', {'parent': 'Pin | speedboat', 'local': [0, 0, float('nan')]}, 'A local nan'),
                    ('tether_a', 'Pin | speedboat', 'A evidence not a dict')):
    r = dict(REC); r[ek] = ev
    ok(L.check_leader_obj(r) != [], 'N2 static %s fails' % why)
for sk in ('from', 'to'):
    r = {k: v for k, v in REC.items() if k != sk}
    ok(any('declared %s end missing' % sk in x for x in L.check_leader_obj(r)), 'N2 static declared %s missing fails by name' % sk)
r = dict(REC, tether_a={'parent': 'Pin | speedboat', 'local': [0, 0, 0.05 + 5e-7]})
ok(L.check_leader_obj(r) == [], 'N2 static local within 1e-6 passes')
for off, good in ((0.0, True), (5e-5, True), (2e-4, False), (0.3, False)):
    tr = [dict(x, start=[PIN[0] + off, PIN[1], PIN[2]]) for x in RIG]
    p = L.check_leader_track(tr, LIFE)
    ok((p == []) == good, 'N2 track start %g u off pin -> %s' % (off, 'pass' if good else 'fail'))
tr = [dict(x, start=[PIN[0] + (0.3 if x['f'] == 3800 else 0), PIN[1], PIN[2]]) for x in RIG]
ok([y for y in L.check_leader_track(tr, LIFE) if 'start' in y] == ['leader track: f3800 start 0.3 u off the pin'],
   'N2 track one-frame start drift named at its frame')
for k in ('start', 'pin'):
    tr = [{a: b for a, b in x.items() if a != k} for x in RIG]
    ok(len([y for y in L.check_leader_track(tr, LIFE) if 'start-vs-pin' in y]) == len(RIG),
       'N2 track missing %s fails every frame by name' % k)
    tr = [dict(x, **{k: [0, 0, True]}) for x in RIG]
    ok(L.check_leader_track(tr, LIFE) != [], 'N2 track %s bool component fails' % k)

# annotation shadows over a scene
SCENE = [{'name': 'Leader thread | carrack', 'visible_shadow': False},
         {'name': 'Leader thread | houseboat', 'visible_shadow': False},
         {'name': 'B035 | Copper line', 'visible_shadow': False},
         {'name': 'Tether.A | B035 | Copper line', 'type': 'EMPTY', 'visible_shadow': True},
         {'name': 'Boat | carrack', 'visible_shadow': True}]
ANN = ['Leader thread | carrack', 'Leader thread | houseboat', 'B035 | Copper line']
ok(L.check_annotation_shadows(SCENE, ANN) == [], 'P4 scene passes')
ok(L.check_annotation_shadows(SCENE, None) != [], 'P4 no expected set fails')
r = copy.deepcopy(SCENE); r[0]['name'] = 'Thread carrack'
ok(L.check_annotation_shadows(r, ANN) != [], 'P4 renamed annotation escaping grammar fails')
r = copy.deepcopy(SCENE); r.append(dict(r[4]))
ok(L.check_annotation_shadows(r, ANN) != [], 'P4 duplicate object fails')
r = copy.deepcopy(SCENE); del r[4]['name']
ok(L.check_annotation_shadows(r, ANN) != [], 'P4 nameless object fails')
V6_SCENE = copy.deepcopy(SCENE); V6_SCENE[0]['visible_shadow'] = True; V6_SCENE[1]['visible_shadow'] = True
ok(len(L.check_annotation_shadows(V6_SCENE, ANN)) == 2, 'P4 v6 carrack + houseboat fail')
ok(L.check_annotation_shadows([SCENE[4]], ANN) != [], 'P4 no annotations = empty evidence fails')
ok(L.check_annotation_shadows([{'name': 'Thing', 'props': {'kit_annotation': 'leader'}, 'visible_shadow': True}], ['Thing']) != [],
   'P4 marker identity counts')
ok(not L.is_annotation('Leadership board') and not L.is_annotation('Copper line extra'), 'P4 grammar anchored')

# ---------------------------------------------------------------- P5c
WREC = {'name': 'Arrow | yacht', 'sizing': 'world', 'life': (10, 14), 'fcurves': ['["sz_fade"]'],
        'dims': {f: [0.018, 0.5, 0.018] for f in range(10, 15)}}
ok(W.check_world_sizing(WREC) == [], 'P5c reference passes')
V6_W = dict(WREC, sizing='camera', fcurves=['scale'],
            dims={f: [0.018 * (1 + 0.05 * (f - 10)), 0.5, 0.018] for f in range(10, 15)})
p = W.check_world_sizing(V6_W)
ok(any('sizing' in x for x in p) and any('scale channel' in x for x in p) and any('dims change' in x for x in p),
   'P5c v6 camera sizing fails all three')
# U3-KIT-STAGING-4: an overlap episode is the kit grammar (stable_overlap_factors) holding the arrow's
# declared factor; the round-1..3 fixture (pop to x0.555 for 2 frames) is now a known-bad below.
def kit_episode(c, core, life):
    return _A.stable_overlap_factors({'h': {f: c for f in range(core[0], core[1] + 1)}},
                                     {'h': list(range(life[0], life[1] + 1))})['h']


def keys_of(dims, full):
    return {f: [a / b for a, b in zip(v, full)] for f, v in dims.items()}


OV612 = {'factor': 0.612, 'mode': 'shrink', 'source': 'world_overlap', 'timing': 'episode'}
SDW = 0.018


def headify(rec, base, sd=SDW):
    """U3-KIT-STAGING-5: map a fixture's dims per axis from its settled `base` onto the kit standard
    head of shaft sd (base, length, base -- length on y), add shaft_d. Ratios (dot, ramps, keys) unchanged."""
    hl_, hb_ = S.standard_head(sd)
    T = (hb_, hl_, hb_)
    r = dict(rec)
    r['dims'] = {f: [v[i] * T[i] / base[i] for i in range(3)] if isinstance(v, (list, tuple)) and len(v) == 3 else v
                 for f, v in rec['dims'].items()}
    r['shaft_d'] = sd
    return r

_KE = kit_episode(0.612, (50, 59), (10, 109))
EP = dict(WREC, life=(10, 109), fcurves=['scale'], overlap=OV612,
          overlap_episodes=[{'first': 30, 'last': 79, 'world_overlap': True}],
          dims={f: [0.018 * _KE[f], 0.5 * _KE[f], 0.018 * _KE[f]] for f in range(10, 110)})
EP['scale_keys'] = keys_of(EP['dims'], [0.018, 0.5, 0.018])
EP = headify(EP, [0.018, 0.5, 0.018])
ok(W.check_world_sizing(EP) == [], 'P5c declared world overlap episode (kit grammar) allowed: %s' % W.check_world_sizing(EP)[:2])
OLD_EP = dict(WREC, fcurves=['scale'], overlap_episodes=[{'first': 11, 'last': 12, 'world_overlap': True}],
              dims={f: ([0.01, 0.5, 0.01] if f in (11, 12) else [0.018, 0.5, 0.018]) for f in range(10, 15)})
OLD_EP['scale_keys'] = keys_of(OLD_EP['dims'], [0.018, 0.5, 0.018])
ok(W.check_world_sizing(headify(dict(OLD_EP, overlap={'factor': 0.555, 'mode': 'thinner', 'source': 'world_overlap', 'timing': 'episode'}), [0.018, 0.5, 0.018])) != [],
   'K4 round-1 fixture (2-frame pop, no ramps) now fails')
for ep in ({'first': 30, 'last': 79}, {'first': 9, 'last': 79, 'world_overlap': True},
           {'first': 79, 'last': 30, 'world_overlap': True}, 'x'):
    ok(W.check_world_sizing(dict(EP, overlap_episodes=[ep])) != [], 'P5c bad episode %r fails' % (ep,))
ok(W.check_world_sizing(dict(V6_W, sizing='world', fcurves=[' scale '])) != [], 'P5c padded scale path caught')
for k, v in (('life', None), ('life', (14, 10)), ('dims', {}), ('fcurves', None), ('overlap_episodes', 'x'), ('name', None)):
    ok(W.check_world_sizing(dict(WREC, **{k: v})) != [], 'P5c %s=%r fails' % (k, v))
for bad in ([0, 0.5, 0.018], [float('nan'), 0.5, 0.018], [True, 0.5, 0.018], [10 ** 400, 1, 1], [1, 1]):
    d = dict(WREC['dims']); d[12] = bad
    ok(W.check_world_sizing(dict(WREC, dims=d)) != [], 'P5c dims %r fails' % (bad,))
d = dict(WREC['dims']); del d[14]
ok(W.check_world_sizing(dict(WREC, dims=d)) != [], 'P5c missing life frame fails')
d = dict(WREC['dims']); d[99] = [0.018, 0.5, 0.018]
ok(W.check_world_sizing(dict(WREC, dims=d)) != [], 'P5c far-after dims fails')
# ---- round 3 (REV-U3-KIT-STAGING-2 N1): kit draw_on entrance / exit / overlap spans
def head_dims(sc):
    return {f: [0.1 * s_, 0.1 * s_, 0.1 * s_] for f, s_ in sc.items()}


DRAW = head_dims({10: .03, 11: .27, 12: .52, 13: .76})
DRAW.update(head_dims({f: 1.0 for f in range(14, 60)}))
ENT = {'name': 'Head | canoe', 'sizing': 'world', 'life': (10, 59), 'fcurves': ['scale', 'location'],
       'dims': DRAW, 'size_spans': [{'kind': 'entrance', 'first': 10, 'last': 13}],
       'scale_keys': {10: [.03] * 3, 14: [1.0] * 3}}   # kit draw_on: dot key f0, full key at g
ok(W.check_world_sizing(ENT) == [], 'N1 kit draw_on head entrance declared passes: %s' % W.check_world_sizing(ENT))
ok(W.check_world_sizing({k: v for k, v in ENT.items() if k != 'size_spans'}) != [], 'N1 same entrance undeclared fails')
SH = {f: [0.5 * max(1e-5, k_), 0.018, 0.018] for f, k_ in ((20, 0.003), (21, 0.3), (22, 0.6), (23, 0.9))}
SH.update({f: [0.5, 0.018, 0.018] for f in range(24, 40)})
SHAFT = {'name': 'Length | canoe', 'sizing': 'world', 'life': (20, 39), 'fcurves': ['scale'], 'dims': SH,
         'size_spans': [{'kind': 'entrance', 'first': 20, 'last': 23}],
         'scale_keys': {20: [0.003, 1, 1], 24: [1, 1, 1]}}
ok(W.check_world_sizing(SHAFT) == [], 'N1 kit draw_on shaft (scale.x 0.003->1) declared passes')
V6E = head_dims({f: max(1e-5, (f - 100) / 6.0) for f in range(100, 106)}); V6E.update(head_dims({f: 1.0 for f in range(106, 130)}))
ok(W.check_world_sizing(dict(ENT, life=(100, 129), dims=V6E, size_spans=[{'kind': 'entrance', 'first': 100, 'last': 105}],
                            scale_keys=keys_of({f: V6E[f] for f in range(100, 107)}, [0.1] * 3))) == [],
   'N1 v6 live shape (1e-5 -> 1 over 6 f) passes as declared entrance')
EXIT = dict(DRAW); EXIT.update(head_dims({56: .7, 57: .4, 58: .1, 59: .02}))
X = dict(ENT, dims=EXIT, size_spans=[{'kind': 'entrance', 'first': 10, 'last': 13}, {'kind': 'exit', 'first': 56, 'last': 59}],
         scale_keys={**ENT['scale_keys'], **keys_of({f: EXIT[f] for f in range(55, 60)}, [0.1] * 3)})
ok(W.check_world_sizing(X) == [], 'N1 entrance + shrink exit declared passes')
ok(W.check_world_sizing(dict(X, size_spans=X['size_spans'][:1])) != [], 'N1 exit undeclared fails')
OVL = dict(DRAW); OVL.update(head_dims({30: .612, 31: .612}))   # round-3 pop fixture (now a known-bad)
_KE2 = kit_episode(0.612, (25, 34), (10, 59))
OVK = dict(DRAW); OVK.update(head_dims({f: _KE2[f] for f in range(14, 60)}))
ENT_OV = dict(ENT, dims=OVK, overlap=OV612,
              size_spans=ENT['size_spans'] + [{'kind': 'overlap', 'first': 5, 'last': 54, 'world_overlap': True}],
              scale_keys={**ENT['scale_keys'], **keys_of({f: OVK[f] for f in range(14, 60)}, [0.1] * 3)})
ENT_OV = headify(ENT_OV, [0.1] * 3)
ok(W.check_world_sizing(ENT_OV) != [], 'K4 overlap span overlapping the entrance in time fails')
_KE2 = kit_episode(0.612, (40, 41), (10, 99))
OVK = dict(DRAW); OVK.update(head_dims({f: _KE2[f] for f in range(14, 100)}))
ENT_OV = dict(ENT, life=(10, 99), dims=OVK, overlap=OV612,
              size_spans=ENT['size_spans'] + [{'kind': 'overlap', 'first': 20, 'last': 61, 'world_overlap': True}],
              scale_keys={**ENT['scale_keys'], **keys_of({f: OVK[f] for f in range(14, 100)}, [0.1] * 3)})
ENT_OV = headify(ENT_OV, [0.1] * 3)
ok(W.check_world_sizing(ENT_OV) == [], 'N1 entrance + declared world overlap (kit grammar) passes: %s' % W.check_world_sizing(ENT_OV)[:2])
ok(W.check_world_sizing(dict(ENT, dims=OVL, overlap=OV612, size_spans=ENT['size_spans'] + [{'kind': 'overlap', 'first': 30, 'last': 31, 'world_overlap': True}],
                             scale_keys={**ENT['scale_keys'], **keys_of({f: OVL[f] for f in range(29, 33)}, [0.1] * 3)})) != [],
   'K4 round-3 two-frame pop to x0.612 now fails')
# mechanical enumeration: span kind x placement x size behaviour -> expected
CASES = [
    ('scale change at f30 with no span', dict(ENT, dims=OVL)),
    ('entrance not at life first', dict(ENT, size_spans=[{'kind': 'entrance', 'first': 11, 'last': 13}])),
    ('entrance outside life', dict(ENT, size_spans=[{'kind': 'entrance', 'first': 5, 'last': 13}])),
    ('entrance reversed', dict(ENT, size_spans=[{'kind': 'entrance', 'first': 13, 'last': 10}])),
    ('entrance too short (ends below settled)', dict(ENT, size_spans=[{'kind': 'entrance', 'first': 10, 'last': 12}])),
    ('entrance not from a dot (starts 27%)', dict(ENT, dims={**DRAW, 10: [0.027] * 3})),
    ('entrance shrinks mid-way', dict(ENT, dims={**DRAW, 12: [0.02] * 3})),
    ('entrance above settled', dict(ENT, dims={**DRAW, 12: [0.12] * 3})),
    ('entrance with no growth', dict(ENT, dims=head_dims({f: 1.0 for f in range(10, 60)}))),
    ('exit not at life last', dict(X, size_spans=[X['size_spans'][0], {'kind': 'exit', 'first': 55, 'last': 58}])),
    ('exit grows', dict(X, dims={**EXIT, 58: [0.09] * 3})),
    ('exit above settled', dict(X, dims={**EXIT, 57: [0.11] * 3})),
    ('overlap without world_overlap', dict(ENT, dims=OVL, size_spans=ENT['size_spans'] + [{'kind': 'overlap', 'first': 30, 'last': 31}])),
    ('overlap above settled', dict(ENT, dims={**DRAW, 30: [0.2] * 3}, size_spans=ENT['size_spans'] + [{'kind': 'overlap', 'first': 30, 'last': 30, 'world_overlap': True}])),
    ('two entrances', dict(ENT, size_spans=ENT['size_spans'] * 2)),
    ('unknown span kind', dict(ENT, size_spans=[{'kind': 'camera', 'first': 10, 'last': 13}])),
    ('span bool frame', dict(ENT, size_spans=[{'kind': 'entrance', 'first': True, 'last': 13}])),
    ('span huge int', dict(ENT, size_spans=[{'kind': 'entrance', 'first': 10, 'last': 10 ** 400}])),
    ('size_spans not a list', dict(ENT, size_spans='entrance')),
    ('whole life declared (no settled frame)', dict(ENT, size_spans=[{'kind': 'entrance', 'first': 10, 'last': 59}])),
    ('camera sizing after entrance', dict(ENT, dims={**DRAW, 40: [0.105] * 3})),
    ('sizing camera with spans', dict(ENT, sizing='camera')),
]
for why, rec in CASES:
    ok(W.check_world_sizing(rec) != [], 'N1 enum %s fails' % why)
ok('entrance' in W.check_world_sizing.__doc__ and 'draw_on' in W.check_world_sizing.__doc__, 'N1 docstring names the kept standard')
ok(W.camera_refs('def place(s):\n    return s.x * 2\n') == [], 'P5c clean source no refs')
ok(W.camera_refs('from arrows import perspective_factor\n') != [], 'P5c import ref found')
ok(W.camera_refs('def f(scene):\n    return scene.camera.location\n') == ['camera'], 'P5c attr ref found')
ok(W.camera_refs('x = radial(1)\n') == ['radial'], 'P5c radial() found (P5a cause)')
raises_syntax = False
try:
    W.camera_refs('def (:')
except SyntaxError:
    raises_syntax = True
ok(raises_syntax, 'P5c unparseable source fails closed')
for mod in ('arrow_seat.py', 'leader_rig.py'):
    ok(W.camera_refs(open(os.path.join(HERE, mod)).read()) == [], 'P5c %s reads no camera' % mod)

# ---- U3-KIT-STAGING-4 mechanical enumeration: overlap span judged by the kit grammar
# axes: factor (held = declared / held other / varying) x ease (kit ramp / short ramp / none) x
#       per-frame step (<=6% / >6%) x span vs key range (bound / wide / narrow / keys outside) x mode
LIFE4 = (10, 109)
SD4 = 0.018
_HL4, _HB4 = S.standard_head(SD4)
FULL4 = [_HB4, _HL4, _HB4]                    # U3-KIT-STAGING-5: the kit standard head (length on y)


def ovrec(kf, span=(30, 79), ov=OV612, keys=None, fc=('scale',), dimsfn=None):
    d = {f: (dimsfn(f, kf.get(f, 1.0)) if dimsfn else [c_ * kf.get(f, 1.0) for c_ in FULL4]) for f in range(LIFE4[0], LIFE4[1] + 1)}
    r = {'name': 'Head | speedboat', 'sizing': 'world', 'life': LIFE4, 'fcurves': list(fc), 'dims': d, 'shaft_d': SD4,
         'size_spans': [{'kind': 'overlap', 'first': span[0], 'last': span[1], 'world_overlap': True}],
         'scale_keys': keys_of(d, FULL4) if keys is None else keys}
    if ov is not None:
        r['overlap'] = ov
    return r


KG = kit_episode(0.612, (50, 59), LIFE4)                    # kit ramp 20 f (ramp_frames(0.612))
ok(_A.ramp_frames(0.612) == 20 and _A.ramp_frames(0.3) > 20, 'K4 kit ramp_frames: 20 f at x0.612, longer for x0.3')
KG3 = kit_episode(0.3, (20 + _A.ramp_frames(0.3), 89 - _A.ramp_frames(0.3)), LIFE4)   # 34 f ramps, span 20-89
THIN = {'factor': 0.612, 'mode': 'thinner', 'source': 'world_overlap', 'timing': 'episode'}


def thin_dims(f, k):
    return [_HB4 * k, _HL4, _HB4 * k]       # length on y kept


def _short10(f):                             # smoothstep over 10 f (half the kit ramp), held 40-69
    sm = lambda t: t * t * (3 - 2 * t)  # noqa: E731
    if f <= 30 or f >= 79:
        return 1.0
    if f < 40:
        return 1 - .388 * sm((f - 30) / 10)
    if f <= 69:
        return .612
    return 1 - .388 * sm((79 - f) / 10)


SHORT10 = {f: _short10(f) for f in range(10, 110)}


def lin(f):                                  # 1-frame-step free shape for "varying"
    return 0.8 + 0.2 * math.sin(f / 3)


ENUM4 = [
    # (why, record, expect_pass)
    ('held declared x0.612, kit ramp, bound keys', ovrec(KG), True),
    ('held declared x0.3 (deep), kit long ramp, bound keys', ovrec(KG3, span=(20, 89), ov=dict(OV612, factor=0.3)), True),
    ('thinner mode, base dims eased, length kept', ovrec(KG, ov=THIN, dimsfn=thin_dims), True),
    ('thinner declared but all dims shrink', ovrec(KG, ov=THIN), False),
    ('shrink declared but only base shrinks', ovrec(KG, dimsfn=thin_dims), False),
    ('held x0.3 while x0.612 declared', ovrec(KG3, span=(20, 89)), False),
    ('held x0.612 while x0.3 declared', ovrec(KG, ov=dict(OV612, factor=0.3)), False),
    ('factor varying (breathing) inside span', ovrec({f: (lin(f) if 31 <= f <= 78 else 1.0) for f in range(10, 110)}), False),
    ('no ease (pop) over the core, keys bound', ovrec({f: (0.612 if 31 <= f <= 78 else 1.0) for f in range(10, 110)}), False),
    ('short ramp 10 f inside the span (>6%/frame steps)', ovrec(SHORT10), False),
    ('span wider than episode (keys narrower)', ovrec(KG, span=(25, 84)), False),
    ('span narrower than episode (keys outside)', ovrec(KG, span=(32, 77)), False),
    ('span shorter than two ramps + hold', ovrec(KG, span=(40, 70)), False),
    ('span bound but key evidence missing', ovrec(KG, keys={}), False),
    ('key evidence only covers the hold', ovrec(KG, keys={f: [0.612] * 3 for f in range(50, 60)}), False),
    ('extra key change outside span (camera key f95)', ovrec(KG, keys={**{f: [KG[f]] * 3 for f in range(10, 110)}, 95: [0.99] * 3}), False),
    ('overlap span with no declared overlap', ovrec(KG, ov=None), False),
    ('overlap declared with camera source', ovrec(KG, ov=dict(OV612, source='camera')), False),
    ('overlap declared factor >= 1', ovrec(KG, ov=dict(OV612, factor=1.0)), False),
    ('overlap declared unknown key', ovrec(KG, ov=dict(OV612, extra=1)), False),
    ('malformed key value', ovrec(KG, keys={**{f: [KG[f]] * 3 for f in range(10, 110)}, 40: [float('nan')] * 3}), False),
    ('bool key frame', ovrec(KG, keys={True: [1, 1, 1], 50: [.612] * 3}), False),
    ('delta_scale animated with no delta keys', ovrec(KG, fc=('scale', 'delta_scale')), False),
    ('key value disagrees with evaluated dims (f60 key 0.9, dims full)', ovrec(KG, keys={**{f: [KG[f]] * 3 for f in range(10, 110)}, 60: [0.9] * 3}), False),
    ('key value off by 0.5 on a non-growing axis', ovrec(KG, keys={**{f: [KG[f]] * 3 for f in range(10, 110)}, 40: [KG[40], KG[40] + 0.5, KG[40]]}), False),
]
for why, rec, exp in ENUM4:
    got = W.check_world_sizing(rec)
    ok((got == []) == exp, 'K4 enum %s -> %s%s' % (why, 'pass' if exp else 'fail', '' if (got == []) == exp else ' GOT %s' % got[:2]))
# two declared episodes far apart pass; two the kit grammar would merge (gap <= 45) fail
KGa = kit_episode(0.612, (35, 36), (10, 209)); KGb = kit_episode(0.612, (150, 151), (10, 209))
K2 = {f: min(KGa[f], KGb[f]) for f in range(10, 210)}
r2 = ovrec({}, span=(15, 56)); r2['life'] = (10, 209)
r2['dims'] = {f: [c_ * K2[f] for c_ in FULL4] for f in range(10, 210)}; r2['scale_keys'] = keys_of(r2['dims'], FULL4)
r2['size_spans'] = [{'kind': 'overlap', 'first': 15, 'last': 56, 'world_overlap': True},
                    {'kind': 'overlap', 'first': 130, 'last': 171, 'world_overlap': True}]
ok(W.check_world_sizing(r2) == [], 'K4 two separate kit episodes pass: %s' % W.check_world_sizing(r2)[:2])
KGc = kit_episode(0.612, (35, 36), (10, 209)); KGd = kit_episode(0.612, (70, 71), (10, 209))
r3 = dict(r2, size_spans=[{'kind': 'overlap', 'first': 15, 'last': 56, 'world_overlap': True},
                          {'kind': 'overlap', 'first': 50, 'last': 91, 'world_overlap': True}])
ok(W.check_world_sizing(r3) != [], 'K4 overlapping episode spans fail')
r4 = dict(r2, size_spans=[{'kind': 'overlap', 'first': 15, 'last': 56, 'world_overlap': True},
                          {'kind': 'overlap', 'first': 60, 'last': 101, 'world_overlap': True}])
KM = _A.stable_overlap_factors({'h': {**{f: .612 for f in (35, 36)}, **{f: .612 for f in (80, 81)}}}, {'h': list(range(10, 210))})['h']
r4['dims'] = {f: [c_ * KM[f] for c_ in FULL4] for f in range(10, 210)}; r4['scale_keys'] = keys_of(r4['dims'], FULL4)
ok(W.check_world_sizing(r4) != [], 'K4 two spans the kit grammar merges (gap <= 45 f) fail: declare one episode')
ok(W.camera_refs(open(os.path.join(HERE, 'world_sizing.py')).read()) == [], 'K4 world_sizing reads no camera')

# ---- U3-KIT-STAGING-5 mechanical enumeration: ONE meaning of the declared overlap factor across
# arrow_seat + world_sizing, judged on ONE arrow (both modules read the same fields: overlap.factor /
# mode / timing, shaft_d, head dims at rest (arrow_seat head_len/head_base_d; world_sizing settled dims),
# size_spans, scale_keys). Axes: timing {static, episode, missing, bad} x built rest head {standard,
# standard x factor, standard x factor^2 (double)} x span {none, overlap episode} x mode {shrink, thinner}.
# The pair passes only (static, x factor, none) and (episode, standard, episode).
def pair5(timing, rest, span, mode='shrink', f=0.612):
    o = {'factor': f, 'mode': mode, 'source': 'world_overlap'}
    if timing != 'missing':
        o['timing'] = 'Episode' if timing == 'bad' else timing
    rk = {'standard': 1.0, 'factor': f, 'double': f * f}[rest]
    lf, bf = (rk, rk) if mode == 'shrink' else (1.0, rk)
    seat_r = {'id': 'Head | speedboat', 'shaft_d': SD4, 'head_len': _HL4 * lf, 'head_base_d': _HB4 * bf,
              'surface_z': TRAY, 'axis_z': TRAY + _HB4 * bf / 2, 'overlap': o}
    restd = [_HB4 * bf, _HL4 * lf, _HB4 * bf]
    if span == 'episode':
        kf = KG if f == 0.612 else kit_episode(f, (50, 59), LIFE4)
        dimsfn = (lambda fr, k: [restd[0] * k, restd[1] * (k if mode == 'shrink' else 1.0), restd[2] * k])
        wr = ovrec(kf, ov=o, dimsfn=dimsfn)
    else:
        wr = {'name': 'Head | speedboat', 'sizing': 'world', 'life': LIFE4, 'fcurves': [], 'shaft_d': SD4,
              'dims': {fr: list(restd) for fr in range(LIFE4[0], LIFE4[1] + 1)}, 'overlap': o}
    return S.check_arrow(seat_r), W.check_world_sizing(wr)


ENUM5 = 0
for timing in ('static', 'episode', 'missing', 'bad'):
    for rest in ('standard', 'factor', 'double'):
        for span in ('none', 'episode'):
            for mode in ('shrink', 'thinner'):
                for f in (0.904, 0.612):
                    ra, rw = pair5(timing, rest, span, mode, f)
                    exp = (timing, rest, span) in (('static', 'factor', 'none'), ('episode', 'standard', 'episode'))
                    ENUM5 += 1
                    ok((ra == [] and rw == []) == exp, 'K5 enum timing=%s rest=%s span=%s mode=%s x%.3g -> %s%s'
                       % (timing, rest, span, mode, f, 'pass' if exp else 'refused',
                          '' if (ra == [] and rw == []) == exp else ' GOT %s' % (ra + rw)[:2]))
                    if timing in ('missing', 'bad'):
                        ok(ra and 'timing' in ra[0] and any('timing' in x for x in rw),
                           'K5 enum timing=%s named by both modules' % timing)
ok(ENUM5 == 96, 'K5 enum covers 4x3x2x2x2 = 96 cells')
# review probe case A literally: static rest x0.612 + episode x0.612 (x0.375 of standard) refused either way
for timing in ('static', 'episode'):
    ra, rw = pair5(timing, 'factor', 'episode')
    ok(not (ra == [] and rw == []), 'K5 probe A (%s): factor applied twice refused by the pair' % timing)
ok(W.check_world_sizing(dict(ovrec(KG), shaft_d=None)) != [], 'K5 episode without shaft_d refused (size cannot be tied)')
ok(W.check_world_sizing(dict(ovrec(KG), shaft_d=0.014)) != [], 'K5 episode with another shaft_d refused (settled not its standard head)')


# ---- U3-KIT-STAGING-6: ONE source per arrow (REV-U3-KIT-STAGING-5 P1/P1b/P2). The spec entry is the only
# source of the head-defining fields; both records must carry exactly its values. Dimension source is
# MECHANICAL: an ast scan of arrow_seat.py and world_sizing.py collects (a) every record field each module
# reads and (b) every record field reaching a head-defining call; both sets must equal arrow_pair.BOUND,
# and a dynamic (non-constant) record read inside a head-defining call fails closed.
import ast as _ast
import arrow_pair as PR   # noqa: E402
_HEADFN = {'expected_head', 'standard_head', 'parse_overlap', 'overlap_timing', 'rest_factors'}


def _rec_reads(node):
    const, dyn = set(), []
    for n in _ast.walk(node):
        if isinstance(n, _ast.Call) and isinstance(n.func, _ast.Attribute) and n.func.attr == 'get' \
                and isinstance(n.func.value, _ast.Name) and n.func.value.id == 'rec' and n.args:
            (const.add(n.args[0].value) if isinstance(n.args[0], _ast.Constant) else dyn.append(n.lineno))
        if isinstance(n, _ast.Subscript) and isinstance(n.value, _ast.Name) and n.value.id == 'rec':
            (const.add(n.slice.value) if isinstance(n.slice, _ast.Constant) else dyn.append(n.lineno))
    return const, dyn


SCAN6 = {}
for _m in ('arrow_seat.py', 'world_sizing.py'):
    _t = _ast.parse(open(os.path.join(HERE, _m)).read())
    _all, _ = _rec_reads(_t)
    _head, _hdyn = set(), []
    for _n in _ast.walk(_t):
        if isinstance(_n, _ast.Call):
            _nm = _n.func.id if isinstance(_n.func, _ast.Name) else getattr(_n.func, 'attr', None)
            if _nm in _HEADFN:
                for _a in list(_n.args) + [k.value for k in _n.keywords]:
                    _c, _d = _rec_reads(_a)
                    _head |= _c
                    _hdyn += _d
    SCAN6[_m] = (_all, _head, _hdyn)
    ok(_head == set(PR.BOUND), 'K6 scan %s: head-defining record fields %s == BOUND %s' % (_m, sorted(_head), PR.BOUND))
    ok(not _hdyn, 'K6 scan %s: no dynamic record read inside a head-defining call (lines %s)' % (_m, _hdyn))
_both = (SCAN6['arrow_seat.py'][0] & SCAN6['world_sizing.py'][0])
ok(_both == set(PR.BOUND), 'K6 scan: fields read by BOTH modules %s == BOUND (identity is id/name, bound separately)' % sorted(_both))

SD6, TR6, L6 = 0.014, 0.086, 0.5
_HL6, _HB6 = S.standard_head(SD6, L6)


def _ov6(t, f=0.612, m='shrink'):
    return {'factor': f, 'mode': m, 'source': 'world_overlap', 'timing': t}


def _sm6(t):
    return t * t * (3 - 2 * t)


def _kk6(f, a=30, b=79, c=0.612, rp=20):
    if f < a or f > b:
        return 1.0
    if f < a + rp:
        return 1 - (1 - c) * _sm6((f - a) / rp)
    if f <= b - rp:
        return c
    return c + (1 - c) * _sm6((f - (b - rp)) / rp)


def pair6(kind, aid='Head | houseboat'):
    """Honest bound triple (spec, seat, world): static x0.612 no span / episode standard + span / undeclared."""
    o = {'static': _ov6('static'), 'episode': _ov6('episode'), 'none': None}[kind]
    rk = 0.612 if kind == 'static' else 1.0
    spec = {'id': aid, 'shaft_d': SD6, 'length': L6, 'overlap': copy.deepcopy(o), 'surface_z': TR6,
            'clearance': 0.0, 'head': 'standard', 'sizing': 'world'}
    seat = {'id': aid, 'shaft_d': SD6, 'length': L6, 'overlap': copy.deepcopy(o), 'head_len': _HL6 * rk,
            'head_base_d': _HB6 * rk, 'surface_z': TR6, 'axis_z': TR6 + _HB6 * rk / 2}
    rest = [_HB6 * rk, _HB6 * rk, _HL6 * rk]
    if kind == 'episode':
        life = (10, 99)
        dims = {f: [x * _kk6(f) for x in rest] for f in range(life[0], life[1] + 1)}
        world = {'name': aid, 'sizing': 'world', 'life': life, 'fcurves': ['scale'], 'dims': dims,
                 'size_spans': [{'kind': 'overlap', 'first': 30, 'last': 79, 'world_overlap': True}],
                 'scale_keys': {f: [_kk6(f)] * 3 for f in dims}}
    else:
        life = (10, 15)
        world = {'name': aid, 'sizing': 'world', 'life': life, 'fcurves': [],
                 'dims': {f: list(rest) for f in range(life[0], life[1] + 1)}}
    world.update({'shaft_d': SD6, 'length': L6, 'overlap': copy.deepcopy(o)})
    return spec, seat, world


def _other6(field, val):
    """A different VALID value for the field (so only the binding can refuse it)."""
    if field == 'shaft_d':
        return [val * 0.612, val * 1.05]
    if field == 'length':
        return [0.612 * 8.5 * SD6 / 0.35, val * 2.0]       # first one makes head_dims cap the head at x0.612
    if val is None:
        return [_ov6('static'), _ov6('episode')]
    out = [None]
    for k, alt in (('factor', 0.904 if val['factor'] != 0.904 else 0.612),
                   ('timing', 'episode' if val['timing'] == 'static' else 'static'),
                   ('mode', 'thinner' if val['mode'] == 'shrink' else 'shrink')):
        out.append(dict(val, **{k: alt}))
    return out


ENUM6 = 0
for kind in ('static', 'episode', 'none'):
    sp0, se0, wo0 = pair6(kind)
    ok(PR.check_arrow_pair(sp0, se0, wo0) == [], 'K6 honest %s pair passes: %s' % (kind, PR.check_arrow_pair(sp0, se0, wo0)[:2]))
    for field in PR.BOUND:
        cells = [('missing in seat', 'seat', 'del'), ('missing in world', 'world', 'del'),
                 ('missing in spec', 'spec', 'del'), ('TODO in spec', 'spec', 'todo')]
        cells += [('different in %s (%s)' % (w, _lab6), w, v) for v in _other6(field, sp0[field])
                  for w, _lab6 in (('seat', 'seat'), ('world', 'world'), ('both records', 'both'))]
        for why, where, v in cells:
            sp, se, wo = copy.deepcopy((sp0, se0, wo0))
            tgt = {'seat': [se], 'world': [wo], 'spec': [sp], 'both records': [se, wo]}[where]
            for t in tgt:
                if v == 'del':
                    del t[field]
                elif v == 'todo':
                    t[field] = 'TODO_DUMP:unit3-build/dump/dump-v6.json'
                else:
                    t[field] = copy.deepcopy(v)
            r = PR.check_arrow_pair(sp, se, wo)
            named = ('TODO_DUMP' in ' '.join(r)) if v == 'todo' else (field in ' '.join(r))
            ENUM6 += 1
            ok(r != [] and named, 'K6 enum %s %s %s -> refused naming %s, GOT %s' % (kind, field, why, field, r[:2]))
# per kind: 3 fields x 4 absence/TODO cells + (shaft_d 2 + length 2 + overlap 4 declared / 2 undeclared) x 3 targets
ok(ENUM6 == 2 * (12 + 8 * 3) + (12 + 6 * 3), 'K6 enum cell count %d == 102' % ENUM6)
# SEAT_BOUND (read by arrow_seat only): different / missing in seat or spec -> refused by name; clearance
# absent on BOTH sides is the shared 0.0 default (bound), absent on one side with a non-zero other is refused
ENUM6S = 0
for kind in ('static', 'episode', 'none'):
    sp0, se0, wo0 = pair6(kind)
    for f, cells in (('surface_z', [('seat', 0.05), ('spec', 0.05), ('seat', 'del'), ('spec', 'del')]),
                     ('clearance', [('seat', 0.01), ('spec', 0.01)])):
        for where, v in cells:
            sp, se, wo = copy.deepcopy((sp0, se0, wo0))
            t = se if where == 'seat' else sp
            if v == 'del':
                del t[f]
            else:
                t[f] = v
                if where == 'seat' and f == 'surface_z':
                    t['axis_z'] = v + t['head_base_d'] / 2          # a self-consistent seat on the wrong surface
            r = PR.check_arrow_pair(sp, se, wo)
            ENUM6S += 1
            ok(r != [] and f in ' '.join(r), 'K6 seat-bound %s %s %s -> refused naming it, GOT %s' % (kind, f, (where, v), r[:2]))
    sp, se, wo = copy.deepcopy((sp0, se0, wo0)); sp.pop('clearance', None); se.pop('clearance', None)
    ok(PR.check_arrow_pair(sp, se, wo) == [], 'K6 clearance absent on both sides = shared 0.0 default')
ok(ENUM6S == 18, 'K6 seat-bound cells %d == 18' % ENUM6S)
# identity binding
sp, se, wo = pair6('static')
ok(any('does not name' in x for x in PR.check_arrow_pair(sp, se, dict(wo, name='Head | speedboat'))), 'K6 world name != spec id refused')
ok(any('does not name' in x for x in PR.check_arrow_pair(sp, dict(se, id='x'), wo)), 'K6 seat id != spec id refused')
# float32 round trip of the spec value stays bound; 1e-5 off does not
import struct as _st
f32 = _st.unpack('f', _st.pack('f', SD6))[0]
ok(PR.check_arrow_pair(sp, dict(se, shaft_d=f32), dict(wo, shaft_d=f32)) == [], 'K6 float32 round trip of shaft_d stays bound')
ok(PR.check_arrow_pair(sp, dict(se, shaft_d=SD6 * (1 + 1e-5)), wo) != [], 'K6 shaft_d 1e-5 off the spec refused')
ok(PR.check_arrow_pair(sp, dict(se, shaft_d=True), wo) != [], 'K6 bool shaft_d refused')
# unit level: set equality both ways, duplicates, empty, the live spec records derived at source
p1, p2 = pair6('static'), pair6('none', 'Head | canoe')
ok(PR.check_unit_arrows([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]]) == [], 'K6 unit two honest arrows pass')
ok(any('no world_sizing' in x for x in PR.check_unit_arrows([p1[0], p2[0]], [p1[1], p2[1]], [p1[2]])), 'K6 unit missing world record named')
ok(any('not in the spec' in x for x in PR.check_unit_arrows([p1[0]], [p1[1], p2[1]], [p1[2]])), 'K6 unit extra seat record named')
ok(any('duplicate' in x for x in PR.check_unit_arrows([p1[0], p1[0]], [p1[1]], [p1[2]])), 'K6 unit duplicate spec named')
ok(PR.check_unit_arrows([], [], []) != [], 'K6 unit empty evidence refused')
import json as _json
# live spec: kit/ is the one home since KIT-MERGE-STAGING (staging copies retired). The records are
# DERIVED from each spec entry at its source -- bound fields read from the entry, head/axis from
# plan_arrow, world dims from expected_head -- never a synthetic record renamed to the live id
# (KIT-ARROW-SEAT-RECORD-SYNC: the renamed pair6 record carried shaft_d 0.014 / length 0.5 /
# surface_z 0.086 / a static overlap against the filled spec's 0.018 / 0.852 / 0.083 / null, and
# the binding rightly refused it; the stale record was this test's fixture, not a live record).
_PROJ = os.path.dirname(HERE)
_live = _json.load(open(os.path.join(_PROJ, 'unit3-build', 'spec', 'arrows.json')))['history_axis']


def _seat_rec6(e):
    p = S.plan_arrow(e)
    return dict(id=e['id'], shaft_d=e['shaft_d'], length=e['length'], overlap=copy.deepcopy(e['overlap']),
                head_len=p['head_len'], head_base_d=p['head_base_d'], axis_z=p['axis_z'],
                surface_z=e['surface_z'], clearance=e.get('clearance', 0.0))


def _world_rec6(e):
    hl, hb = S.expected_head(e['shaft_d'], e['length'], e['overlap'], e['id'])
    return dict(name=e['id'], shaft_d=e['shaft_d'], length=e['length'], overlap=copy.deepcopy(e['overlap']),
                sizing='world', life=(1, 2), fcurves=[], dims={1: [hb, hb, hl], 2: [hb, hb, hl]})


_live_seats = [_seat_rec6(e) for e in _live]
_live_worlds = [_world_rec6(e) for e in _live]
ok(PR.check_unit_arrows(_live, _live_seats, _live_worlds) == [],
   'K6 live arrows.json history_axis records derived from the spec pass: %s'
   % PR.check_unit_arrows(_live, _live_seats, _live_worlds)[:2])
# a stale / hand-copied record is refused by name, every seat field and every world bound field
_e0 = _live[0]
_ov_alt = None if _e0['overlap'] else {'factor': 0.612, 'mode': 'shrink',
                                       'source': 'world_overlap', 'timing': 'static'}
for _f, _v, _named in (('id', _e0['id'] + ' STALE', 'no arrow_seat record'),
                       ('shaft_d', _e0['shaft_d'] * 1.05, 'shaft_d'),
                       ('length', _e0['length'] * 1.05, 'length'),
                       ('overlap', _ov_alt, 'overlap'),
                       ('head_len', _live_seats[0]['head_len'] * 1.1, 'head length'),
                       ('head_base_d', _live_seats[0]['head_base_d'] * 1.1, 'head base'),
                       ('axis_z', _live_seats[0]['axis_z'] + 0.01, 'floats'),
                       ('surface_z', _e0['surface_z'] + 0.01, 'surface_z'),
                       ('clearance', _e0.get('clearance', 0.0) + 0.01, 'clearance')):
    _ss = copy.deepcopy(_live_seats); _ss[0][_f] = copy.deepcopy(_v)
    _r = PR.check_unit_arrows(_live, _ss, _live_worlds)
    ok(_r and _named in ' '.join(_r), 'K6 live seat %s stale -> refused naming %s: %s' % (_f, _named, _r[:1]))
for _f, _v in (('shaft_d', _e0['shaft_d'] * 1.05), ('length', _e0['length'] * 1.05), ('overlap', _ov_alt)):
    _ww = copy.deepcopy(_live_worlds); _ww[0][_f] = copy.deepcopy(_v)
    _r = PR.check_unit_arrows(_live, _live_seats, _ww)
    ok(_r and _f in ' '.join(_r), 'K6 live world %s stale -> refused naming it: %s' % (_f, _r[:1]))
# an unfilled (TODO_DUMP) spec entry still fails closed by name, one problem per entry
_todo = copy.deepcopy(_live)
for _e in _todo:
    _e['shaft_d'] = 'TODO_DUMP:unit3-build/dump/dump-v6.json'
_lr = PR.check_unit_arrows(_todo, _live_seats, _live_worlds)
ok(_lr and all('TODO_DUMP' in x for x in _lr) and len(_lr) == len(_live),
   'K6 TODO skeleton arrows.json refused by name until fill: %s' % _lr[:1])
# the module checks still judge the bound pair: an honest binding with a doubled head is refused
sp, se, wo = pair6('episode')
ok(PR.check_arrow_pair(sp, dict(se, head_len=_HL6 * 0.612, head_base_d=_HB6 * 0.612, axis_z=TR6 + _HB6 * 0.612 / 2), wo) != [],
   'K6 bound episode pair with a x0.612 rest head refused (factor twice)')

# ---------------------------------------------------------------- K7 (U3-KIT-STAGING-7)
# REV-U3-KIT-STAGING-6 hole: with overlap None, world_sizing._tie_overlap returned early, so a world
# head settled at x0.5 / x0.375 / x2 passed check_arrow_pair while the seat head was standard.
# Rule: for EVERY arrow the world settled head == arrow_seat.expected_head(spec) within TOL_RATIO.
# Enumeration: overlap {none, static, episode} x world settled {x1, x0.99, x0.98 (edge), x1.03, x0.5, x2}
# x seat head {standard, off}. Expected verdict derived here from the ratio and the seat state,
# independently of head_tie_problems (pass iff seat standard and world ratio within TOL_RATIO).
def _scale_world7(wo, k):
    wo = copy.deepcopy(wo)
    wo['dims'] = {f: [x * k for x in d] for f, d in wo['dims'].items()}   # whole life, spans included
    return wo


def _seat_off7(se):
    se = dict(se)
    se['head_len'] = se['head_len'] * 0.9                 # 10% short: outside TOL_RATIO, seat stays seated
    return se


ENUM7 = 0
for kind in ('none', 'static', 'episode'):
    sp0, se0, wo0 = pair6(kind)
    for k in (1.0, 0.99, 0.98, 1.03, 0.5, 2.0):
        for seat_state in ('standard', 'off'):
            se = se0 if seat_state == 'standard' else _seat_off7(se0)
            wo = _scale_world7(wo0, k)
            r = PR.check_arrow_pair(sp0, se, wo)
            hl, hb = S.expected_head(SD6, L6, sp0['overlap'])
            got = sorted(W.settled_dims(wo))
            ratio_ok = all(abs(g / w - 1.0) <= S.TOL_RATIO for g, w in zip(got, sorted((hb, hb, hl))))
            want_pass = ratio_ok and seat_state == 'standard'
            ENUM7 += 1
            if want_pass:
                ok(r == [], 'K7 enum %s world x%g seat %s -> pass, GOT %s' % (kind, k, seat_state, r[:2]))
            else:
                named = (('world_sizing record settled head' in ' '.join(r)) if not ratio_ok else True) and \
                        (('head length' in ' '.join(r)) if seat_state == 'off' else True)
                ok(r != [] and named, 'K7 enum %s world x%g seat %s -> refused naming the head(s), GOT %s'
                   % (kind, k, seat_state, r[:3]))
ok(ENUM7 == 3 * 6 * 2, 'K7 enum cell count %d == 36' % ENUM7)
# the x0.98 edge: the pair check and the seat check agree on the same ratio (one tolerance, one meaning)
_sp, _se, _wo = pair6('none')
_seat98 = S.check_arrow(dict(_se, head_len=_HL6 * 0.98, head_base_d=_HB6 * 0.98, axis_z=TR6 + _HB6 * 0.98 / 2)) == []
_pair98 = PR.head_tie_problems(_sp, _scale_world7(_wo, 0.98)) == []
ok(_seat98 == _pair98, 'K7 x0.98 edge: seat check (%s) and world head tie (%s) agree' % (_seat98, _pair98))
# reviewer's literal probe cases Q1/Q1b/Q1c (overlap None, seat standard, world constant) refused by name
for _k in (0.5, 0.375, 2.0):
    _r = PR.check_arrow_pair(_sp, _se, _scale_world7(_wo, _k))
    ok(_r and all('settled head' in x for x in _r), 'K7 Q-case world x%g refused naming the settled head: %s' % (_k, _r[:1]))
# settled_dims: undefined evidence -> None -> refused by name (fail closed), never a pass
_r = PR.head_tie_problems(_sp, dict(_wo, dims={}))
ok(_r and 'no settled head' in _r[0], 'K7 world with no dims -> no settled head named: %s' % _r[:1])
_wv = copy.deepcopy(_wo); _wv['dims'][_wo['life'][1]] = [x * 1.1 for x in _wv['dims'][_wo['life'][1]]]
ok(W.settled_dims(_wv) is None and PR.check_arrow_pair(_sp, _se, _wv) != [], 'K7 settled dims varying outside spans -> None, pair refused')
_ws = copy.deepcopy(pair6('episode')[2]); _ws['size_spans'] = [{'kind': 'overlap', 'first': 10, 'last': 99, 'world_overlap': True}]
ok(W.settled_dims(_ws) is None, 'K7 span covering the whole life -> no settled frame -> None')
ok(W.settled_dims(pair6('episode')[2]) is not None and
   all(abs(a / b - 1) < 1e-12 for a, b in zip(sorted(W.settled_dims(pair6('episode')[2])), sorted((_HB6, _HB6, _HL6)))),
   'K7 episode settled dims = standard head (frames outside the overlap span)')
for _bad in (None, [], {'life': (1, 2)}, {'life': (3, 1), 'dims': {3: [1, 1, 1]}}, {'life': (1, 1), 'dims': {1: [0, 1, 1]}},
             {'life': (1, 1), 'dims': {1: [True, 1, 1]}}, {'life': (1, 1), 'dims': {1: [10 ** 400, 1, 1]}},
             {'life': (1, 2), 'dims': {1: [1, 1, 1]}}):
    try:
        _v = W.settled_dims(_bad)
        ok(_v is None, 'K7 settled_dims malformed %s -> None' % lab(_bad))
    except Exception as e:
        ok(False, 'K7 settled_dims malformed %s crashed: %r' % (lab(_bad), e))

# ---------------------------------------------------------------- known-bad catalogue
def chk_arrows(x):
    return S.check_arrows(x.get('arrows'), x.get('expected')) == []


def chk_leader(x):
    return L.check_leader_obj(x) == []


def chk_track(x):
    life = x.get('life')
    return L.check_leader_track(x.get('track'), tuple(life) if isinstance(life, list) else life) == []


def chk_shadows(x):
    return L.check_annotation_shadows(x.get('objects'), x.get('expected')) == []


def chk_world(x):
    return W.check_world_sizing(x) == []


def chk_pair(x):
    return PR.check_unit_arrows(x.get('spec'), x.get('seats'), x.get('worlds')) == []


CAT = []


def run_cat(name, check, base, allow_na=(), allow_surv=None):
    try:
        rep = assert_all_fail(check, base, allow_not_applicable=allow_na, allow_surviving=allow_surv)
        CAT.append((name, rep))
        N[0] += 1
    except Exception as e:
        N[0] += 1
        FAILS.append('catalogue %s: %s' % (name, str(e)[:1500]))


if __name__ == '__main__':
    import known_bad_shapes as K
    import json
    mode = sys.argv[1] if len(sys.argv) > 1 else 'all'
    small_track = {'track': RIG[:4], 'life': [LIFE[0], LIFE[0] + 3]}
    world_list = dict(WREC, life=[10, 15], fcurves=['scale'],
                      dims={f: ([0.0009, 0.5, 0.018] if f == 10 else [0.009, 0.5, 0.018] if f == 11 else
                                [0.018, 0.5, 0.018]) for f in range(10, 16)},
                      size_spans=[{'kind': 'entrance', 'first': 10, 'last': 11}],
                      scale_keys={10: [0.05, 1, 1], 11: [0.5, 1, 1], 12: [1, 1, 1]})
    # U3-KIT-STAGING-4: world base also carries a kit-grammar overlap episode (declared x0.612 shrink)
    _KW = kit_episode(0.612, (35, 35), (10, 70))
    _WD = {f: [0.018 * _KW[f], 0.5 * _KW[f], 0.018 * _KW[f]] for f in range(13, 71)}
    _WD.update({f: world_list['dims'][f] for f in (10, 11, 12)})
    world_list = dict(world_list, life=[10, 70], dims=_WD, overlap=dict(OV612), shaft_d=SDW,
                      size_spans=world_list['size_spans'] + [{'kind': 'overlap', 'first': 15, 'last': 55, 'world_overlap': True}],
                      scale_keys={**world_list['scale_keys'],
                                  **keys_of({f: _WD[f] for f in range(14, 57)}, [0.018, 0.5, 0.018])})
    world_list = headify(world_list, [0.018, 0.5, 0.018])   # U3-KIT-STAGING-5: settled = standard head of SDW
    assert W.check_world_sizing(world_list) == [], W.check_world_sizing(world_list)
    OV_BOAT = boat(0.612)
    bases = {'arrows': (chk_arrows, {'arrows': [REF_AXIS, OV_BOAT], 'expected': ['B023 RECENT', OV_BOAT['id']]}),
             'leader': (chk_leader, REC),
             'track': (chk_track, small_track),
             'shadows': (chk_shadows, {'objects': SCENE, 'expected': list(ANN)}),
             'world': (chk_world, world_list),
             'pair': (chk_pair, {'spec': [pair6('static')[0], pair6('none', 'Head | canoe')[0]],
                                 'seats': [pair6('static')[1], pair6('none', 'Head | canoe')[1]],
                                 'worlds': [pair6('static')[2], pair6('none', 'Head | canoe')[2]]})}
    only = sys.argv[2].split(',') if len(sys.argv) > 2 else None   # e.g. `probe world` / `all world`
    if only:
        bases = {k: v for k, v in bases.items() if k in only}
    if mode == 'probe':
        for nm, (c, b) in bases.items():
            rep = K.probe(c, b)
            with open(os.path.join(HERE, 'probe-%s.json' % nm), 'w') as fh:   # full report for triage
                json.dump(rep, fh, default=str)
            print(nm, json.dumps({k: (v if not isinstance(v, list) else v[:40]) for k, v in rep.items()},
                                 default=str)[:4000])
        sys.exit(0)
    from catalogue_allow import ALLOW  # triage written after probe
    for nm, (c, b) in bases.items():
        na, surv = ALLOW.get(nm, ((), None))
        run_cat(nm, c, b, na, surv)
    for nm, rep in CAT:
        print('catalogue %s: %s' % (nm, {k: (len(v) if isinstance(v, (list, dict)) else v)
                                         for k, v in rep.items()}))
    if FAILS:
        print('FAIL %d of %d' % (len(FAILS), N[0]))
        for f in FAILS:
            print('  -', f)
        sys.exit(1)
    print('ALL PASS %d checks' % N[0])
