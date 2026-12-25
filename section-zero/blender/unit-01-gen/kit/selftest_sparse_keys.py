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

print('SELFTEST SPARSE_KEYS', 'PASS' if not fails else 'FAIL %s' % fails)
sys.exit(1 if fails else 0)
