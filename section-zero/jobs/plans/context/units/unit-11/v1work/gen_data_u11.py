"""Unit 11 v1 seeded data. Base = Unit 10 v1 token-space tree (units/unit-10/v1work/data_u10_v1.json, the view Unit 10 ends on
and Unit 11 opens on). Adds/renames leaves Unit 11 lights up: container (inventions), lantern (= lamp), lake/shore (places),
keeper (people), dawn (time), story (ideas). Seed 1111 for the right-side word arrows. No image generation."""
import json, math, random, os
H = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(H, '../../unit-10/v1work/data_u10_v1.json')))
ren = {'lamp': 'lantern', 'places0': 'lake', 'places1': 'shore', 'people0': 'keeper', 'time0': 'dawn', 'simple': 'story'}
for l in D['leaves']:
    if l['name'] in ren: l['name'] = ren[l['name']]; l['label'] = True
def norm(v): n = math.sqrt(sum(x*x for x in v)); return [x/n for x in v]
b = next(l for l in D['leaves'] if l['name'] == 'boat'); node = D['nodes']['inventions']['p']
d = norm([0.80, 0.55, -0.24]); R = 2.3
D['leaves'].append(dict(name='container', node='inventions', col='#ffc46b', d=d, R=R, tip=[node[i] + d[i]*R for i in range(3)], label=True))
rng = random.Random(1111)
def rv(): return norm([rng.gauss(0, 1) for _ in range(3)])
# right-side word arrows (unit-free 3D vectors, summed head to tail by the scene)
D['phrase'] = {w: [round(x, 3) for x in rv()] for w in ['A', 'vessel', 'made', 'to', 'travel', 'on', 'water']}
D['phrase']['store'] = [round(x, 3) for x in rv()]
D['readme_u11'] = __doc__
json.dump(D, open(os.path.join(H, 'data_u11_v1.json'), 'w'), indent=1)
print('leaves', len(D['leaves']), [l['name'] for l in D['leaves'] if l['label']])
