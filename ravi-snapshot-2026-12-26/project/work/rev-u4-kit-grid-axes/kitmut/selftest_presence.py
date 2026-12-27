#!/usr/bin/env python3
"""KIT-PRESENCE-UNIFY self-test (Dec 25 2026). Plain Python, no Blender, seconds.

Proves:
 1. Lint: kit/exits.py and kit/labels.py key presence ONLY through asset_place.add_presence/key_presence:
    no keyframe_insert('hide_render'...), no hide_render/hide_viewport assignment, no hide_viewport keying.
    The pre-change copies (old keyframe_insert path) must be REFUSED by the same lint.
 2. Runtime (fake bpy objects with the F-curve API key_presence uses): entrance + exit helpers produce one
    CONSTANT hide_render curve with CONSTANT extrapolation, hidden/shown on exactly the expected frames, and a later
    event never wipes an earlier one. Known-bad: an old-style BEZIER keyframe_insert curve fails the curve check;
    a non-0/1 value is refused; a linked original is refused.
 3. Per-frame scale rule (REV-U1-SCALEHIDE): after exit_shrink / exit_return the object is never renderable at
    scale < 1e-3; the old exit_shrink (no presence key) fails it.
Usage: python3 kit/selftest_presence.py [--old-dir DIR]   (DIR holds exits.py/labels.py pre-change copies)
"""
import ast, os, sys, types, importlib.util

K = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, K)
res = []


def t(name, cond, info=''):
    res.append(bool(cond)); print(('PASS ' if cond else 'FAIL ') + name, info)


# ---------------------------------------------------------------- 1. lint
def presence_lint(src):
    """Return a list of offending (line, text) for presence keyed outside asset_place."""
    bad = []
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Call) and getattr(n.func, 'attr', '') == 'keyframe_insert':
            a0 = n.args[0] if n.args else next((k.value for k in n.keywords if k.arg == 'data_path'), None)
            if isinstance(a0, ast.Constant) and a0.value in ('hide_render', 'hide_viewport'):
                bad.append((n.lineno, 'keyframe_insert(%r)' % a0.value))
        if isinstance(n, (ast.Assign, ast.AugAssign)):
            for tg in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                if isinstance(tg, ast.Attribute) and tg.attr in ('hide_render', 'hide_viewport'):
                    bad.append((n.lineno, '.%s = ...' % tg.attr))
    return bad


for f in ('exits.py', 'labels.py'):
    b = presence_lint(open(os.path.join(K, f)).read())
    t('lint: %s keys presence only through asset_place' % f, not b, b)
old_dir = sys.argv[sys.argv.index('--old-dir') + 1] if '--old-dir' in sys.argv else os.path.join(K, 'selftest_fixtures', 'pre-presence')
for f, bak in (('exits.py', 'exits.pre-presence.py.bak'), ('labels.py', 'labels.pre-presence.py.bak')):
    p = os.path.join(old_dir, bak)
    if os.path.exists(p):
        b = presence_lint(open(p).read())
        t('lint REFUSES old %s (keyframe_insert hide_render path)' % f, len(b) >= 2, b)
    else:
        t('old copy present for known-bad lint: %s' % p, False)
t('lint refuses hide_viewport keying', presence_lint("o.keyframe_insert('hide_viewport', frame=3)") != [])

# ---------------------------------------------------------------- fake bpy (just the API key_presence uses)
class KP:
    def __init__(self):
        self.co = (0.0, 0.0); self.interpolation = 'BEZIER'
        self.handle_left_type = self.handle_right_type = 'AUTO_CLAMPED'; self.handle_left = self.handle_right = (0, 0)


class KPs(list):
    def clear(self): del self[:]
    def add(self, n): self.extend(KP() for _ in range(n))
    def insert(self, f, v):
        for k in self:
            if k.co[0] == f: k.co = (f, v); return k
        k = KP(); k.co = (f, v); self.append(k); self.sort(key=lambda k: k.co[0]); return k


class FC:
    def __init__(self, path, index=0):
        self.data_path = path; self.array_index = index; self.keyframe_points = KPs(); self.extrapolation = 'CONSTANT'
    def update(self): self.keyframe_points.sort(key=lambda k: k.co[0])
    def evaluate(self, f):
        kp = sorted(self.keyframe_points, key=lambda k: k.co[0])
        assert all(k.interpolation == 'CONSTANT' for k in kp), 'non-CONSTANT presence key'
        v = kp[0].co[1]
        for k in kp:
            if k.co[0] <= f: v = k.co[1]
        return v


class FCs(list):
    def find(self, path, index=0):
        return next((c for c in self if c.data_path == path and c.array_index == index), None)
    def new(self, path, index=0):
        c = FC(path, index); self.append(c); return c


class Action:
    def __init__(self, name): self.name = name; self.fcurves = FCs()


class AD:
    def __init__(self): self.action = None


class Obj:
    def __init__(self, name, library=None):
        self.name = name; self.library = library; self.override_library = None; self.animation_data = None
        self.scale = (1.0,) * 3; self.location = (0.0, 0.0, 0.0); self.color = [1, 1, 1, 1]; self.hide_render = False
        self._d = {}
    def animation_data_create(self): self.animation_data = AD(); return self.animation_data
    def get(self, k, d=None): return self._d.get(k, d)
    def __setitem__(self, k, v): self._d[k] = v
    def __getitem__(self, k): return self._d[k]
    def keyframe_insert(self, path, index=-1, frame=0, group=None):
        ad = self.animation_data or self.animation_data_create()
        if ad.action is None: ad.action = Action(self.name + ' Action')
        val = getattr(self, path)
        vals = list(val) if isinstance(val, (tuple, list)) else [val]
        idx = range(len(vals)) if index == -1 else [index]
        for i in idx:
            c = ad.action.fcurves.find(path, i) or ad.action.fcurves.new(path, i)
            c.keyframe_points.insert(float(frame), float(vals[i]))
        return True


fake = types.ModuleType('bpy'); fake.data = types.SimpleNamespace(actions=types.SimpleNamespace(new=lambda n: Action(n)))
sys.modules['bpy'] = fake
for m in ('asset_place', 'exits'):
    sys.modules.pop(m, None)
import asset_place as AP
AP.bpy = fake
import exits as X
import motion as M


def scale_at(o, f):
    c = o.animation_data.action.fcurves.find('scale', 0)
    kp = sorted(c.keyframe_points, key=lambda k: k.co[0]); v = kp[0].co[1]
    for a, b in zip(kp, kp[1:]):                         # linear between keys (shape-agnostic: only zero-ness matters)
        if a.co[0] <= f <= b.co[0]:
            return a.co[1] + (b.co[1] - a.co[1]) * (f - a.co[0]) / ((b.co[0] - a.co[0]) or 1)
    return kp[-1].co[1] if f > kp[-1].co[0] else kp[0].co[1]


def presence(o):
    return o.animation_data.action.fcurves.find('hide_render', 0)


def curve_ok(fc):
    return fc is not None and fc.extrapolation == 'CONSTANT' and all(k.interpolation == 'CONSTANT' for k in fc.keyframe_points)


# ---------------------------------------------------------------- 2. runtime: entrance then exit on one object
o = Obj('Card')
AP.add_presence(o, [(99, 1), (100, 0)])                    # what labels.fly_in now does for start=100
X.exit_dissolve(o, 300, frames=14)
fc = presence(o)
t('dissolve after entrance: one CONSTANT curve, CONSTANT extrapolation', curve_ok(fc))
exp = {1: 1, 99: 1, 100: 0, 200: 0, 314: 0, 315: 1, 900: 1}
got = {f: int(fc.evaluate(f)) for f in exp}
t('dissolve after entrance: hidden f1-99, shown 100-314, hidden 315+ (entrance kept)', got == exp, got)

o2 = Obj('Prop')
X.exit_shrink(o2, 200, frames=M.U1_SHRINK_FRAMES)
fc2 = presence(o2); e = 200 + M.U1_SHRINK_FRAMES
t('exit_shrink: shown before, hidden from the frame scale hits 0', curve_ok(fc2) and fc2.evaluate(1) == 0 and fc2.evaluate(e - 1) == 0 and fc2.evaluate(e) == 1, (fc2.evaluate(1), fc2.evaluate(e)))
viol = [f for f in range(1, e + 40) if scale_at(o2, f) < 1e-3 and fc2.evaluate(f) == 0]
t('exit_shrink per-frame rule: never renderable at scale < 1e-3', not viol, viol[:5])

# exit_return needs motion.arc_points/grow_profile with vectors; use a tiny stand-in Vector if mathutils is absent
try:
    from mathutils import Vector
except ImportError:
    class Vector(tuple):
        def __new__(c, v): return tuple.__new__(c, [float(x) for x in v])
        def copy(self): return Vector(self)
        def __add__(a, b): return Vector([x + y for x, y in zip(a, b)])
        def __sub__(a, b): return Vector([x - y for x, y in zip(a, b)])
        def __mul__(a, s): return Vector([x * s for x in a])
        __rmul__ = __mul__
        def lerp(a, b, t): return Vector([x + (y - x) * t for x, y in zip(a, b)])
o3 = Obj('Word'); o3.location = Vector((1.0, 0.0, 0.0))
try:
    X.exit_return(o3, 400, Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.0, 1.0)), 9.8)
    fc3 = presence(o3); e3 = 400 + M.FLIGHT_FRAMES + 1
    viol3 = [f for f in range(390, e3 + 20) if scale_at(o3, f) < 1e-3 and fc3.evaluate(f) == 0]
    t('exit_return: hidden once back in origin, never renderable at scale < 1e-3', curve_ok(fc3) and fc3.evaluate(e3) == 1 and not viol3, viol3[:5])
except Exception as ex:
    t('exit_return runtime', False, '%s: %s' % (type(ex).__name__, str(ex)[:120]))

# order independence: exit keyed before entrance must not lose the exit
o4 = Obj('Late')
X.exit_dissolve(o4, 300, frames=14); AP.add_presence(o4, [(99, 1), (100, 0)])
g4 = {f: int(presence(o4).evaluate(f)) for f in exp}
t('merge is order-independent (exit then entrance)', g4 == exp, g4)

# ---------------------------------------------------------------- known-bads
ob = Obj('OldStyle'); ob.hide_render = True; ob.keyframe_insert('hide_render', frame=99); ob.hide_render = False; ob.keyframe_insert('hide_render', frame=100)
t('known-bad: old keyframe_insert hide_render curve (BEZIER) fails the curve check', not curve_ok(presence(ob)))
AP.add_presence(ob, [(400, 1)])
t('add_presence repairs an old curve to CONSTANT, keeps its events', curve_ok(presence(ob)) and presence(ob).evaluate(50) == 1 and presence(ob).evaluate(200) == 0 and presence(ob).evaluate(401) == 1)
try:
    AP.add_presence(Obj('V'), [(10, 0.5)]); t('refuses non-0/1 presence value', False)
except AssertionError:
    t('refuses non-0/1 presence value', True)
try:
    AP.add_presence(Obj('Linked', library=object()), [(10, 1)]); t('refuses a linked original', False)
except AssertionError:
    t('refuses a linked original', True)
# U2-BUILDER-CAMERA-KEYS: duplicate/unsorted presence keys fail by name, never merge silently
for _name, _keys in [('duplicate presence frame refused', [(10, 1), (10, 0)]),
                     ('unsorted presence frames refused', [(20, 1), (10, 0)])]:
    try:
        AP.key_presence(Obj('Dup'), _keys); t(_name, False)
    except AssertionError as e:
        t(_name, 'strictly increasing' in str(e), str(e)[:100])
# old exit_shrink (no presence key) fails the per-frame scale rule
old = Obj('OldShrink'); old.scale = (1.0,) * 3; old.keyframe_insert('scale', frame=200); old.scale = (0.0,) * 3; old.keyframe_insert('scale', frame=214)
old_viol = [f for f in range(200, 260) if scale_at(old, f) < 1e-3 and not old.hide_render]
t('known-bad: old exit_shrink is renderable at scale 0 (rule catches it)', len(old_viol) > 0, old_viol[:3])

print('SELFTEST presence %s %d/%d' % ('PASS' if all(res) else 'FAIL', sum(res), len(res)))
sys.exit(0 if all(res) else 1)
