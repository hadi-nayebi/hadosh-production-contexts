"""U5-ARROW-3D probes: tip plan on the live Unit 5 spec + known-bads on temp copies.
Run from PROJ: python3 work/u5-arrow-3d/probe_tip.py"""
import copy, json, math, os, shutil, sys, tempfile
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL

SPEC = os.path.join(ROOT, 'unit5-build', 'spec')
ok = fail = 0
def check(name, cond, extra=''):
    global ok, fail
    if cond:
        ok += 1; print('PASS', name, extra)
    else:
        fail += 1; print('FAIL', name, extra)

plan = AL.plan_layer(SPEC)
tips = [p for p in plan['arrows'] if p['kind'] == 'tip']
check('13 tip arrows planned', len(tips) == 13, 'got %d' % len(tips))
check('hubs local+distant', sorted(plan['hubs']) == ['Hub | distant', 'Hub | local'])
for p in tips:
    # tail on span hub by construction, every span; direction true 3D (dir z != 0 on distant span)
    for a, b, hn in p['hub_spans']:
        assert math.dist(p['hub_points'][hn], plan['hubs'][hn]) == 0.0
    hn, hub, q, length, tip = AL._tip_state(p, 1500)
    check('%s distant span hub+3D dir' % p['id'],
          hn == 'Hub | distant' and abs((tip[2] - hub[2]) / length) > 0.3,
          'dir_z %.3f length %.4f' % ((tip[2] - hub[2]) / length, length))
    hn2, hub2, _q2, len2, _t2 = AL._tip_state(p, 400)
    check('%s local span hub' % p['id'], hn2 == 'Hub | local' and len2 < 0.1, 'length %.4f' % len2)
    # built tip (linear interp of anim_keys) vs declared tip, every drawn frame
    keys = p['anim_keys']
    worst, wf = 0.0, None
    ki = 0
    for a, b in p['drawn_runs']:
        for f in range(a, b + 1):
            while ki + 1 < len(keys) and keys[ki + 1][0] <= f:
                ki += 1
            fa, hub, qa, la = keys[ki]
            if fa == f or ki + 1 >= len(keys):
                built = None
                hn3, hub3, _q3, _l3, tip3 = AL._tip_state(p, f)
                built = tip3 if fa == f else None
                if built is None:
                    continue
            else:
                fb, hubb, qb, lb = keys[ki + 1]
                if hubb != hub:
                    continue            # switch edge: frame fa is the last of the old span, exact
                t = (f - fa) / (fb - fa)
                q = tuple(qa[i] + t * (qb[i] - qa[i]) for i in range(4))
                n = math.sqrt(sum(c * c for c in q)); q = tuple(c / n for c in q)
                length = la + t * (lb - la)
                d = (1 - 2 * (q[2] ** 2 + q[3] ** 2), 2 * (q[1] * q[2] + q[0] * q[3]),
                     2 * (q[1] * q[3] - q[0] * q[2]))
                built = tuple(hub[i] + length * d[i] for i in range(3))
            err = math.dist(built, AL.tip_at(p, f))
            if err > worst:
                worst, wf = err, f
    check('%s built tip tracks declared <= 1e-4' % p['id'], worst <= 1e-4,
          'worst %.3g at f%s, %d anim keys' % (worst, wf, len(keys)))
    check('%s head standard capped' % p['id'],
          p['head_len'] <= 0.35 * p['min_drawn_length'] + 1e-12 and p['head_len'] > 0,
          'head_len %.5f min_len %.4f shaft_d %.6f' % (p['head_len'], p['min_drawn_length'], p['shaft_d']))

# tip eval vs kit sparse_keys (independent implementation)
import sparse_keys as SK
arrows = json.load(open(os.path.join(SPEC, 'arrows.json')))
it = arrows['tip_arrows']['items'][0]
p0 = tips[0]
worst = 0.0
for c in 'xyz':
    for f in range(1, 3381, 37):
        worst = max(worst, abs(AL._eval_tip_curve(p0['tip_curves'][c], f) - SK.eval_fcurve(it['tip_keys'][c], f)))
check('tip eval == sparse_keys.eval_fcurve', worst < 1e-6, 'worst %.3g' % worst)

# ---- known-bads on temp copies of the spec dir (plan only; hub fill beside it)
tmp = tempfile.mkdtemp(prefix='u5tip-')
def mutated(name, fn, want):
    d = os.path.join(tmp, 'spec')
    if os.path.exists(d):
        shutil.rmtree(d)
    shutil.copytree(SPEC, d)
    shutil.copy(os.path.join(ROOT, 'unit5-build', 'spec-hub-fill.json'), os.path.join(tmp, 'spec-hub-fill.json'))
    a = json.load(open(os.path.join(d, 'arrows.json')))
    fn(a)
    json.dump(a, open(os.path.join(d, 'arrows.json'), 'w'))
    try:
        AL.plan_layer(d)
        check(name, False, 'planned, expected refusal naming %r' % want)
    except AL.LayerError as e:
        check(name, want in str(e), str(e)[:140])

mutated('unknown hub refused', lambda a: a['tip_arrows']['items'][0]['hub_spans'][0].__setitem__(2, 'Hub | nowhere'),
        'not declared in sets.hubs')
mutated('span gap refused', lambda a: a['tip_arrows']['items'][0]['hub_spans'][1].__setitem__(0, 931),
        'contiguous')
mutated('span overlap refused', lambda a: a['tip_arrows']['items'][0]['hub_spans'][1].__setitem__(0, 929),
        'contiguous')
mutated('NaN tip refused', lambda a: a['tip_arrows']['items'][0]['tip_keys']['x'][0]['co'].__setitem__(1, float('nan')),
        'non-finite')
mutated('bool shaft_d refused', lambda a: a['tip_arrows']['items'][0].__setitem__('shaft_d', True),
        'not a number')
mutated('drawn run outside spans refused',
        lambda a: a['tip_arrows']['items'][0].__setitem__('drawn_runs', [[1, 4000]]), 'outside hub_spans')
mutated('unknown item key refused', lambda a: a['tip_arrows']['items'][0].__setitem__('angle_deg', 30),
        'unknown key')
mutated('missing material refused', lambda a: a['tip_arrows']['items'][0].pop('material'), 'material missing')
mutated('unsorted tip keys refused',
        lambda a: a['tip_arrows']['items'][0]['tip_keys']['x'].reverse(), 'strictly increasing')
mutated('empty items refused', lambda a: a['tip_arrows'].__setitem__('items', []), 'non-empty')
# single-hub unit declaring tip_arrows refuses (temp: sets without hubs)
d = os.path.join(tmp, 'spec')
if os.path.exists(d):
    shutil.rmtree(d)
shutil.copytree(SPEC, d)
sets = json.load(open(os.path.join(d, 'sets.json')))
for k in ('hubs', 'grids', 'z_story_frame'):
    sets.pop(k, None)
sets['grid'] = {'instance': {'name': 'g', 'origin': [0, 0, 0], 'size': 1, 'appear': 1, 'leave': 200,
                             'pulses': [], 'level': 1.0, 'z_axis': False, 'z_axis_reason': 'x', 'reason': 'x'}}
json.dump(sets, open(os.path.join(d, 'sets.json'), 'w'))
json.dump({'hub': {'point': [0, 0, 0]}}, open(os.path.join(tmp, 'spec-hub-fill.json'), 'w'))
try:
    AL.plan_layer(d)
    check('tip in single-hub unit refused', False, 'planned')
except AL.LayerError as e:
    check('tip in single-hub unit refused', 'named hubs' in str(e), str(e)[:140])
shutil.rmtree(tmp)
print('U5-ARROW-3D PROBES %s %d/%d' % ('PASS' if fail == 0 else 'FAIL', ok, ok + fail))
sys.exit(1 if fail else 0)
