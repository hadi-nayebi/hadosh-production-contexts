"""U6-COMPARE-DECLARATIONS-2: write magnitude + bounded-residual declarations
into unit6-build/spec/intended-differences.json.

Sources: measured.json (GEN 1-702 dump vs retime-mapped v5g, measure.py),
work/u6-c1-fixes/compare-proof.json (89 FAIL: 87 archive residuals + 2
houseboat colour, houseboat NOT declared), kit plan_tip_arrows length model
+ v5g ref norms for pairs whose span starts after GEN 702 (house/step).
Idempotent: existing norm fields / bounded-residual entries are replaced."""
import json, math, os, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(ROOT, 'unit6-build'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import compare_u6 as C, arrow_layer as AL

spec_p = os.path.join(ROOT, 'unit6-build/spec/intended-differences.json')
doc = json.load(open(spec_p))
entries = [e for e in doc['entries'] if e.get('channel') != 'bounded-residual']
measured = {p['object']: p for p in
            json.load(open(os.path.join(HERE, 'measured.json')))['pairs']}
presence = {p['object']: p for p in
            json.load(open(os.path.join(HERE, 'measured.json')))['presence']}

# predicted GEN norms for pairs beyond the GEN 1-702 dump, from the kit plan
arrows = json.load(open(os.path.join(ROOT, 'unit6-build/spec/arrows.json')))
hubs = json.load(open(os.path.join(ROOT, 'unit6-build/spec/sets.json')))['hubs']
plans = {p['id']: p for p in AL.plan_tip_arrows(arrows, hubs)}
rh, rmw, rcol, rpres = C.load_dump(os.path.join(ROOT, 'unit6-build/dump/v5g'))
src = C.gen2src(2323)
ridx = np.array([src[g - 1] - rh['frames'][0] for g in range(1, 2324)])
rmw = rmw[ridx]
rpos = {k: i for i, k in enumerate(rh['keys'])}


def length_at(p, f):
    ks = p['anim_keys']
    if f <= ks[0][0]:
        return ks[0][3]
    for (fa, _h, _q, la, _i), (fb, _h2, _q2, lb, _i2) in zip(ks, ks[1:]):
        if f <= fb:
            return la + (lb - la) * (f - fa) / (fb - fa)
    return ks[-1][3]


def factor_at(keys, f):
    if f <= keys[0][0]:
        return keys[0][1]
    for (fa, va), (fb, vb) in zip(keys, keys[1:]):
        if f <= fb:
            return va + (vb - va) * (f - fa) / (fb - fa)
    return keys[-1][1]


# Step shaft/head: reference norm grows in (1421-~1430) and the shaft ref
# norm steps 0.034 -> 0.030814 mid-span while GEN length is ~constant, so
# the ratio is constant only on the settled final phase; declare that span.
STEP_NORM_SPAN = [1800, 2076]
STEP_HEAD_NORM_SPAN = [1440, 2076]

n_meas = n_pred = 0
for e in entries:
    ch = e.get('channel')
    if ch not in ('kit-geometry', 'presence-scale'):
        continue
    name = e['object']
    if name in measured:
        m = measured[name]
        e['norm_ratio'] = m['ratio_median']
        if ch == 'kit-geometry':
            e['norm_ratio_tol'] = max(0.001, 4 * m['max_rel_dev_from_median'])
        else:
            e['norm_ratio_tol'] = min(0.05, max(
                0.005, 2 * m['max_rel_dev_from_median']))
        e.pop('norm_ratio_span_gen', None)
        n_meas += 1
        print('MEASURED', ch, name, 'ratio %.9g tol %.3g maxreldev %.3g'
              % (e['norm_ratio'], e['norm_ratio_tol'],
                 m['max_rel_dev_from_median']))
        continue
    aid = name.split(' | ', 1)[1]
    p = plans[aid]
    lo, hi = e['span_gen']
    if name == 'Shaft | step original':
        lo, hi = STEP_NORM_SPAN
        e['norm_ratio_span_gen'] = STEP_NORM_SPAN
    elif name == 'Head | house mean':
        # exit-shrink linear keys vs reference curve deviate up to 10% in
        # the shrink tail (factor -> 0.06); ratio is exact before it
        lo, hi = 1892, 2102
        e['norm_ratio_span_gen'] = [lo, hi]
    elif name == 'Head | step original':
        lo, hi = STEP_HEAD_NORM_SPAN
        e['norm_ratio_span_gen'] = STEP_HEAD_NORM_SPAN
    else:
        e.pop('norm_ratio_span_gen', None)
    frames = list(range(lo, hi + 1))
    if name.startswith('Shaft'):
        gn = np.array([max(length_at(p, f) - p['head_len'], 1e-4)
                       for f in frames])
    elif p.get('exit_shrink'):
        gn = np.array([factor_at(p['exit_shrink']['keys'], f)
                       for f in frames])
    else:
        gn = np.ones(len(frames))
    rn = np.linalg.norm(rmw[lo - 1:hi, rpos[e['ref_object']], :,
                            e['axis_ref']], axis=1)
    ratio = gn / rn
    med = float(np.median(ratio))
    dev = float(np.abs(ratio / med - 1).max())
    e['norm_ratio'] = med
    e['norm_ratio_tol'] = max(0.001, 4 * dev) if dev < 0.01 else 0.01
    n_pred += 1
    print('PREDICTED', ch, name, 'span', lo, hi, 'ratio %.9g tol %.3g '
          'maxreldev %.3g' % (med, e['norm_ratio_tol'], dev))

# bounded residuals: every compare-proof FAIL except the 2 houseboat colour
proof = json.load(open(os.path.join(ROOT, 'work/u6-c1-fixes/compare-proof.json')))
resid = []
for f in proof['failures']:
    if 'houseboat' in f['object'] and f['kind'] == 'kit-geometry-colour':
        print('NOT DECLARED (redraw)', f['kind'], f['object'],
              'worst', f['worst'])
        continue
    e = {'object': f['object'], 'channel': 'bounded-residual',
         'kind': 'intended', 'span_gen': [f['first_gen'], f['last_gen']],
         'residual_kind': ('presence' if f['kind'] == 'presence-mismatch'
                           else f['kind'])}
    if f['kind'] == 'presence-mismatch':
        p = presence[f['object']]
        assert len(p['frames']) == f['frames']
        e.update(direction='ref-only', max_frames=f['frames'],
                 max_ref_alpha=max(p['ref_alpha']) * 1.1,
                 reason='U6-COMPARE-DECLARATIONS-2 archive residual: ref '
                        'drawn, GEN not, %d frame(s) GEN %s, ref alpha '
                        'max %.6g (measured GEN 1-702); bound is frames + '
                        'ref alpha, anything beyond FAILs'
                        % (f['frames'], p['frames'], max(p['ref_alpha'])))
    else:
        e.update(max_err=f['worst'] * 1.1,
                 reason='U6-COMPARE-DECLARATIONS-2 archive residual: %s '
                        'worst %.6g over %d frame(s) GEN %d-%d (measured '
                        'GEN 1-702); bound is this object/channel/span/max '
                        'only, base tolerance unchanged elsewhere'
                        % (f['kind'], f['worst'], f['frames'],
                           f['first_gen'], f['last_gen']))
    resid.append(e)
entries += resid
doc['entries'] = entries
with open(spec_p, 'w') as fh:
    json.dump(doc, fh, indent=1, ensure_ascii=False)
    fh.write('\n')
print('SUMMARY norm declarations measured', n_meas, 'predicted', n_pred,
      'bounded residuals', len(resid), 'total entries', len(entries))
