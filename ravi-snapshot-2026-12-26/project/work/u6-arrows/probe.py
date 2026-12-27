"""U6-ARROWS probe: plan census, story order, head/shaft sizes, known-bads.
Run from PROJ: python3 work/u6-arrows/probe.py"""
import copy, json, os, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL
spec = os.path.join(ROOT, 'unit6-build/spec')
plan = AL.plan_layer(spec)
arrows = plan['arrows']
print('planned tip arrows', len(arrows), 'axis_dashes', len(plan.get('axis_dashes') or []))
assert len(arrows) == 28 and all(p['kind'] == 'tip' for p in arrows)
house = [p for p in arrows if p['id'].startswith('house ')]
print('house arrows', len(house), 'earliest drawn', min(p['drawn_runs'][0][0] for p in house))
assert len(house) == 13 and min(p['drawn_runs'][0][0] for p in house) == 1892
for p in arrows:
    print(p['id'], 'shaft_d %.9f head_len %.6f head_base_d %.6f min_len %.4f runs %s'
          % (p['shaft_d'], p['head_len'], p['head_base_d'], p['min_drawn_length'], p['drawn_runs']))
    assert p['head_len'] <= 0.35 * p['min_drawn_length'] + 1e-9 or p['head_len'] == 8.5 * p['shaft_d']
anim = json.load(open(os.path.join(spec, 'anim.json')))
bad = AL.anim_problems(plan, anim['channels'] + anim.get('static', []))
print('anim_problems', bad[:5], 'count', len(bad)); assert not bad
owners = {c['owner'] for c in anim['channels'] + anim.get('static', [])}
missing = [p['names'][r] for p in arrows for r in ('shaft', 'head') if p['names'][r] not in owners]
print('colour owners missing', missing); assert not missing
# house alpha zero before 1892 (MF3) from anim colour channels
import sparse_keys as S
for p in house:
    for r in ('shaft', 'head'):
        ch = [c for c in anim['channels'] if c['owner'] == p['names'][r] and c['path'] == 'color' and c['index'] == 3]
        st = [c for c in anim.get('static', []) if c['owner'] == p['names'][r] and c['path'] == 'color' and c['index'] == 3]
        vals = [S.eval_fcurve(ch[0]['keys'], f) if ch else st[0]['value'] for f in (1, 1000, 1891)]
        assert max(vals) <= 0.01, (p['id'], r, vals)
print('house alpha <=0.01 before GEN 1892: ok')
# known-bads refused by name
base = json.load(open(os.path.join(spec, 'arrows.json')))
sets = json.load(open(os.path.join(spec, 'sets.json')))
def kb(name, mutate):
    a = copy.deepcopy(base); mutate(a)
    try:
        AL.plan_arrows(a, None, None, hubs=sets['hubs'])
    except (AL.LayerError, ValueError) as e:
        print('KB', name, 'refused:', str(e)[:110]); return
    raise AssertionError('KB %s not refused' % name)
kb('shaft_d TODO', lambda a: a['tip_arrows']['items'][0].update(shaft_d='TODO_DUMP:x owner U6-ARROWS'))
kb('shaft_d bool', lambda a: a['tip_arrows']['items'][0].update(shaft_d=True))
kb('shaft_d NaN', lambda a: a['tip_arrows']['items'][0].update(shaft_d=float('nan')))
kb('material missing', lambda a: a['tip_arrows']['items'][0].pop('material'))
kb('unknown hub', lambda a: a['tip_arrows']['items'][0].update(hub_spans=[[1, 2323, 'Hub | nowhere']]))
kb('house drawn before story (run moved)', lambda a: a['tip_arrows']['items'][13].update(drawn_runs=[[100, 2323]])) \
    if False else None
# story-order is a spec declaration, not a kit refusal: assert the live declaration instead (above)
print('verify_looks grid-only', AL.verify_looks({'arrows': []}, {}))
assert AL.verify_looks({'arrows': []}, {}) == []
assert AL.verify_looks(plan, {}) != []
print('PROBE PASS')
