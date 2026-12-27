"""Self-test for kit/sparse_keys.py (pure Python, no Blender). Run: python3 kit/selftest_sparse_keys.py"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sparse_keys as S
import motion as M

fails = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + detail if detail else ''))
    if not ok: fails.append(name)

class V:  # minimal vector for kit.motion (lerp, +, * scalar)
    def __init__(s, *a): s.a = list(a)
    def lerp(s, o, t): return V(*[x + (y - x) * t for x, y in zip(s.a, o.a)])
    def __add__(s, o): return V(*[x + y for x, y in zip(s.a, o.a)])
    def __mul__(s, k): return V(*[x * k for x in s.a])

f32 = S.f32
# 1. emulator: a cubic polynomial written as one Bezier segment is reproduced at every frame and sub-frame
p = lambda x: 0.3 + 0.02 * x - 0.004 * x * x + 0.0001 * x ** 3
dp = lambda x: 0.02 - 0.008 * x + 0.0003 * x * x
a, b = 100.0, 124.0; h = b - a
ks = [S.key(a, p(0), hl=(a - h / 3, p(0) - dp(0) * h / 3), hr=(a + h / 3, p(0) + dp(0) * h / 3)),
      S.key(b, p(h), hl=(b - h / 3, p(h) - dp(h) * h / 3), hr=(b + h / 3, p(h) + dp(h) * h / 3))]
e = max(abs(S.eval_fcurve(ks, a + i / 4) - p(i / 4)) for i in range(int(h * 4) + 1))
check('cubic polynomial exact through one Bezier segment (quarter frames)', e < 2e-6, 'max err %.2e' % e)

# 2. Unit 1 grammar sample (WORDS geometry): flight + three rebounds, fitted with auto breaks
L, T, g, gb = 79, 16, 0.0575, 0.03
O, B = V(-2.33, 0.98, 0.40), V(-2.65, -1.28, 0.002)
pts = M.arc_points(O, B, T, V(0, 0, 1), g)
hb = M.bounce_heights(gb)
frames = list(range(L, L + T + 20))
z = [f32(q.a[2]) for q in pts] + [f32(B.a[2] + x) for x in hb[1:]]
x = [f32(q.a[0]) for q in pts] + [f32(B.a[0])] * 19
keys, rep = S.fit_keys(frames, z, tol=2e-6)
check('auto breaks = launch + contacts', rep['breaks'] == [79.0, 95.0, 104.0, 110.0, 114.0], str(rep['breaks']))
err, wf = S.max_error(keys, frames + list(range(60, 79)) + list(range(115, 140)), z + [z[0]] * 19 + [z[-1]] * 25)
check('z: 5 keys reproduce 36 baked frames + holds', len(keys) == 5 and err <= S.TOL_LOC, 'keys %d err %.2e @%s' % (len(keys), err, wf))
kx, rx = S.fit_keys(frames, x, tol=2e-6, trim_constant_tail=True)
ex, _ = S.max_error(kx, frames + list(range(115, 200)), x + [x[-1]] * 85)
check('x: 2 keys, LINEAR (constant tail trimmed, extrapolation holds)', len(kx) == 2 and kx[0]['ipo'] == 'LINEAR' and ex <= S.TOL_LOC, 'keys %d err %.2e' % (len(kx), ex))

# 3. analytic writers equal kit.motion every frame
za = S.arc_keys_1d(L, T, O.a[2], B.a[2], g, M.U1_HOPS, gb)
ea, wa = S.max_error(za, frames, z)
check('arc_keys_1d(z, hops) == motion.arc_points + bounce_heights', len(za) == 5 and ea <= S.TOL_LOC, 'err %.2e @%s' % (ea, wa))
xa = S.arc_keys_1d(L, T, O.a[0], B.a[0], 0.0)
ea2, _ = S.max_error(xa, frames, x)
check('arc_keys_1d(x) linear', ea2 <= S.TOL_LOC, 'err %.2e' % ea2)
G = M.grow_profile(T, 8)
gk = S.grow_keys(L, 8)
gref = [1e-4] + [f32(v) for v in G]
eg, wg = S.max_error(gk, list(range(L - 1, L + T + 1)), gref)
check('grow_keys == motion.grow_profile (dot -> 1.0 at apex)', eg <= S.TOL_SCALE, 'err %.2e @%s' % (eg, wg))

# 4. negative controls: the check must catch a wrong curve
bad = [dict(k) for k in keys]
bad[0] = dict(bad[0]); bad[0]['hr'] = [bad[0]['co'][0] + 16 / 3, bad[0]['co'][1]]   # flat (auto-clamped-like) launch
eb, _ = S.max_error(bad, frames, z)
check('negative control: flat launch handle is caught', eb > 1e-2, 'err %.3f' % eb)
try:
    S.fit_keys(frames, z, breaks=[79, 114], tol=2e-6); caught = False
except ValueError:
    caught = True
check('negative control: one segment across contacts refused', caught)

# 5. splice keeps keys outside the range untouched
old = [S.key(f, 0.0) for f in (10, 50, 60, 70, 200)]
sp = S.splice(old, [S.key(50, 1.0), S.key(70, 2.0)], 50, 70)
check('splice', [k['co'][0] for k in sp] == [10.0, 50.0, 70.0, 200.0])

# 6. Keys closer than 0.01 cannot land in Blender at all (U2-BUILDER-CAMERA-KEYS-3, GEN
# 09:34 EST Dec 25 2026): insert replaces within BEZT_BINARYSEARCH_THRESH=0.01 AND
# fcurve.update() deduplicates within it (Blender 4.0+, last value wins, first time retained,
# integer preferred), so allocate+assign still landed 16 of Unit 2's 18 aim remap keys and
# the readback paired x=0.9973... with landed 1.0. The fake below models float32 co/handle
# storage, insert replace, and update() dedup; the raw 0..1 remap must be REFUSED by name and
# the percent-scaled remap rigs actually writes must land 18/18 exact in float32.
import json
class _KP:
    def __init__(s):
        s._co = (0.0, 0.0); s.interpolation = 'BEZIER'
        s._hl = s._hr = (0.0, 0.0)
        s.handle_left_type = s.handle_right_type = 'FREE'
        s.easing = 'AUTO'; s.back = 1.70158; s.amplitude = 0.8; s.period = 4.1
        s.type = 'KEYFRAME'
    @property
    def co(s): return s._co
    @co.setter
    def co(s, v): s._co = (f32(v[0]), f32(v[1]))   # BezTriple vec is float[2]
    @property
    def handle_left(s): return s._hl
    @handle_left.setter
    def handle_left(s, v): s._hl = (f32(v[0]), f32(v[1]))
    @property
    def handle_right(s): return s._hr
    @handle_right.setter
    def handle_right(s, v): s._hr = (f32(v[0]), f32(v[1]))
class _KPs(list):
    def clear(s): del s[:]
    def add(s, n): s.extend(_KP() for _ in range(n))
    def insert(s, x, y, options=None):   # Blender: within 0.01 replaces y, never adds
        for k in s:
            if abs(k.co[0] - x) < S.INSERT_THRESH:
                k.co = (k.co[0], y); return k
        k = _KP(); k.co = (x, y); s.append(k); s.sort(key=lambda k: k.co[0]); return k
    def remove(s, k): list.remove(s, k)
class _FC:
    def __init__(s): s.keyframe_points = _KPs(); s.extrapolation = 'CONSTANT'
    def update(s):   # Blender 4.0+: sort + deduplicate within 0.01 + handles recalc
        s.keyframe_points.sort(key=lambda k: k.co[0])
        kept = []
        for k in s.keyframe_points:
            if kept and k.co[0] - kept[-1].co[0] <= S.INSERT_THRESH:
                prev = kept[-1]
                prev.co = k.co if float(k.co[0]).is_integer() else (prev.co[0], k.co[1])
                prev.handle_left, prev.handle_right = k.handle_left, k.handle_right
                prev.interpolation = k.interpolation
            else:
                kept.append(k)
        s.keyframe_points[:] = kept

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
remap = json.load(open(os.path.join(root, 'unit2-build', 'spec', 'camera.json')))['rig']['aim_remap_keys']
import rigs as _rigs
scaled = _rigs.scale_remap_keys(remap)
fc = _FC(); S.write_fcurve(fc, scaled, -1e9, 1e9)
landed = [k.co[0] for k in fc.keyframe_points]
check('write_fcurve: percent-scaled aim remap 18 keys all land (min gap %.4f > 0.01)'
      % min(b - a for a, b in zip(landed, landed[1:])),
      landed == [f32(k['co'][0]) for k in scaled], '%d landed' % len(landed))
check('write_fcurve: scaled remap co/handles exact in float32',
      all(k.co == (f32(r['co'][0]), f32(r['co'][1]))
          and k.handle_left == (f32(r['hl'][0]), f32(r['hl'][1]))
          and k.handle_right == (f32(r['hr'][0]), f32(r['hr'][1]))
          for k, r in zip(fc.keyframe_points, scaled)))
# Blender's exact-match window is absolute in curve units (0.0001), so the
# percent-scaled curve snaps within 1e-6 of a 0..1 key while the 0..1 eval
# snaps within 0.0001: composition holds only up to that snap (dense max
# 1.66e-04 at d=0.0001, measured KIT-EVAL-FCURVE-EXACT), not affine-exact.
check('scaled remap == 0..1 remap composed up to exact-window snap (sampled)',
      max(abs(S.eval_fcurve(scaled, 100 * d, 'CONSTANT') - S.eval_fcurve(remap, d, 'CONSTANT'))
          for d in [i / 997 for i in range(998)]) < 2e-4)
check('identity remap percent -> factor exact',
      all(abs(S.eval_fcurve(_rigs.identity_remap_keys(), x, 'CONSTANT') - x / 100) < 1e-7
          for x in (0.0, 37.5, 100.0)))
# eval exact-match mirrors Blender fcurve.cc (KIT-EVAL-FCURVE-EXACT): float32
# key coords, exact window 0.0001, findzero failure 0.0, never NaN there.
_bad = [dict(co=[7.999320469161732, 0.9276559915311258], hl=[7.998979794497331, 0.9276559915311258],
             hr=[7.999698996566622, 0.09984123124064892], ipo='BEZIER', h1='FREE', h2='FREE'),
        dict(co=[8.0004560513764, -1.5557882893403048], hl=[8.00007752397151, -0.7279735290498279],
             hr=[8.000834578781289, -1.4275862994140043], ipo='BEZIER', h1='FREE', h2='FREE'),
        dict(co=[8.001591633591067, -1.1711823195614035], hl=[8.001213106186178, -1.299384309487704],
             hr=[8.001932308255467, -1.1711823195614035], ipo='BEZIER', h1='FREE', h2='FREE')]
check('eval at float64 key x = key value (was NaN)',
      S.eval_fcurve(_bad, 8.0004560513764) == f32(-1.5557882893403048),
      'got %r' % S.eval_fcurve(_bad, 8.0004560513764))
_ks = [dict(co=[0.0, 0.0], hl=[-3.0, 0.0], hr=[10.0 / 3, 1.0 / 3], ipo='BEZIER', h1='FREE', h2='FREE'),
       dict(co=[10.0, 1.0], hl=[10.0 - 10.0 / 3, 2.0 / 3], hr=[10.0 + 10.0 / 3, 4.0 / 3],
            ipo='BEZIER', h1='FREE', h2='FREE'),
       dict(co=[20.0, 2.0], hl=[20.0 - 10.0 / 3, 5.0 / 3], hr=[23.0, 2.0], ipo='BEZIER', h1='FREE', h2='FREE')]
check('eval exact window 0.0001 inside -> key value',
      all(S.eval_fcurve(_ks, f) == 1.0 for f in (10.0, 10.00009, 9.99991)))
check('eval exact window 0.0001 outside -> interpolated',
      all(S.eval_fcurve(_ks, f) != 1.0 for f in (10.00011, 9.99989)))
_real_fz = S._findzero; S._findzero = lambda *a: []
try:
    _fz = S.eval_fcurve(_ks, 5.0)
finally:
    S._findzero = _real_fz
check('eval findzero failure -> 0.0 (Blender cvalue), not NaN', _fz == 0.0)
check('eval non-finite f/coords fail closed NaN',
      all(math.isnan(S.eval_fcurve(_ks, f)) for f in (float('nan'), float('inf'))))
# kept keys outside [lo, hi] survive untouched; in-range keys are replaced
fc = _FC(); S.write_fcurve(fc, [S.key(10, 1.0), S.key(50, 2.0), S.key(90, 3.0)], -1e9, 1e9)
S.write_fcurve(fc, [S.key(50.02, 5.0), S.key(50.04, 6.0)], 40, 60)
check('write_fcurve: kept outside range + new keys land',
      [k.co for k in fc.keyframe_points] == [(10.0, 1.0), (f32(50.02), 5.0), (f32(50.04), 6.0), (90.0, 3.0)],
      str([k.co for k in fc.keyframe_points]))
# known-bads fail by name, never merge/reorder/drop silently
def _refused(name, fn, needle):
    try:
        fn(); check(name, False, 'not refused')
    except AssertionError as e:
        check(name, needle in str(e), str(e)[:120])
_refused('write_fcurve duplicate x refused', lambda: S.write_fcurve(_FC(), [S.key(1, 0), S.key(1, 1)], -9, 9),
         'strictly increasing')
_refused('write_fcurve unsorted x refused', lambda: S.write_fcurve(_FC(), [S.key(2, 0), S.key(1, 1)], -9, 9),
         'strictly increasing')
_refused('write_fcurve empty refused', lambda: S.write_fcurve(_FC(), [], -9, 9), 'empty key set')
_refused('write_fcurve non-finite refused',
         lambda: S.write_fcurve(_FC(), [dict(S.key(1, 0), co=[float('nan'), 0.0])], -9, 9), 'finite')
_refused('write_fcurve missing handle field refused',
         lambda: S.write_fcurve(_FC(), [{k: v for k, v in S.key(1, 0).items() if k != 'hl'}], -9, 9), 'hl')
_fc = _FC(); S.write_fcurve(_fc, [S.key(10, 1.0)], -1e9, 1e9)
_refused('write_fcurve new key colliding with kept key refused',
         lambda: S.write_fcurve(_fc, [S.key(10, 2.0)], 40, 60), 'strictly increasing')
_refused('validate_key_xs duplicate refused', lambda: S.validate_key_xs([1, 1], 'probe'), 'probe')
_refused('raw 0..1 aim remap refused by name (GEN 09:34 known-bad)',
         lambda: S.write_fcurve(_FC(), remap, -1e9, 1e9), 'gap <= 0.01')
_refused('write_fcurve close pair 50.005/50.009 refused',
         lambda: S.write_fcurve(_FC(), [S.key(50.005, 5.0), S.key(50.009, 6.0)], -9, 9),
         'gap <= 0.01')
_refused('validate_key_xs gap exactly 0.01 refused',
         lambda: S.validate_key_xs([0.0, 0.01], 'probe'), 'gap <= 0.01')
_refused('validate_key_xs float32-colliding xs refused (gap > 0.01, ulp bigger)',
         lambda: S.validate_key_xs([1e9, 1e9 + 0.02], 'probe'), 'float32')

# 7. value validation + remaining insert writer (U2-BUILDER-CAMERA-KEYS-2, REV shortcut Dec 25
# 2026): validate_keys checked presence/shape only, so ipo/h1/easing='FOO', back=nan, period=inf
# passed plain Python and would raise on Blender enum assignment mid-session; ink_dash reveal
# keys still went through keyframe_insert, collapsing a pair < 0.01 apart. One known-bad per
# guard below, each refused by name+field; every Blender vocab value is accepted (positive).
for _f, _vocab in (('ipo', S.INTERPOLATIONS), ('h1', S.HANDLE_TYPES), ('h2', S.HANDLE_TYPES),
                   ('easing', S.EASINGS), ('type', S.KEYFRAME_TYPES)):
    check('validate_keys accepts every Blender %s value' % _f,
          all(S.validate_keys([dict(S.key(1, 0), **{_f: v})], 'probe') for v in _vocab))
    _refused('validate_keys %s=FOO refused by name' % _f,
             lambda _f=_f: S.validate_keys([S.key(1, 0), dict(S.key(2, 0), **{_f: 'FOO'})], 'probe'),
             _f)
for _f, _bad in (('back', float('nan')), ('amplitude', float('inf')), ('period', float('inf')),
                 ('back', True), ('period', 'FOO')):
    _refused('validate_keys %s=%r refused by name' % (_f, _bad),
             lambda _f=_f, _bad=_bad: S.validate_keys([dict(S.key(1, 0), **{_f: _bad})], 'probe'),
             _f)
check('validate_keys optional easing/back/amplitude/period/type None = absent',
      bool(S.validate_keys([dict(S.key(1, 0), easing=None, back=None, amplitude=None,
                                 period=None, type=None)], 'probe')))
_refused('validate_key_xs dict container refused', lambda: S.validate_key_xs({1: 0, 2: 0}, 'probe'),
         'not a sequence')
_refused('validate_key_xs string container refused', lambda: S.validate_key_xs('12', 'probe'),
         'not a sequence')
_refused('validate_keys dict container refused', lambda: S.validate_keys({1: S.key(1, 0)}, 'probe'),
         'not a sequence')
# kept keys keep their keyframe point type through a rewrite (BREAKDOWN was lost)
_fc = _FC(); S.write_fcurve(_fc, [S.key(10, 1.0), S.key(50, 2.0)], -1e9, 1e9)
_fc.keyframe_points[0].type = 'BREAKDOWN'
S.write_fcurve(_fc, [S.key(50, 3.0)], 40, 60)
check('write_fcurve kept key type preserved (BREAKDOWN)',
      [(k.co, k.type) for k in _fc.keyframe_points] == [((10.0, 1.0), 'BREAKDOWN'),
                                                        ((50.0, 3.0), 'KEYFRAME')],
      str([(k.co, k.type) for k in _fc.keyframe_points]))
# ink_dash reveal: a pair > INSERT_THRESH apart lands exact; a close pair is refused by name
# (its fc.update() would deduplicate it in Blender -- the old fake-only proof claimed it landed)
import ink_dash as _ink
class _RevealFCs:
    def __init__(s): s._fc = []
    def find(s, path, index=0):
        return next((c for c in s._fc if c.data_path == path), None)
    def new(s, path, index=0):
        c = _FC(); c.data_path = path; s._fc.append(c); return c
class _RevealOb:
    def __init__(s): s.name = 'Stroke'; s.animation_data = None
    def animation_data_create(s):
        import types as _t
        s.animation_data = _t.SimpleNamespace(action=None); return s.animation_data
_ob = _RevealOb()
_fc = _ink._write_reveal_keys(_ob, 'modifiers["Ink dash"]["Socket_5"]',
                              [(100, 0.0), (100.02, 1.0)], 'Stroke',
                              lambda n: type('A', (), {'name': n, 'fcurves': _RevealFCs()})())
check('ink_dash reveal pair 100/100.02 lands both keys exact LINEAR',
      [k.co for k in _fc.keyframe_points] == [(100.0, 0.0), (f32(100.02), 1.0)]
      and all(k.interpolation == 'LINEAR' for k in _fc.keyframe_points)
      and _fc.extrapolation == 'CONSTANT', str([k.co for k in _fc.keyframe_points]))
_refused('ink_dash close reveal pair 100/100.005 refused by name',
         lambda: _ink._write_reveal_keys(_RevealOb(), 'p', [(100, 0.0), (100.005, 1.0)],
                                         'Stroke', lambda n: None), 'gap <= 0.01')
_refused('ink_dash reveal non-finite value refused by name',
         lambda: _ink._write_reveal_keys(_RevealOb(), 'p', [(1, float('nan'))], 'Stroke',
                                         lambda n: None), 'finite')
_refused('ink_dash reveal duplicate frame refused by name',
         lambda: _ink._write_reveal_keys(_RevealOb(), 'p', [(1, 0.0), (1, 1.0)], 'Stroke',
                                         lambda n: None), 'strictly increasing')
check('ink_dash has no keyframe_insert call left',
      '.keyframe_insert(' not in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                  'ink_dash.py')).read())

# 8. Enumeration (U2-BUILDER-CAMERA-KEYS-3 class): EVERY key set the builder writes from the
# Unit 1 + Unit 2 specs -- key-dict lists (co len 2; rail Bezier points co len 3 are spatial,
# not keys), list-format keys (dictionary driver/control/authored, pencil), hide transition
# frames, fade event frames -- must pass validate_key_xs as the builder writes it (aim remap
# percent-scaled by rigs). A set that would merge in Blender fails here by name, pre-session.
import glob as _glob
_enum = []
for _p in sorted(_glob.glob(os.path.join(root, 'unit*-build', 'spec', '*.json'))):
    _d = json.load(open(_p))
    def _walk(o, path='', _p=_p):
        if isinstance(o, list) and o and all(isinstance(k, dict) and 'co' in k
                                            and len(k['co']) == 2 for k in o):
            _xs = [k['co'][0] * 100 if path.endswith('aim_remap_keys') else k['co'][0]
                   for k in o]
            _enum.append(('%s%s' % (os.path.basename(os.path.dirname(_p)), path), _xs))
            return
        if isinstance(o, list) and o and all(isinstance(k, list) and len(k) >= 7 and all(
                isinstance(c, (int, float)) for c in k[:7]) for k in o):
            _enum.append(('%s%s' % (os.path.basename(os.path.dirname(_p)), path),
                          [k[0] for k in o]))
            return
        if isinstance(o, dict):
            for _k, _v in o.items():
                _walk(_v, path + '/' + _k, _p)
        elif isinstance(o, list):
            for _i, _v in enumerate(o):
                _walk(_v, '%s[%d]' % (path, _i), _p)
    _walk(_d)
for _unit in ('unit1-build', 'unit2-build'):
    for _f in _glob.glob(os.path.join(root, _unit, 'spec', '*hide-render.json')):
        _d = json.load(open(_f))
        for _name, _o in (_d.get('objects') or {}).items():
            _runs = _o.get('runs') or []
            if _runs:
                _enum.append(('%s hide %s' % (_unit, _name),
                              sorted({x for r in _runs for x in (r[0] - 1, r[0], r[1], r[1] + 1)})))
    _f = os.path.join(root, _unit, 'spec', 'fades.json')
    if os.path.exists(_f):
        for _g in json.load(open(_f)).get('groups') or []:
            for _e in _g.get('events') or []:
                _enum.append(('%s fade %s' % (_unit, _g.get('name')), [_e[0], _e[1]]))
_bad = []
for _name, _xs in _enum:
    try:
        S.validate_key_xs(_xs, _name)
    except AssertionError as _e:
        _bad.append(str(_e)[:140])
check('enumeration: %d spec key sets / %d keys all survive Blender storage (gap > 0.01, '
      'float32 distinct)' % (len(_enum), sum(len(x) for _, x in _enum)),
      not _bad, '; '.join(_bad[:4]))

print('SELFTEST SPARSE_KEYS', 'PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
