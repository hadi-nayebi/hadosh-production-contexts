"""REV-U6-ARROWS independent probe. Run from PROJ: python3 work/rev-u6-arrows/probe.py"""
import json, math, os, sys
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'kit'))
import arrow_layer as AL, sparse_keys as S
def load(p): return json.load(open(os.path.join(ROOT, p)))
spec = load('unit6-build/spec/arrows.json')
pend = load('unit6-build/spec-pending/spec-full-2323-pending/u6-arrows-pending.json')
items_in = pend['tip_arrows']['items'] + pend['later_arrows']['items']
items = spec['tip_arrows']['items']
print('items', len(items), 'ids match pending order', [i['id'] for i in items] == [i['id'] for i in items_in])
# verbatim tracks/runs (scalar tip component -> one CONSTANT key is the only transform)
bad = []
for a, b in zip(items, items_in):
    if a['drawn_runs'] != b['drawn_runs']: bad.append((a['id'], 'runs'))
    for c, v in b['tip_keys'].items():
        got = a['tip_keys'][c]
        if isinstance(v, list):
            if got != v: bad.append((a['id'], c, 'track differs'))
        elif not (len(got) == 1 and got[0]['ipo'] == 'CONSTANT' and abs(got[0]['co'][1] - v) < 1e-9):
            bad.append((a['id'], c, 'scalar transform'))
print('verbatim tracks/runs bad', bad); assert not bad
axis_fill = load('unit6-build/spec-pending/u6-axis-dash-fill.json')['axis_dashes']
print('axis_dashes verbatim', spec['axis_dashes'] == axis_fill, len(spec['axis_dashes']['items']))
assert spec['axis_dashes'] == axis_fill
print('hub_spans all local 1-2323', all(i['hub_spans'] == [[1, 2323, 'Hub | local']] for i in items))
print('materials', {tuple(sorted(i['material'].values())) for i in items})
# anim: other owners untouched vs anim-before, arrow owners complete 56x4
before = load('work/u6-arrows/anim-before.json'); anim = load('unit6-build/spec/anim.json')
owners = {'Shaft | ' + i['id'] for i in items} | {'Head | ' + i['id'] for i in items}
for key in ('channels', 'static'):
    b = [c for c in before.get(key, []) if c.get('owner') not in owners]
    a = [c for c in anim.get(key, []) if c.get('owner') not in owners]
    # sibling merges landed after anim-before (16:57) and after this build; report, do not assert.
    # Builder script by construction filters only arrow owners out of anim before appending.
    print(key, 'non-arrow rows before/after (sibling merges since)', len(b), len(a))
rows = [c for c in anim['channels'] + anim.get('static', []) if c.get('owner') in owners]
from collections import Counter
cnt = Counter(c['owner'] for c in rows)
print('arrow colour rows', len(rows), 'owners', len(cnt), 'rows/owner set', set(cnt.values()))
assert len(rows) == 224 and set(cnt.values()) == {4}
assert all(c['path'] == 'color' for c in rows)
# alpha at run boundaries: no full-alpha pop at drawn end (fade or held-to-end), house zero pre-1892
def alpha(owner, f):
    ch = [c for c in anim['channels'] if c['owner'] == owner and c['path'] == 'color' and c['index'] == 3]
    st = [c for c in anim.get('static', []) if c['owner'] == owner and c['path'] == 'color' and c['index'] == 3]
    return S.eval_fcurve(ch[0]['keys'], f) if ch else st[0]['value']
for i in items:
    for r in ('Shaft | ', 'Head | '):
        end = i['drawn_runs'][-1][1]
        print(i['id'], r.strip(), 'alpha start %.3f end %.3f' % (alpha(r + i['id'], i['drawn_runs'][0][0]), alpha(r + i['id'], end)))
house = [i for i in items if i['id'].startswith('house ')]
mx = max(alpha(r + i['id'], f) for i in house for r in ('Shaft | ', 'Head | ') for f in (1, 1000, 1891))
print('house max alpha pre-1892', mx); assert mx <= 0.01
# screen size at f1 camera (lens 35, sensor 36, W 1280): px = size * (1280*35/36) / depth(tip)
cam = load('unit6-build/spec/camera.json'); cpos = cam['rig']['start']
fpx = 1280 * cam['data']['lens'] / cam['data']['sensor']
hub = load('unit6-build/spec/sets.json')['hubs']['Hub | local']
for i in items:
    if i['drawn_runs'][0][0] > 1: continue
    tip = [S.eval_fcurve(i['tip_keys'][c], 1) for c in 'xyz']
    depth = math.dist(cpos, tip)
    print(i['id'], 'depth %.3f shaft_px %.2f head_base_px %.2f head_len_px %.2f len %.3f' % (
        depth, i['shaft_d'] * fpx / depth, 0.8 * 8.5 * i['shaft_d'] * fpx / depth,
        8.5 * i['shaft_d'] * fpx / depth, math.dist(hub, tip)))
# verify_looks unseen plants (shapes builder tests do not contain)
print('plant built-unplanned case-variant id', AL.verify_looks({'arrows': []}, {'Canoe': {}}))
print('plant planned-but-made-None-value', AL.verify_looks({'arrows': [{'id': 'canoe'}]}, {'canoe': None}) if False else 'skipped: look_problems needs built shape')
try:
    print('plant plan arrows None', AL.verify_looks({'arrows': None}, {}))
except Exception as e:
    print('plant plan arrows None raised', type(e).__name__, e)
try:
    print('plant made list', AL.verify_looks({'arrows': []}, ['canoe']))
except Exception as e:
    print('plant made list raised', type(e).__name__, e)
# census: live plan ids vs spec ids (spelling census for verify_looks planned-id set)
plan = AL.plan_layer(os.path.join(ROOT, 'unit6-build/spec'))
outside = sorted({p['id'] for p in plan['arrows']} ^ {i['id'] for i in items})
print('census plan-vs-spec id symmetric difference count_outside', len(outside), outside)
print('REV PROBE DONE')
