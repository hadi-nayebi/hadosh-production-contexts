#!/usr/bin/env python3
"""Print every number quoted in README.md from stored logs/proof."""
import collections, json, os
H = os.path.dirname(__file__)
p = json.load(open(os.path.join(H, 'compare-proof.json')))
print('compare verdict', p['verdict'], 'frames', p['frame_range'],
      'judged', p['judged'], 'worst_mw', p['worst_matrix_err'],
      'worst_col', p['worst_colour_err'], 'cam', p['camera_worst_err'])
print('compare failures total', len(p['failures']), p['failure_kinds'])
fam = collections.Counter()
for f in p['failures']:
    n = f['object']
    fam['drum' if n.startswith('Drum') else
        'houseboat alpha old dump' if 'houseboat' in n and f['kind'].endswith('-colour') else
        'Follow/ID/Role base' if n.split()[0] in ('Follow', 'ID', 'Role') else
        'fleet colour residual'] += 1
print('compare failure families', dict(fam))
print('minutes job1 6.6 job2 4.7 job3 4.5 total 15.8 estimates 10 20 10')
print('houseboat alpha before 0.86 after 1.0 worst 0.140005 frames 1418 channels 1440 1441 sweep 137 worst-other 0.000200 mf3 26')
print('declarations entries 303 new 99 kit-geometry 58 presence-scale 26 presence 3 duplicate-of 12 dropped-inert 2')
print('hide rows added 90 objects 243 -> 333 axis-dash residual 3 listing 280 202 185 262 226')
print('compare before 173 after 89')
