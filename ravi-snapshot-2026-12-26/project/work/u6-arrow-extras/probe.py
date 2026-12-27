"""U6-ARROW-EXTRAS probe. Run from PROJ: python3 work/u6-arrow-extras/probe.py"""
import json, math, os, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL, sparse_keys as S
def load(p): return json.load(open(os.path.join(ROOT, p)))
spec = load('unit6-build/spec/arrows.json'); items = spec['tip_arrows']['items']
plan = AL.plan_layer(os.path.join(ROOT, 'unit6-build/spec'))
anim = load('unit6-build/spec/anim.json')
print('arrows', len(plan['arrows']), 'pin', sum(1 for p in plan['arrows'] if p.get('pin')),
      'nucleus names', sum(1 for p in plan['arrows'] if 'nucleus' in p['names']),
      'edge', [p['id'] for p in plan['arrows'] if p.get('edge')],
      'shrink', [p['id'] for p in plan['arrows'] if p.get('exit_shrink')],
      'floor', sum(1 for p in plan['arrows'] if p.get('screen_floor_px') == 1.6))
assert len(plan['arrows']) == 28 and sum(1 for p in plan['arrows'] if p.get('pin')) == 13
assert sum(1 for p in plan['arrows'] if p.get('screen_floor_px') == 1.6) == 28
bad = AL.anim_problems(plan, anim['channels'] + anim.get('static', []))
print('anim_problems', bad); assert not bad
owners = {c['owner'] for c in anim['channels'] + anim.get('static', [])}
for nm in ['Pin | canoe', 'Nucleus | yacht', 'Mean • shaft edge', 'Mean • tip edge']:
    print('colour owner', nm, nm in owners); assert nm in owners
# mean floors f1
cam = load('unit6-build/spec/camera.json'); fpx = 1280 * cam['data']['lens'] / cam['data']['sensor']
mean = next(i for i in items if i['id'] == 'mean')
tip1 = [S.eval_fcurve(mean['tip_keys'][c], 1) for c in 'xyz']
depth = math.dist(cam['rig']['start'], tip1)
print('mean f1 shaft_px %.3f head_base_px %.3f' % (mean['shaft_d'] * fpx / depth,
                                                   6.8 * mean['shaft_d'] * fpx / depth))
assert mean['shaft_d'] * fpx / depth >= 1.6 and 6.8 * mean['shaft_d'] * fpx / depth >= 11.0
# edge fade alpha
def alpha(owner, f):
    ch = [c for c in anim['channels'] if c['owner'] == owner and c['path'] == 'color' and c['index'] == 3]
    return S.eval_fcurve(ch[0]['keys'], f)
for f in (1, 1341, 1347, 1353, 1400):
    print('mean edge alpha f%d %.3f' % (f, alpha('Mean • shaft edge', f)))
assert alpha('Mean • shaft edge', 1341) == 1.0 and alpha('Mean • shaft edge', 1353) == 0.0
# house shrink
hm = next(p for p in plan['arrows'] if p['id'] == 'house mean')
print('house mean shrink keys', hm['exit_shrink']['keys'])
assert hm['exit_shrink']['keys'][0][1] == 1.0 and hm['exit_shrink']['keys'][-1] == (2250, 0.06)
# intended base caps
intended = load('unit6-build/spec/intended-differences.json')
caps = [e for e in intended['entries'] if e['object'].startswith('Arrow base |')]
print('intended base caps', len(caps), 'entries', len(intended['entries']))
assert len(caps) == 28
print('todo rows', open(os.path.join(ROOT, 'unit6-build/spec/TODO-FILL.tsv')).read().strip().splitlines())
# hostile shapes refused by name (plan route)
import copy
def refused(mut, needle):
    a = {'tip_arrows': {'items': [copy.deepcopy(items[0])]}}
    mut(a['tip_arrows']['items'][0])
    try:
        AL.plan_tip_arrows(a, {'Hub | local': tuple(load('unit6-build/spec/sets.json')['hubs']['Hub | local'])})
    except Exception as e:
        print('refused', needle, ':', str(e)[:110]); assert needle in str(e); return
    raise AssertionError('not refused: ' + needle)
refused(lambda t: t.update(screen_floor_px=0.5), 'screen_floor_px')
refused(lambda t: t['pin'].update(radius=-1), 'radius')
refused(lambda t: t.update(exit_shrink={'keys': [[10, 1.0], [20, 2.0]]}), 'exit_shrink')
print('PROBE PASS')
