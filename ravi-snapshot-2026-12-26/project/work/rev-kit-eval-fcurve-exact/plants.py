"""REV-KIT-EVAL-FCURVE-EXACT own plants. Run from PROJ:
python3 work/rev-kit-eval-fcurve-exact/plants.py"""
import json, math, os, sys
sys.path.insert(0, 'kit')
import numpy as np
import sparse_keys as S

f32 = S.f32
fails = []
def ck(name, cond, got=''):
    print(('PASS' if cond else 'FAIL'), name, ' got', repr(got))
    if not cond:
        fails.append(name)

def K(x, y, ipo='BEZIER'):
    return dict(co=[x, y], hl=[x - 1.0, y], hr=[x + 1.0, y], ipo=ipo, h1='FREE', h2='FREE')

ks = [K(0.0, 0.0), K(10.0, 1.0), K(20.0, 2.0)]
# window boundary: threshold is f32(0.0001); f is cast f32 first (Blender float evaltime)
ck('boundary f=10+f32(0.0001) exact (<=)', S.eval_fcurve(ks, 10.0 + f32(0.0001)) == 1.0,
   S.eval_fcurve(ks, 10.0 + f32(0.0001)))
# slope keys so interpolated y differs from key y in float32 (flat handles round to 1.0)
kslope=[dict(co=[0.0,0.0],hl=[-3.0,0.0],hr=[10/3,1/3],ipo='BEZIER',h1='FREE',h2='FREE'),dict(co=[10.0,1.0],hl=[10-10/3,2/3],hr=[10+10/3,4/3],ipo='BEZIER',h1='FREE',h2='FREE'),dict(co=[20.0,2.0],hl=[20-10/3,5/3],hr=[23.0,2.0],ipo='BEZIER',h1='FREE',h2='FREE')]
ck('boundary f=10+0.00011 interpolated', S.eval_fcurve(kslope, 10.00011) != 1.0, S.eval_fcurve(kslope, 10.00011))
ck('boundary f=10-0.00011 interpolated', S.eval_fcurve(ks, 9.99989) != 1.0, S.eval_fcurve(ks, 9.99989))
# exact on CONSTANT and LINEAR segments returns the key, both sides
kc = [K(0.0, 0.0, 'CONSTANT'), K(10.0, 1.0, 'CONSTANT'), K(20.0, 2.0, 'CONSTANT')]
ck('CONSTANT exact just before key -> following value', S.eval_fcurve(kc, 9.99995) == 1.0, S.eval_fcurve(kc, 9.99995))
ck('CONSTANT just outside window before key -> held', S.eval_fcurve(kc, 9.9998) == 0.0, S.eval_fcurve(kc, 9.9998))
kl = [K(0.0, 0.0, 'LINEAR'), K(10.0, 1.0, 'LINEAR'), K(20.0, 2.0, 'LINEAR')]
ck('LINEAR exact window -> key value', S.eval_fcurve(kl, 10.00009) == 1.0, S.eval_fcurve(kl, 10.00009))
ck('LINEAR mid-segment', abs(S.eval_fcurve(kl, 5.0) - 0.5) < 1e-7, S.eval_fcurve(kl, 5.0))
# two keys inside one window: Blender binary-search order decides (first/last checked first)
k2 = [K(0.0, 0.0), K(10.0, 1.0), K(10.00015, 5.0), K(20.0, 2.0)]
v = S.eval_fcurve(k2, 10.00007)
ck('two keys in window -> one of them, finite', v in (1.0, 5.0), v)
idx, exact = S._binarysearch_bezt_index_ex([0.0, 10.0, f32(10.00015), 20.0], f32(10.00007), f32(0.0001))
ck('binarysearch first mid in window wins idx1 (Blender order)', exact and idx == 1, (idx, exact))
# duplicate x
kd = [K(0.0, 0.0), K(10.0, 1.0), K(10.0, 3.0), K(20.0, 2.0)]
ck('duplicate x at f=10 finite, a key value', S.eval_fcurve(kd, 10.0) in (1.0, 3.0), S.eval_fcurve(kd, 10.0))
ck('duplicate x segment after finite', math.isfinite(S.eval_fcurve(kd, 15.0)), S.eval_fcurve(kd, 15.0))
# hostile types
ck('bool f -> NaN', math.isnan(S.eval_fcurve(ks, True)))
ck('string f -> NaN', math.isnan(S.eval_fcurve(ks, '10')))
ck('np.bool_ f -> NaN', math.isnan(S.eval_fcurve(ks, np.bool_(True))))
ck('np.float32 f accepted', S.eval_fcurve(ks, np.float32(10.0)) == 1.0)
ck('np.int64 coord accepted', S.eval_fcurve([K(np.int64(0), 0.0), K(np.int64(10), 1.0)], 10.0) == 1.0)
ck('bool coord -> NaN', math.isnan(S.eval_fcurve([K(0.0, 0.0), dict(K(10.0, 1.0), co=[True, 1.0])], 5.0)))
ck('string coord -> NaN', math.isnan(S.eval_fcurve([K(0.0, 0.0), dict(K(10.0, 1.0), co=['10', 1.0])], 5.0)))
ck('missing ipo -> NaN', math.isnan(S.eval_fcurve([dict(co=[0.0, 0.0]), dict(co=[10.0, 1.0])], 5.0)))
ck('huge coord overflow f32 -> NaN', math.isnan(S.eval_fcurve([K(0.0, 0.0), K(1e300, 1.0)], 5.0)))
ck('empty keys -> 0.0', S.eval_fcurve([], 5.0) == 0.0)
ck('single key holds', S.eval_fcurve([K(10.0, 3.0)], 0.0) == 3.0 and S.eval_fcurve([K(10.0, 3.0)], 99.0) == 3.0)
# unsorted: some shapes NaN, some evaluate a segment (Blender undefined; claim wording check)
ku = [K(0.0, 0.0), K(20.0, 2.0), K(10.0, 1.0), K(30.0, 3.0)]
print('INFO unsorted f=15 ->', S.eval_fcurve(ku, 15.0), ' f=25 ->', S.eval_fcurve(ku, 25.0))
# unknown ipo spelling falls into bezier path (pre-existing; validate_keys owns enum?)
print('INFO unknown ipo FOO f=5 ->', S.eval_fcurve([K(0.0, 0.0, 'FOO'), K(10.0, 1.0, 'FOO')], 5.0))
# composition dense max near remap keys (builder claim 1.66e-04 at d=0.0001)
remap = json.load(open('unit2-build/spec/camera.json'))['rig']['aim_remap_keys']
import rigs as _rigs
scaled = _rigs.scale_remap_keys(remap)
worst, wd = 0.0, None
for k in remap:
    for s in (-1, 1):
        for i in range(2001):
            d = k['co'][0] + s * i * 1e-7
            if 0.0 <= d <= 1.0:
                e = abs(S.eval_fcurve(scaled, 100 * d, 'CONSTANT') - S.eval_fcurve(remap, d, 'CONSTANT'))
                if e > worst:
                    worst, wd = e, d
print('INFO composition dense worst %.3e at d=%r' % (worst, wd))
ck('composition dense worst < 2e-4 bound', worst < 2e-4, worst)
ck('composition dense worst > old 2e-6 (bound change real)', worst > 2e-6, worst)
print('FAILURES', len(fails), fails if fails else '')
sys.exit(1 if fails else 0)
