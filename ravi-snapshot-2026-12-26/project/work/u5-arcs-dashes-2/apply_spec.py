"""U5-ARCS-DASHES-2 spec edits: alpha endpoints 0 -> 0.0015 (gen_only alpha>0 rule,
REV-U6-AXIS-DASH-3; U6 glow precedent), common radius lift to the 1.6px-at-worst-depth
value measured in common_width.py. Roundtrip-checked: dump style must reproduce the
live file byte-for-byte before any edit."""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
p = os.path.join(ROOT, 'unit5-build/spec/arrows.json')
raw = open(p).read()
a = json.loads(raw)
if json.dumps(a, indent=1, ensure_ascii=False) + '\n' != raw:
    sys.exit('roundtrip mismatch: refusing to rewrite arrows.json in a new style')
n = 0
for it in a['dashes']['items']:
    assert it['alpha_keys'][0] == [1715, 0.0] and it['alpha_keys'][-1] == [1942, 0.0], it['id']
    it['alpha_keys'][0][1] = 0.0015; it['alpha_keys'][-1][1] = 0.0015; n += 2
for it in a['axis_dashes']['items']:
    assert it['alpha_keys'][0] == [3219, 0.0], it['id']
    it['alpha_keys'][0][1] = 0.0015; n += 1
com = a['arcs']['common']
assert com['radius'] == 0.0003351, com['radius']
com['radius'] = 0.0007631
a['rules']['dash'] = a['rules']['dash'].replace(
    'alpha in/out as v7 (F6)',
    'alpha in/out as v7 (F6) with endpoints 0.0015 not 0 (gen_only alpha>0, U5-ARCS-DASHES-2)')
a['rules']['arc'] += ('; common radius 0.0007631 lifted from v7 0.0003351 so the tube '
                      'reads >=1.6 px at worst in-picture depth (U5-ARCS-DASHES-2)')
open(p, 'w').write(json.dumps(a, indent=1, ensure_ascii=False) + '\n')
print('alpha endpoints lifted', n, 'common radius', com['radius'])
