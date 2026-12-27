"""KIT-EVAL-FCURVE-EXACT probe: eval_fcurve exact-match + findzero-failure
must mirror Blender fcurve evaluation (float32 key coords, exact window
0.0001 via binarysearch_bezt_index_ex/IS_EQT <=, eps 1e-8 on the following
key, findzero failure leaves cvalue at its initial 0.0f, never NaN).
Run from project root: python3 work/kit-eval-fcurve-exact/probe.py
Exit 0 = all pass."""
import math, sys
sys.path.insert(0, 'kit')
import sparse_keys as S

fails = []
def check(name, ok, detail=''):
    print(('PASS ' if ok else 'FAIL ') + name + ('  ' + detail if detail else ''))
    if not ok:
        fails.append(name)

def K(x, y, hl, hr, ipo='BEZIER'):
    return dict(co=[x, y], hl=hl, hr=hr, ipo=ipo, h1='FREE', h2='FREE')

# 1. Known-bad (reproduced 2026-12-26): float64 key x from spec JSON,
#    sampled exactly at that key x -> NaN today (f32(f) vs unrounded key x,
#    1e-8 window missed, cubic root below SMALL). Blender stores the key
#    float32 and exact-matches within 0.0001 -> the key value.
bad = [K(7.999320469161732, 0.9276559915311258,
         [7.998979794497331, 0.9276559915311258], [7.999698996566622, 0.09984123124064892]),
       K(8.0004560513764, -1.5557882893403048,
         [8.00007752397151, -0.7279735290498279], [8.000834578781289, -1.4275862994140043]),
       K(8.001591633591067, -1.1711823195614035,
         [8.001213106186178, -1.299384309487704], [8.001932308255467, -1.1711823195614035])]
v = S.eval_fcurve(bad, 8.0004560513764)
check('known-bad: sample at float64 key x is the key value, finite',
      v == S.f32(-1.5557882893403048), 'got %r' % v)

# 2. Exact window 0.0001 (Blender evaluation threshold, not insert 0.01):
#    inside -> key value exactly; outside -> interpolated, finite.
ks = [K(0.0, 0.0, [-3.0, 0.0], [10.0 / 3, 1.0 / 3]),
      K(10.0, 1.0, [10.0 - 10.0 / 3, 2.0 / 3], [10.0 + 10.0 / 3, 4.0 / 3]),
      K(20.0, 2.0, [20.0 - 10.0 / 3, 5.0 / 3], [23.0, 2.0])]
for f in (10.0, 10.00009, 9.99991):
    v = S.eval_fcurve(ks, f)
    check('exact window inside f=%r -> key value' % f, v == 1.0, 'got %r' % v)
for f in (10.00011, 9.99989):
    v = S.eval_fcurve(ks, f)
    check('exact window outside f=%r -> interpolated' % f,
          math.isfinite(v) and v != 1.0 and abs(v - 1.0) < 1e-4, 'got %r' % v)
# exact match wins regardless of interpolation mode (Blender exact branch)
kc = [K(0.0, 0.0, [0, 0], [0, 0], 'CONSTANT'), K(10.0, 1.0, [0, 0], [0, 0], 'CONSTANT'),
      K(20.0, 2.0, [0, 0], [0, 0], 'CONSTANT')]
check('exact window CONSTANT f=9.99995 -> following key value',
      S.eval_fcurve(kc, 9.99995) == 1.0, 'got %r' % S.eval_fcurve(kc, 9.99995))
check('CONSTANT mid-segment still holds prev value',
      S.eval_fcurve(kc, 5.0) == 0.0)

# 3. Key coords evaluated as float32 (Blender BezTriple vec is float[2]):
#    y returned is f32(y), handles f32.
ky = [K(0.0, 0.1, [-1, 0.1], [1.0 / 3, 0.1]), K(1.0, 0.3, [2.0 / 3, 0.3], [2, 0.3])]
check('endpoint value is float32', S.eval_fcurve(ky, 1.0) == S.f32(0.3),
      'got %r' % S.eval_fcurve(ky, 1.0))

# 4. Findzero failure -> 0.0 (Blender cvalue initial), never NaN.
#    Branch test: solver failure is numerical/defensive (500k random
#    in-segment shapes found none), so force it.
real = S._findzero
S._findzero = lambda *a: []
try:
    v = S.eval_fcurve(ks, 5.0)
finally:
    S._findzero = real
check('findzero failure -> 0.0 not NaN', v == 0.0, 'got %r' % v)

# 5. Fail-closed only where Blender is undefined: non-finite f / coords.
for name, keys, f in [('f=nan', ks, float('nan')), ('f=inf', ks, float('inf')),
                      ('key x=nan', [K(float('nan'), 0.0, [0, 0], [0, 0]), ks[1]], 5.0),
                      ('key y=inf', [ks[0], K(10.0, float('inf'), [0, 0], [0, 0])], 5.0),
                      ('handle nan', [K(0.0, 0.0, [0, 0], [float('nan'), 0.0]), ks[1]], 5.0)]:
    v = S.eval_fcurve(keys, f)
    check('fail-closed %s -> NaN' % name, isinstance(v, float) and math.isnan(v), 'got %r' % v)

# 6. Known-good unchanged: cubic through one segment, linear, extrapolation.
check('mid-segment bezier finite + monotone sample',
      all(S.eval_fcurve(ks, f) < S.eval_fcurve(ks, f + 1.0) for f in range(0, 19)))
check('empty keys -> 0.0', S.eval_fcurve([], 3.0) == 0.0)
check('before first / after last CONSTANT hold',
      S.eval_fcurve(ks, -5.0) == 0.0 and S.eval_fcurve(ks, 25.0) == 2.0)

print('FAILURES %d' % len(fails) if fails else 'ALL PASS')
sys.exit(1 if fails else 0)
