"""Cognitive-load check: readable labels visible at once (limit 6, Cowan / Section Zero STANDARDS).
Labels sharing a `group` (words of one sentence laid out as tiles) count as one item."""
import json, sys, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
u = sys.argv[1]; d = json.load(open(os.path.join(ROOT, 'qa', f'labels-{u}.json')))['labels']
ts = sorted(set([x['t'][0] for x in d] + [x['t'][1] for x in d if x['t'][1]])); mx, at = 0, 0
for t in ts:
    tt = t + 0.05; vis = [x for x in d if x['t'][0] <= tt and (x['t'][1] is None or tt < x['t'][1])]
    n = len([x for x in vis if not x.get('group')]) + len(set(x['group'] for x in vis if x.get('group')))   # one sentence = one item
    if n > mx: mx, at = n, tt
print(f'{u}: max {mx} labels at once (at {at:.2f} s), limit 6'); sys.exit(1 if mx > 6 else 0)
