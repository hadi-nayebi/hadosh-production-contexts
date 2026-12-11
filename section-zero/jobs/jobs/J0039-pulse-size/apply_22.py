#!/usr/bin/env python3
"""P001 PLN B021-025 v2.2 row #22: the "Size" plaque moves +10 px out along the axis and 4 px up, so the motor-yacht hull
(ceramic views node, slide 2 ends at 152.5) keeps >=8 px from the plaque's visible edge at every frame 146-162 s (measured 11.4 px,
was 1.3 px at 152.5), and the plaque stays within 12 px of the axis end (6.2 px). The yacht does not move."""
import json, sys
FP = sys.argv[1] + '/system/scenes/section-zero/b021-025.json'; f = json.load(open(FP)); idx = {}
def walk(n):
    idx[n['id']] = n
    for c in n.get('children', []) or []: walk(c)
for v in f['nodes'].values():
    for s in v: walk(s)
n = idx['label-size']; assert n['box'] == [1062.0, 415.0, 139.25, 75.5], n['box']
n['box'] = [1072.0, 411.0, 139.25, 75.5]
n['why'] += ' #22 (EXE-J0039): +10 px outward, 4 px up: >=8 px clear of the B024 motor-yacht hull (11.4 px measured), 6.2 px from the axis end.'
open(FP, 'w').write(json.dumps(f, ensure_ascii=False, indent=1) + '\n'); print('ok')
