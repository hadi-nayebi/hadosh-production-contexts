#!/usr/bin/env python3
"""Unit 7 v6 P15 render spec (row 48252-R ESC-U07-P15-POLISH-1000-R, 2026-12-14).
desc_v6.json (producer exec1101) spec'd the P15 polish but never rendered it;
review learning-1113 effective:no. This builder makes ONLY render_v6/r15.json
from render_v5/r15.json: purpose step mini-arrows (home/patrol/sport/transport)
shaft length x1.6 (to = from + 1.6*(to-from), bases unchanged/anchored) and
head 0.12 -> 0.18 (x1.5). Material steps, bundle arrows, camera unchanged.
Sport label shift (-10px at 1280 = -12px at 1606) lives in compose_u07_v6.py.
Render: blender_u07_v3.py via render_slot.sh -> render_v6/r15.png + rt15.json."""
import json, os
import numpy as np
H = os.path.dirname(os.path.abspath(__file__))
s = json.load(open(os.path.join(H, 'render_v5/r15.json')))
base = json.loads(json.dumps(s))
for x in s['extra']:
    if x['name'] in ('home', 'patrol', 'sport', 'transport'):
        A, B = np.array(x['from']), np.array(x['to'])
        x['to'] = list(A + (B - A) * 1.6)
        x['head'] = round(x.get('head', 0.12) * 1.5, 4)
for a, b in zip(base['extra'], s['extra']):
    if a['name'] in ('wood', 'brick', 'stone'):
        assert a == b, a['name']
assert base['arrows'] == s['arrows'] and base['cam'] == s['cam']
os.makedirs(os.path.join(H, 'render_v6'), exist_ok=True)
json.dump(s, open(os.path.join(H, 'render_v6/r15.json'), 'w'))
for a, b in zip(base['extra'], s['extra']):
    la = np.linalg.norm(np.array(a['to']) - np.array(a['from']))
    lb = np.linalg.norm(np.array(b['to']) - np.array(b['from']))
    print(a['name'], f"len {la:.3f}->{lb:.3f} x{lb/la:.2f} head {a.get('head')}->{b.get('head')}")
print('render_v6/r15.json written; material/bundle/cam identical to render_v5')
